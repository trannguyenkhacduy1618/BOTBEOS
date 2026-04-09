import argparse
import os
import glob
import sys
import pandas as pd
from oauth2client.service_account import ServiceAccountCredentials
import gspread

## GIAI ĐOẠN 1: TÍCH HỢP MODULE VÀ QUẢN LÝ THƯ VIỆN NỘI BỘ (INTERNAL MODULE INTEGRATION)
from config import BOT_NAME, SHEET_URL, COLUMN_MAP, START_ROW
from excel_handler import load_and_clean_excel
from csv_handler import load_and_clean_csv
from sheet_handler import connect_sheet, get_sheet_data, update_column
from matcher import match_data
from utils import validate_week


## GIAI ĐOẠN 2: QUẢN LÝ TRUY XUẤT TÀI NGUYÊN HỆ THỐNG (FILE SYSTEM RESOURCE MANAGEMENT)
def get_file_path(file_arg):
    if file_arg and os.path.exists(file_arg):
        return file_arg

    # Cơ chế tự động truy vấn tệp tin có thời gian khởi tạo gần nhất (Latest File Resolution)
    files = glob.glob("*.xlsx") + glob.glob("*.csv")
    if files:
        latest = max(files, key=os.path.getctime)
        print("⚠️ Dùng file mới nhất:", latest)
        return latest
    return None


## GIAI ĐOẠN 3: LOGIC NGHIỆP VỤ ĐỐI SOÁT DỮ LIỆU ĐỊNH DANH (IDENTIFIER MATCHING LOGIC - BOT BEOS)
def run_beos_logic(args, file_path):
    print(f"=== {BOT_NAME} (BEOS) MODE ===")

    try:
        validate_week(args.week, COLUMN_MAP)
    except:
        print("❌ Tuần không hợp lệ")
        return

    col = COLUMN_MAP[args.week]
    ext = os.path.splitext(file_path)[1].lower()

    # Phân luồng xử lý theo định dạng tệp tin (Format-specific Processing)
    if ext == '.csv':
        df = load_and_clean_csv(file_path)
    else:
        df = load_and_clean_excel(file_path)

    if df is None: return

    # Đồng bộ hóa với Cloud Storage API
    print("🌐 Kết nối Google Sheet...")
    sheet = connect_sheet(SHEET_URL)
    gs_data = get_sheet_data(sheet)

    print("🔍 Khớp dữ liệu thành viên...")
    values = match_data(gs_data, df)

    print(f"⬆️ Đang đổ dữ liệu vào cột {col} (Hàng {START_ROW}+)...")
    update_column(sheet, col, values, START_ROW)
    print(f"✨ HOÀN TẤT cập nhật tuần {args.week}!")


## GIAI ĐOẠN 4: LOGIC ĐỒNG BỘ HÓA DỮ LIỆU THÔ (RAW DATA SYNCHRONIZATION - BOT GAAYF)
def run_gaayf_logic(file_path):
    print("=== BOT GAAYF MODE ===")
    json_key = os.path.join(os.path.dirname(__file__), "credentials.json")
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

    try:
        # 1. Trích xuất dữ liệu đa định dạng (Polymorphic Data Extraction)
        ext = os.path.splitext(file_path)[1].lower()
        df = pd.read_csv(file_path) if ext == '.csv' else pd.read_excel(file_path)

        # 2. Chuẩn hóa định dạng thời gian (Temporal Data Normalization)
        if 'Last Updated' in df.columns:
            df['Last Updated'] = pd.to_datetime(df['Last Updated']).dt.strftime('%d/%m/%Y %H:%M')

        # 3. Giới hạn phạm vi dữ liệu (Dimensionality Reduction)
        df_target = df.iloc[:, :17].fillna("")
        data_values = df_target.values.tolist()

        # 4. Xác thực quyền truy cập và thiết lập phiên làm việc (Authentication & Session Establishment)
        creds = ServiceAccountCredentials.from_json_keyfile_name(json_key, scope)
        client = gspread.authorize(creds)
        sh = client.open_by_key("1did9sDSxBE9PAgstMuvXLhc6RKmQXR2OVugCCTBOHNM")
        worksheet = sh.worksheet("Trang tính2")

        # 5. Ghi dữ liệu hàng loạt (Batch Data Ingestion)
        print("[*] Đang cập nhật vùng A43:Q78 tại Trang tính 2...")
        worksheet.batch_clear(["A43:Q78"])
        worksheet.update(range_name='A43', values=data_values, value_input_option='USER_ENTERED')
        print(f"✨ HOÀN TẤT cập nhật Bot Gầy!")

    except Exception as e:
        print(f"❌ Lỗi Bot Gầy: {e}")


## GIAI ĐOẠN 5: XỬ LÝ THAM SỐ DÒNG LỆNH VÀ ĐIỀU PHỐI THỰC THI (CLI PARSING & ORCHESTRATION)
def main():
    parser = argparse.ArgumentParser(description="Unified Uma Bot")
    parser.add_argument("--week", type=int, default=1)
    parser.add_argument("--file", type=str, required=False)
    parser.add_argument("--bot", type=str, choices=["beos", "gaayf"], default="beos")

    args = parser.parse_args()

    file_path = get_file_path(args.file)
    if not file_path:
        print("❌ Không tìm thấy file dữ liệu!")
        return

    # Phân luồng thực thi dựa trên định danh thực thể (Role-based Execution Flow)
    if args.bot == "beos":
        run_beos_logic(args, file_path)
    else:
        run_gaayf_logic(file_path)


## GIAI ĐOẠN 6: KHỞI TẠO ĐIỂM NHẬP HỆ THỐNG (SYSTEM ENTRY POINT)
if __name__ == "__main__":
    main()