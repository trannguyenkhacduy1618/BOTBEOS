def match_data(gs_data, df):
    values = []

    for row in gs_data:
        ## GIAI ĐOẠN 1: TRUY VẤN VÀ ĐỊNH DANH KHÓA CHÍNH (KEY DISCOVERY & IDENTIFICATION)
        ingame_key = None
        for k in row.keys():
            if k.strip().lower() == "ingame":
                ingame_key = k
                break

        if not ingame_key:
            print("❌ Không tìm thấy cột Ingame")
            return []

        ## GIAI ĐOẠN 2: TRÍCH XUẤT VÀ CHUẨN HÓA THÔNG TIN ĐỐI CHIẾU (LOOKUP VALUE NORMALIZATION)
        ingame = str(row[ingame_key]).strip()

        ## GIAI ĐOẠN 3: THỰC THI THUẬT TOÁN TRA CỨU TƯƠNG QUAN (RELATIONAL LOOKUP EXECUTION)
        match = df[df["Ingame"] == ingame]

        ## GIAI ĐOẠN 4: PHÂN TÍCH KẾT QUẢ VÀ TRÍCH XUẤT GIÁ TRỊ ĐỊNH LƯỢNG (MATCH EVALUATION & VALUE EXTRACTION)
        if not match.empty:
            val = int(match.iloc[0]["Total Fans"])
            values.append([val])
        else:
            # Xử lý trường hợp ngoại lệ khi không tìm thấy dữ liệu tương ứng (Exception Handling)
            print("Không thấy:", ingame)
            values.append([""])

    ## GIAI ĐOẠN 5: TỔNG HỢP VÀ TRẢ VỀ TẬP DỮ LIỆU ĐÃ ĐỐI SOÁT (DATA AGGREGATION & RETURN)
    return values