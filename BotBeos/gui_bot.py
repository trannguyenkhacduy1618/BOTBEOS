import customtkinter as ctk
import threading
import os
import sys
import glob
import subprocess
from tkinter import filedialog

## GIAI ĐOẠN 1: KHỞI TẠO MÔI TRƯỜNG VÀ QUẢN LÝ PHỤ THUỘC
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
except ImportError:
    TkinterDnD = None

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

try:
    from tai_uma_data import download_uma_data
    from update_summary import update_totals_and_gain
    from sheet_handler import connect_sheet
    from config import SHEET_URL, SAVE_PATH, BOT_NAME
except:
    download_uma_data = None

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

## GIAI ĐOẠN 2: KIẾN TRÚC GIAO DIỆN
class BotApp(TkinterDnD.Tk if TkinterDnD else ctk.CTk):
    def __init__(self):
        if TkinterDnD:
            super().__init__()
            self.withdraw()
            self.ctk_win = ctk.CTkToplevel(self)
            self.ctk_win.title(f"{BOT_NAME} v4.1 - Unified Interface")
            self.ctk_win.geometry("550x850")
            self.ctk_win.protocol("WM_DELETE_WINDOW", self.quit)
            root = self.ctk_win
        else:
            super().__init__()
            self.title(f"{BOT_NAME} v4.1")
            self.geometry("550x850")
            root = self

        self.selected_file_path = None

        self.tabview = ctk.CTkTabview(root, width=520, height=800)
        self.tabview.pack(padx=10, pady=10)

        self.tab_beos = self.tabview.add("BOT BÉO")
        self.tab_gaayf = self.tabview.add("BOT GẦY")

        self.setup_beos_tab()
        self.setup_gaayf_tab()

    ## GIAI ĐOẠN 3: TAB BOT BÉO (PRIMARY)
    def setup_beos_tab(self):
        tab = self.tab_beos
        ctk.CTkLabel(tab, text="BOT BÉO SỐ 1 VŨ TRỤ", font=("Roboto", 24, "bold")).pack(pady=15)

        self.drop_frame = ctk.CTkFrame(tab, height=80, width=420, fg_color="#2b2b2b", border_width=2, border_color="#3b8ed0")
        self.drop_frame.pack(pady=10)
        self.drop_frame.pack_propagate(False)
        ctk.CTkLabel(self.drop_frame, text="📥 KÉO FILE VÀO ĐÂY ĐỂ CẬP NHẬT NHANH", font=("Roboto", 13, "bold")).pack(expand=True)

        if TkinterDnD:
            self.tabview.drop_target_register(DND_FILES)
            self.tabview.dnd_bind('<<Drop>>', self.handle_drop)

        self.beos_link_entry = ctk.CTkEntry(tab, width=420)
        self.beos_link_entry.insert(0, "https://uma.moe/circles/279162340")
        self.beos_link_entry.pack(pady=10)

        opt_frame = ctk.CTkFrame(tab, fg_color="transparent")
        opt_frame.pack(pady=5)
        self.week_var = ctk.StringVar(value="1")
        ctk.CTkOptionMenu(opt_frame, values=["1", "2", "3", "4"], variable=self.week_var, width=120).grid(row=0, column=0, padx=10)
        self.fmt_var = ctk.StringVar(value="Excel")
        ctk.CTkOptionMenu(opt_frame, values=["Excel", "CSV"], variable=self.fmt_var, width=120).grid(row=0, column=1, padx=10)

        man_frame = ctk.CTkFrame(tab, fg_color="transparent")
        man_frame.pack(pady=10)
        self.use_manual_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(man_frame, text="Dùng file đã chọn", variable=self.use_manual_var).pack(side="left", padx=10)
        ctk.CTkButton(man_frame, text="📁 CHỌN FILE", width=100, command=self.browse_file).pack(side="left", padx=10)

        self.beos_info = ctk.CTkLabel(tab, text="Trạng thái: Tự động tải Web", font=("Roboto", 11), text_color="gray")
        self.beos_info.pack()

        self.beos_run_btn = ctk.CTkButton(tab, text="🚀 CẬP NHẬT TUẦN (Raw)", font=("Roboto", 16, "bold"), height=55, width=380, command=self.start_beos_main)
        self.beos_run_btn.pack(pady=15)

        self.beos_sum_btn = ctk.CTkButton(tab, text="📊 TÍNH FAN NGÀY ĐẦU", font=("Roboto", 16, "bold"), fg_color="#28a745", height=55, width=380, command=self.start_beos_sum)
        self.beos_sum_btn.pack(pady=5)

        self.beos_status = ctk.CTkLabel(tab, text="Sẵn sàng", font=("Roboto", 13))
        self.beos_status.pack(pady=20)

    ## GIAI ĐOẠN 4: TAB BOT GẦY (SECONDARY)
    def setup_gaayf_tab(self):
        tab = self.tab_gaayf
        ctk.CTkLabel(tab, text="BOT GẦY (PHỤ TRÁCH TRANG TÍNH 2)", font=("Roboto", 20, "bold"), text_color="#e67e22").pack(pady=20)

        # Cập nhật: Thêm ô nhập Link cho Bot Gầy
        ctk.CTkLabel(tab, text="Link Circle (uma.moe):", font=("Roboto", 12)).pack(pady=2)
        self.gaayf_link_entry = ctk.CTkEntry(tab, width=420)
        self.gaayf_link_entry.insert(0, "https://uma.moe/circles/970565582")
        self.gaayf_link_entry.pack(pady=10)

        self.gaayf_btn = ctk.CTkButton(tab, text="CẬP NHẬT DỮ LIỆU NGAY", fg_color="#1f538d", height=55, width=350, font=("Roboto", 15, "bold"), command=self.start_gaayf_sync)
        self.gaayf_btn.pack(pady=30)

        self.gaayf_progress = ctk.CTkProgressBar(tab, width=380)
        self.gaayf_progress.pack(pady=10)
        self.gaayf_progress.set(0)

        self.gaayf_status = ctk.CTkLabel(tab, text="Trạng thái: Sẵn sàng", font=("Roboto", 13))
        self.gaayf_status.pack(pady=20)

    ## GIAI ĐOẠN 5: XỬ LÝ SỰ KIỆN
    def handle_drop(self, event):
        path = event.data.strip('{}')
        if path.lower().endswith(('.xlsx', '.csv')):
            self.selected_file_path = path
            self.use_manual_var.set(True)
            self.beos_info.configure(text=f"📍 Đã nhận file: {os.path.basename(path)}", text_color="#28a745")

    def browse_file(self):
        path = filedialog.askopenfilename(filetypes=[("Dữ liệu", "*.xlsx *.csv")])
        if path:
            self.selected_file_path = path
            self.use_manual_var.set(True)
            self.beos_info.configure(text=f"📍 File: {os.path.basename(path)}", text_color="#28a745")

    ## GIAI ĐOẠN 6: THỰC THI LOGIC
    def start_beos_main(self):
        self.beos_run_btn.configure(state="disabled")
        threading.Thread(target=self.beos_main_logic, daemon=True).start()

    def beos_main_logic(self):
        try:
            if self.use_manual_var.get() and self.selected_file_path:
                self.beos_status.configure(text="Đang xử lý file thủ công...", text_color="yellow")
                subprocess.run([sys.executable, "main.py", "--week", self.week_var.get(), "--file", self.selected_file_path, "--bot", "beos"])
            else:
                self.beos_status.configure(text="Đang tải dữ liệu từ Web...", text_color="yellow")
                # Gọi tai_uma_data với tham số bot beos
                subprocess.run([sys.executable, "tai_uma_data.py", self.beos_link_entry.get().strip(), self.week_var.get(), self.fmt_var.get(), "beos"])
            self.beos_status.configure(text="Bot Béo hoàn thành! ✅", text_color="green")
        except Exception as e:
            self.beos_status.configure(text=f"Lỗi: {e}", text_color="red")
        self.beos_run_btn.configure(state="normal")

    def start_beos_sum(self):
        threading.Thread(target=self.beos_sum_logic, daemon=True).start()

    def beos_sum_logic(self):
        try:
            self.beos_status.configure(text="Đang tính toán fan ngày đầu...", text_color="yellow")
            target = self.selected_file_path if self.use_manual_var.get() else None
            if not target:
                files = glob.glob(os.path.join(SAVE_PATH, "fan uma.moe *"))
                if files: target = max(files, key=os.path.getctime)
            update_totals_and_gain(target, connect_sheet(SHEET_URL))
            self.beos_status.configure(text="Bảng tổng hợp U3:V32 đã xong! ✅", text_color="green")
        except Exception as e:
            self.beos_status.configure(text=f"Lỗi: {e}", text_color="red")

    def start_gaayf_sync(self):
        self.gaayf_btn.configure(state="disabled", text="ĐANG ĐẨY SHEET...")
        threading.Thread(target=self.gaayf_logic, daemon=True).start()

    def gaayf_logic(self):
        try:
            link = self.gaayf_link_entry.get().strip()
            self.gaayf_status.configure(text="Đang tải CSV qua Playwright...", text_color="yellow")
            self.gaayf_progress.set(0.4)
            # Cập nhật: Sử dụng tai_uma_data cho bot gaayf để đồng bộ logic tải
            subprocess.run([sys.executable, "tai_uma_data.py", link, "1", "CSV", "gaayf"], check=True)
            self.gaayf_progress.set(1)
            self.gaayf_status.configure(text="Bot Gầy đã cập nhật Trang tính 2! ✅", text_color="green")
        except Exception as e:
            self.gaayf_status.configure(text="Lỗi thực thi Bot Gầy!", text_color="red")
        self.gaayf_btn.configure(state="normal", text="CẬP NHẬT DỮ LIỆU NGAY")

if __name__ == "__main__":
    app = BotApp()
    app.mainloop()