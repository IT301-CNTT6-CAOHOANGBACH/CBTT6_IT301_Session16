"""Bán hàng và thống kê món trong ca của quầy Phúc Long."""


def make_menu():
    """Có sẵn. Mã món -> (tên món, giá đồng)."""
    return {"TS01": ("Trà sữa Phúc Long", 55000), "TD02": ("Trà đào", 50000),
            "CF03": ("Cà phê sữa", 45000), "TV04": ("Trà vải", 50000), "MT05": ("Matcha đá xay", 65000)}


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def sell(menu, sales, code_text, qty_text):
    """Ghi một lần bán; trả (tên món, tổng số ly của món trong ca)."""
    code = code_text.strip().upper()
    if code not in menu:
        raise ValueError(f"Không có món {code}")

    # Chỉ chấp nhận chuỗi biểu diễn số nguyên để số thập phân không bị làm tròn/cắt cụt.
    try:
        if not isinstance(qty_text, str):
            raise ValueError
        quantity = int(qty_text)
    except ValueError:
        raise ValueError("Số ly phải từ 1 đến 20") from None
    if not 1 <= quantity <= 20:
        raise ValueError("Số ly phải từ 1 đến 20")

    # Cả tra cứu món và cập nhật số lượng đều là thao tác dict, không quét dữ liệu bán.
    total_quantity = sales.get(code, 0) + quantity
    sales[code] = total_quantity
    return menu[code][0], total_quantity


def shift_report(menu, sales):
    """Các dòng thống kê: mỗi món đã bán (theo thứ tự thực đơn) và dòng tổng doanh thu."""
    report_lines = []
    total_revenue = 0
    for code, (name, price) in menu.items():
        quantity = sales.get(code, 0)
        if quantity:
            revenue = quantity * price
            total_revenue += revenue
            report_lines.append(f"{name}: {quantity} ly, {money(revenue)}đ")

    report_lines.append(f"Tổng doanh thu: {money(total_revenue)}đ")
    return report_lines


def best_sellers(menu, sales):
    """Tên các món bán nhiều ly nhất (bằng nhau thì liệt kê hết, theo thứ tự thực đơn) và số ly."""
    if not sales:
        raise ValueError("Ca này chưa bán món nào")

    highest_quantity = 0
    names = []
    for code, (name, _) in menu.items():
        quantity = sales.get(code, 0)
        if quantity > highest_quantity:
            highest_quantity = quantity
            names = [name]
        elif quantity == highest_quantity and quantity > 0:
            names.append(name)

    return names, highest_quantity
