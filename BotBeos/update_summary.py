import pandas as pd
import os

def update_totals_and_gain(file_path, sheet_instance):
    try:
        ## GIAI ĐOẠN 1: TIẾP NHẬN VÀ CHUẨN HÓA DỮ LIỆU ĐẦU VÀO (DATA INGESTION & NORMALIZATION)
        print(f"📊 Đang xử lý file: {os.path.basename(file_path)}")

        if file_path.endswith('.csv'):
            df_new = pd.read_csv(file_path)
        else:
            df_new = pd.read_excel(file_path)

        # Loại bỏ nhiễu định dạng và chuẩn hóa chuỗi định danh (Sanitization)
        df_new.columns = df_new.columns.str.strip()
        df_new['Name'] = df_new['Name'].astype(str).str.strip()

        ## GIAI ĐOẠN 2: TRUY VẤN TẬP ĐỊNH DANH TỪ HỆ THỐNG LƯU TRỮ (EXTERNAL IDENTIFIER RETRIEVAL)
        # Trích xuất danh sách thực thể từ cột C (C3:C32) trên Cloud Sheet
        names_in_sheet = sheet_instance.get("C3:C32")

        total_fans_values = []
        monthly_gain_values = []

        ## GIAI ĐOẠN 3: THỰC THI THUẬT TOÁN ĐỐI SOÁT VÀ TRA CỨU TƯƠNG QUAN (DATA MATCHING & MAPPING)
        for row in names_in_sheet:
            # Kiểm tra tính toàn vẹn của bản ghi (Data Integrity Check)
            if not row or not str(row[0]).strip():
                total_fans_values.append([""])
                monthly_gain_values.append([""])
                continue

            name = str(row[0]).strip()
            # Thực hiện tra cứu không phân biệt hoa thường (Case-insensitive Lookup)
            match = df_new[df_new['Name'].str.lower() == name.lower()]

            if not match.empty:
                # Trích xuất các biến số định lượng (Quantitative Feature Extraction)
                total = int(match.iloc[0]['Total Fans'])
                gain = int(match.iloc[0]['Monthly Gain'])

                print(f"✅ Khớp: {name} -> {total}")
                total_fans_values.append([total])
                monthly_gain_values.append([gain])
            else:
                # Thiết lập giá trị mặc định cho thực thể không tồn tại (Defaulting)
                total_fans_values.append([0])
                monthly_gain_values.append([0])

        ## GIAI ĐOẠN 4: ĐỒNG BỘ HÓA DỮ LIỆU ĐẦU RA (DATA PERSISTENCE & SYNCHRONIZATION)
        # Cập nhật kết quả lên các vùng chỉ định (U3:U32 và V3:V32)
        sheet_instance.update("U3:U32", total_fans_values)
        sheet_instance.update("V3:V32", monthly_gain_values)

        return True
    except Exception as e:
        # Cơ chế quản lý ngoại lệ và báo cáo lỗi hệ thống (Exception Management)
        print(f"❌ Lỗi: {str(e)}")
        return False