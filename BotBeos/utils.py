def validate_week(week, column_map):
    if week not in column_map:
        raise ValueError("Tuần phải từ 1-4")