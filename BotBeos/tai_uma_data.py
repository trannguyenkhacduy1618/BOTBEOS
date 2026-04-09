import os
import datetime as dt
import sys
import time
import subprocess
from playwright.sync_api import sync_playwright

## GIAI ĐOẠN 1: THIẾT LẬP THAM SỐ HỆ THỐNG VÀ ĐỊNH DANH ĐƯỜNG DẪN (PATH CONFIGURATION & ENVIRONMENT SETTINGS)
SAVE_PATH = r"C:\Users\trann\Downloads"
MAIN_BOT_PATH = r"D:\baithi\BotBeos\main.py"


def download_uma_data(target_url, week_number, file_type, bot_type="beos"):
    """
    Tiến trình điều phối tải dữ liệu và kích hoạt logic nghiệp vụ (Orchestration & Data Retrieval)
    """
    now = dt.datetime.now()

    ## GIAI ĐOẠN 2: CHUẨN HÓA THUỘC TÍNH VÀ ĐỊNH DANH TẬP TIN (FILE METADATA & EXTENSION RESOLUTION)
    ext = ".xlsx" if file_type == "Excel" else ".csv"
    btn_text = "Excel (XLSX)" if file_type == "Excel" else "CSV"

    if bot_type == "beos":
        file_name = f"fan uma.moe {now.strftime('%H')}h {now.strftime('%d-%m-%Y')}{ext}"
    else:
        file_name = f"fan_uma_gaayf_{now.strftime('%d_%m_%Hh%M')}{ext}"

    full_path = os.path.join(SAVE_PATH, file_name)

    ## GIAI ĐOẠN 3: TỰ ĐỘNG HÓA TƯƠNG TÁC TRÌNH DUYỆT (BROWSER AUTOMATION & WEB SCRAPING)
    with sync_playwright() as p:
        print(f"[*] [{bot_type.upper()}] Đang khởi động trình duyệt...")
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        print(f"[*] Truy cập: {target_url}")
        try:
            page.goto(target_url, wait_until="networkidle", timeout=90000)

            # Xử lý các thành phần giao diện gây nhiễu (DOM Sanitization & Modal Handling)
            print("[*] Đang kiểm tra bảng thông báo...")
            try:
                page.click("button:has-text('Accept All')", timeout=5000)
            except:
                pass
            try:
                page.click("mat-dialog-container button:has(mat-icon:text('close'))", timeout=5000)
            except:
                pass

            time.sleep(1)

            ## GIAI ĐOẠN 4: THỰC THI QUY TRÌNH TRÍCH XUẤT DỮ LIỆU NGOẠI VI (DATA EXPORT & DOWNLOAD SEQUENCE)
            print(f"[*] Thực hiện Export {btn_text}...")
            export_btn = page.locator("button:has-text('Export')")
            export_btn.wait_for(state="visible", timeout=10000)
            export_btn.click(force=True)

            with page.expect_download(timeout=60000) as download_info:
                page.locator(f"button.export-option:has-text('{btn_text}')").click(force=True)

            download = download_info.value
            download.save_as(full_path)
            print(f"[SUCCESS] Đã tải file về: {full_path}")

            browser.close()

            ## GIAI ĐOẠN 5: KÍCH HOẠT TIẾN TRÌNH CON VÀ ĐIỀU PHỐI LUỒNG THỰC THI (SUBPROCESS INVOCATION)
            if os.path.exists(MAIN_BOT_PATH):
                print(f"🚀 Khởi động Unified Main Bot với chế độ: {bot_type.upper()}...")

                # Khởi tạo tham số thực thi dòng lệnh (Command-Line Argument Construction)
                cmd = [
                    sys.executable,
                    MAIN_BOT_PATH,
                    "--week", str(week_number),
                    "--file", full_path,
                    "--bot", bot_type
                ]

                subprocess.run(cmd)
            else:
                print(f"[!] Lỗi: Không tìm thấy file main tại {MAIN_BOT_PATH}")

        except Exception as e:
            # Cơ chế quản lý ngoại lệ và thu hồi tài nguyên (Exception Handling & Resource Recovery)
            print(f"[ERROR] Lỗi thực thi: {e}")
            browser.close()


## GIAI ĐOẠN 6: XỬ LÝ ĐIỂM NHẬP VÀ PHÂN TÍCH ĐỐI SỐ HỆ THỐNG (ENTRY POINT & ARGUMENT PARSING)
if __name__ == "__main__":
    if len(sys.argv) >= 5:
        download_uma_data(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) == 4:
        download_uma_data(sys.argv[1], sys.argv[2], sys.argv[3])
    else:
        # Cấu hình thực thi mặc định (Default Execution Profile)
        download_uma_data("https://uma.moe/circles/279162340", "1", "Excel", "beos")