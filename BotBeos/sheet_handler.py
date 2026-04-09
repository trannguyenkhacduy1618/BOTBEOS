import gspread
from oauth2client.service_account import ServiceAccountCredentials

def connect_sheet(sheet_url):
    ## GIAI ĐOẠN 1: THIẾT LẬP QUYỀN TRUY CẬP VÀ XÁC THỰC API (API AUTHENTICATION & AUTHORIZATION)
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]

    # Khởi tạo định danh bảo mật từ tệp cấu hình JSON (Credential Initialization)
    creds = ServiceAccountCredentials.from_json_keyfile_name(
        "credentials.json", scope
    )

    # Thiết lập phiên làm việc được ủy quyền (Authorized Session Establishment)
    client = gspread.authorize(creds)
    return client.open_by_url(sheet_url).sheet1

def get_sheet_data(sheet):
    ## GIAI ĐOẠN 2: TRUY VẤN VÀ CẤU TRÚC HÓA TẬP DỮ LIỆU SƠ CẤP (PRIMARY DATA INGESTION)
    data = sheet.get_all_values()

    # Xác định chỉ mục tiêu đề cấu trúc (Structural Header Mapping)
    header_row_index = 1

    headers = [h.strip() for h in data[header_row_index]]
    print("DEBUG HEADERS:", headers)

    # Phân tách tập dữ liệu thực thể (Entity Data Segregation)
    rows = data[header_row_index + 1:]

    result = []

    ## GIAI ĐOẠN 3: CHUYỂN ĐỔI SANG ĐỊNH DẠNG ĐỐI TƯỢNG ÁNH XẠ (OBJECT RELATIONAL MAPPING)
    for row in rows:
        row_dict = {}
        for i in range(len(headers)):
            key = headers[i] if headers[i] else f"col_{i}"
            value = row[i] if i < len(row) else ""
            row_dict[key] = value
        result.append(row_dict)

    return result

def update_column(sheet, col_letter, values, start_row):
    ## GIAI ĐOẠN 4: ĐỊNH VỊ PHẠM VI VÀ ĐỒNG BỘ HÓA DỮ LIỆU ĐẦU RA (SYNCHRONOUS DATA PERSISTENCE)
    end_row = start_row + len(values) - 1
    range_update = f"{col_letter}{start_row}:{col_letter}{end_row}"

    print("DEBUG RANGE:", range_update)

    # Thực thi tiến trình cập nhật ô dữ liệu (Cell Range Update Execution)
    sheet.update(range_update, values)