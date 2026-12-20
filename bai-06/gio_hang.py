"""Giỏ hàng Hasaki: gộp sản phẩm trùng, giữ thứ tự thêm, đo bộ nhớ list, set, dict."""
import re
import sys


_LINE_PATTERN = re.compile(r"([A-Za-z0-9]{4,10})\s+[xX]\s*([0-9]+)")


def parse_line(text):
    """(SKU in hoa, số lượng) từ chuỗi "SKU xSỐ"; SKU 4 đến 10 chữ cái hoặc chữ số, số lượng 1 đến 50."""
    line = text.strip()
    match = _LINE_PATTERN.fullmatch(line)
    if match is None:
        raise ValueError(f"Dòng sản phẩm sai dạng: {line}")

    sku = match.group(1).upper()
    quantity_text = match.group(2).lstrip("0") or "0"
    if len(quantity_text) > 2:
        raise ValueError(f"Dòng sản phẩm sai dạng: {line}")
    quantity = int(quantity_text)
    if not 1 <= quantity <= 50:
        raise ValueError(f"Dòng sản phẩm sai dạng: {line}")
    return sku, quantity


def add_item(cart, text):
    """Thêm vào giỏ (dict SKU -> số lượng, giữ thứ tự thêm lần đầu); trả (SKU, số lượng mới)."""
    sku, quantity = parse_line(text)
    new_quantity = cart.get(sku, 0) + quantity
    if new_quantity > 50:
        raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")

    # Assigning an existing dict key changes its value without moving its position.
    cart[sku] = new_quantity
    return sku, new_quantity


def remove_item(cart, sku_text):
    """Bỏ sản phẩm khỏi giỏ; trả số lượng đã bỏ."""
    sku = sku_text.strip().upper()
    if sku not in cart:
        raise ValueError(f"Giỏ không có {sku}")
    return cart.pop(sku)


def merge_lines(cart, pasted):
    """Gộp nhiều dòng cách nhau dấu chấm phẩy vào giỏ; kiểm tra hết trước khi thêm (lỗi thì giỏ không đổi). Trả số dòng."""
    additions = {}
    lines = pasted.split(";")

    # Validate and accumulate into a temporary dict so a bad later line is atomic.
    for line in lines:
        sku, quantity = parse_line(line)
        total = additions.get(sku, cart.get(sku, 0)) + quantity
        if total > 50:
            raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
        additions[sku] = total

    cart.update(additions)
    return len(lines)


def memory_report(sizes):
    """Mỗi n: (n, byte list, byte set, byte dict) của riêng vùng chứa với n SKU khác nhau (sys.getsizeof)."""
    rows = []
    for size in sizes:
        skus = [f"HS{index:06d}" for index in range(size)]
        sku_set = set(skus)
        sku_dict = dict.fromkeys(skus, 1)
        rows.append((
            size,
            sys.getsizeof(skus),
            sys.getsizeof(sku_set),
            sys.getsizeof(sku_dict),
        ))
    return rows
