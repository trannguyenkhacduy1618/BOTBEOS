import pandas as pd

def load_and_clean_excel(file_path):
    ## GIAI ĐOẠN 1: TIẾP NHẬN VÀ KHỞI TẠO TẬP DỮ LIỆU (DATA INGESTION)
    df = pd.read_excel(file_path)

    ## GIAI ĐOẠN 2: CHIẾT XUẤT CÁC THÀNH PHẦN ĐẶC TRƯNG (FEATURE EXTRACTION)
    df = df[["Name", "Total Fans"]]

    ## GIAI ĐOẠN 3: TÁI CẤU TRÚC ĐỊNH DANH THUỘC TÍNH (SCHEMA MAPPING)
    df.columns = ["Ingame", "Total Fans"]

    ## GIAI ĐOẠN 4: CHUẨN HÓA DỮ LIỆU DẠNG ĐỊNH DANH (NOMINAL DATA NORMALIZATION)
    df["Ingame"] = df["Ingame"].astype(str).str.strip()

    ## GIAI ĐOẠN 5: CHUYỂN ĐỔI VÀ ĐỊNH LƯỢNG HÓA BIẾN SỐ (NUMERIC TRANSFORMATION)
    df["Total Fans"] = (
        df["Total Fans"]
        .astype(str)
        .str.replace(",", "")
        .astype(int)
    )

    ## GIAI ĐOẠN 6: HOÀN TẤT VÀ XUẤT DỮ LIỆU CHUẨN (OUTPUT GENERATION)
    return df