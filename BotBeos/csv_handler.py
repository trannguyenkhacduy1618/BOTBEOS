import pandas as pd
import io

def load_and_clean_csv(file_path):
    try:
        ## GIAI ĐOẠN 1: KHỞI TẠO VÀ TRÍCH XUẤT DỮ LIỆU THÔ (DATA INGESTION)
        df = pd.read_csv(file_path, encoding='utf-8', sep=None, engine='python')
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding='utf-8-sig', sep=None, engine='python')

    ## GIAI ĐOẠN 2: CHUẨN HÓA CẤU TRÚC DỮ LIỆU (STRUCTURAL NORMALIZATION)
    df.columns = df.columns.str.strip()

    ## GIAI ĐOẠN 3: ĐỊNH DANH VÀ TRÍCH LỌC BIẾN SỐ (VARIABLE SELECTION)
    df = df[["Name", "Total Fans"]]

    ## GIAI ĐOẠN 4: ĐỒNG BỘ HÓA ĐỊNH DẠNG ĐẦU RA (SCHEMATIC ALIGNMENT)
    df.columns = ["Ingame", "Total Fans"]

    ## GIAI ĐOẠN 5: TIỀN XỬ LÝ DỮ LIỆU DẠNG CHUỖI (STRING CLEANING)
    df["Ingame"] = df["Ingame"].astype(str).str.strip()

    ## GIAI ĐOẠN 6: CHUYỂN ĐỔI VÀ ĐỊNH LƯỢNG HÓA DỮ LIỆU SỐ (NUMERICAL TRANSFORMATION)
    df["Total Fans"] = (
        df["Total Fans"]
        .astype(str)
        .str.replace(",", "")
        .str.extract('(\d+)')[0]
        .fillna(0)
        .astype(int)
    )

    ## GIAI ĐOẠN 7: XÁC THỰC VÀ HOÀN TẤT TIẾN TRÌNH (VALIDATION & COMPLETION)
    print(f"✅ Đã xử lý xong file CSV: {len(df)} thành viên.")
    return df