"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""

import re


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    result = []
    seen = set()

    for part in text.split(","):
        bad_part = part.strip()
        match = re.fullmatch(r"([A-Za-z0-9]{2,8})\s+[xX]\s*([0-9]+)", bad_part)
        if match is None:
            raise ValueError("Dòng thuốc sai dạng: " + bad_part)

        medicine = match.group(1).upper()
        quantity = int(match.group(2))
        if quantity < 1 or quantity > 10:
            raise ValueError("Dòng thuốc sai dạng: " + bad_part)
        if medicine in seen:
            raise ValueError("Thuốc lặp trong đơn: " + medicine)

        # Set giúp phát hiện nhanh thuốc đã xuất hiện trong chính đơn này.
        seen.add(medicine)
        result.append((medicine, quantity))

    return result


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    phone = "".join(phone_text.split())
    if re.fullmatch(r"0[0-9]{9}", phone) is None:
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    items = parse_items(items_text)
    order_code = "DT%04d" % book["next"]

    # Chỉ thay đổi trạng thái sau khi toàn bộ số điện thoại và dòng thuốc hợp lệ.
    book["orders"][order_code] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_code)
    book["next"] += 1
    return order_code


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = "".join(phone_text.split())
    order_codes = book["by_phone"].get(phone)
    if not order_codes:
        raise ValueError("Khách " + phone + " chưa có đơn")
    # Danh sách được cập nhật theo thứ tự tạo và hủy nên không cần duyệt toàn bộ đơn.
    return list(order_codes)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    phone = "".join(phone_text.split())
    order_codes = book["by_phone"].get(phone)
    if not order_codes:
        raise ValueError("Khách " + phone + " chưa có đơn")

    totals = {}
    for order_code in order_codes:
        for medicine, quantity in book["orders"][order_code]["items"]:
            totals[medicine] = totals.get(medicine, 0) + quantity

    if not totals:
        raise ValueError("Khách " + phone + " chưa có đơn")

    top_name = None
    top_quantity = -1
    for medicine, quantity in totals.items():
        if quantity > top_quantity:
            top_name = medicine
            top_quantity = quantity
    return top_name, top_quantity


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_code = order_text.strip().upper()
    order = book["orders"].get(order_code)
    if order is None:
        raise ValueError("Không có đơn " + order_code)

    phone = order["phone"]
    del book["orders"][order_code]
    phone_orders = book["by_phone"].get(phone)
    if phone_orders is not None:
        phone_orders.remove(order_code)
        if not phone_orders:
            del book["by_phone"][phone]
    return phone
