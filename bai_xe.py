"""Bãi đỗ xe điện GrabBike nhiều hàng, nhiều cột tại trạm sạc."""


def _is_positive_int(value):
    """True nếu value là số nguyên dương thật sự (loại bool, float, str)."""
    return type(value) is int and value > 0


def make_lot(rows, cols):
    """Bãi đỗ rows hàng x cols cột, mỗi ô là None (trống); mỗi hàng là một list riêng. rows, cols phải là số nguyên dương, nếu không báo ValueError("Kích thước bãi không hợp lệ")."""
    if not (_is_positive_int(rows) and _is_positive_int(cols)):
        raise ValueError("Kích thước bãi không hợp lệ")
    # List comprehension chạy biểu thức [None] * cols lại cho mỗi hàng,
    # nên mỗi hàng là một list mới, không dùng chung tham chiếu.
    return [[None] * cols for _ in range(rows)]


def find(lot, code):
    """Bộ (hàng, cột) của xe có mã code; không có trả None."""
    for r, row in enumerate(lot):
        for c, cell in enumerate(row):
            if cell == code:
                return (r, c)
    return None


def park(lot, code):
    """Đỗ xe vào ô trống đầu tiên theo thứ tự hàng 0 trái sang phải, rồi hàng 1...; trả (hàng, cột). Xe đã có trong bãi hoặc bãi đầy trả None."""
    first_empty = None
    # Duyệt bãi đúng một lần: vừa ghi nhớ ô trống đầu tiên, vừa kiểm tra xe trùng.
    for r, row in enumerate(lot):
        for c, cell in enumerate(row):
            if cell is None:
                if first_empty is None:
                    first_empty = (r, c)
            elif cell == code:
                return None  # xe đã có trong bãi: từ chối, bãi giữ nguyên
    if first_empty is None:
        return None  # bãi đầy
    r, c = first_empty
    lot[r][c] = code
    return first_empty


def leave(lot, code):
    """Xe rời bãi: ô của xe trở về None; trả True nếu có xe đó."""
    spot = find(lot, code)
    if spot is None:
        return False
    r, c = spot
    lot[r][c] = None
    return True


def slot_number(lot, row, col):
    """Số thứ tự ô (đếm từ 1) in trên vạch sơn: đánh số theo từng hàng, trái sang phải."""
    if not lot or not (0 <= row < len(lot)) or not (0 <= col < len(lot[0])):
        raise IndexError("Ô ngoài bãi")
    cols = len(lot[0])
    return row * cols + col + 1


def occupancy(lot):
    """List số xe đang đỗ ở từng hàng."""
    return [sum(1 for cell in row if cell is not None) for row in lot]


if __name__ == "__main__":
    lot = make_lot(2, 3)
    for code in ("XE01", "XE02", "XE03", "XE04"):
        spot = park(lot, code)
        print(f"{code} đỗ tại {spot}, ô số {slot_number(lot, *spot)}")
    print("Đỗ lại XE02:", park(lot, "XE02"))
    print("XE02 rời bãi:", leave(lot, "XE02"), "| XE09 rời bãi:", leave(lot, "XE09"))
    print("XE05 đỗ tại:", park(lot, "XE05"), "| số xe mỗi hàng:", occupancy(lot))
    print("XE06, XE07 đỗ tại:", park(lot, "XE06"), park(lot, "XE07"), "| bãi:", lot)
