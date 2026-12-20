# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Input | Output hợp lệ | Edge case / thông báo |
|---|---|---|---|
| Tạo đơn | Số điện thoại, chuỗi thuốc | `Đã tạo đơn DTxxxx.` | SĐT sai: lỗi bắt buộc; dòng sai: `Dòng thuốc sai dạng: <phần sai>`; trùng: `Thuốc lặp trong đơn: <MÃ>` |
| Danh sách đơn | Số điện thoại, lựa chọn `1` | `Các đơn: DT0001, DT0003` | Chưa có đơn: `Khách <số> chưa có đơn` |
| Thuốc mua nhiều nhất | Số điện thoại, lựa chọn `2` | `Mua nhiều nhất: VITC (4)` | Chưa có đơn hoặc số lượng bằng nhau: giữ thuốc xuất hiện trước |
| Hủy đơn | Mã đơn | `Đã hủy đơn của khách <số>.` | Không tồn tại: `Không có đơn <MÃ>` |
| Thoát | Chọn `4` | `Đang lưu 3 đơn. Tạm biệt!` | Chỉ thoát ở `4`; các lựa chọn khác báo lỗi và tiếp tục |

## 2. Luồng chương trình

1. `make_book()` tạo hai dict: `orders` và `by_phone`, đồng thời có `next = 1`.
2. Khi tạo đơn, bỏ khoảng trắng trong chuỗi số điện thoại và kiểm tra đúng 10 chữ số, bắt đầu bằng `0`.
3. `parse_items()` tách bằng dấu phẩy; mỗi phần phải có mã 2-8 ký tự chữ/số, ký tự `x` và số lượng 1-10. Chuẩn hóa mã hoa và dùng `set` để phát hiện trùng.
4. Chỉ sau khi số điện thoại và toàn bộ thuốc hợp lệ mới sinh `DTxxxx`, ghi vào hai dict và tăng `next`.
5. Tra cứu lấy trực tiếp danh sách mã đơn trong `by_phone`; tổng thuốc chỉ duyệt các đơn của khách đó.
6. Hủy tìm mã trong `orders`, xóa khỏi `orders` và danh sách trong `by_phone`; xóa luôn khóa khách nếu danh sách rỗng.
7. Menu bắt mọi `ValueError`, in `Lỗi: ...`, và không dừng chương trình.

Mã giả:

```text
tao_don(phone, text):
    phone = phone.trim()
    if phone không hợp lệ: loi
    items = parse_items(text)
    code = DT + next (4 chữ số)
    orders[code] = {phone, items}
    by_phone.setdefault(phone, []).append(code)
    next = next + 1
```

## 3. Hai dict sau từng thao tác

Tình huống màn hình mẫu bắt đầu sau `make_book()`:

| Thao tác | `orders` | `by_phone` |
|---|---|---|
| Khởi tạo | `DT0001: {0912345678, PARA x2 VITC x1}`, `DT0002: {0987654321, AMOX x1}`, `DT0003: {0912345678, VITC x3}` | `0912345678: [DT0001, DT0003]`, `0987654321: [DT0002]` |
| Tạo `0987654321 / AMOX x2` | Bản mẫu; thêm `DT0004: {0987654321, AMOX x2}` | Thêm `DT0004` vào `[DT0002, DT0004]`; `next` trở thành 5 |
| Hủy `DT0001` | Xóa `DT0001`, giữ các đơn còn lại | `0912345678: [DT0003]` |
| Hủy `DT0001` lần hai | Không đổi và báo `Không có đơn DT0001` | Không đổi |
| Hủy `DT0003` | Xóa `DT0003` | Xóa khóa `0912345678` khỏi `by_phone` |
| Tra cứu `0912345678` lúc này | Không đổi | Không có khóa, báo `Khách 0912345678 chưa có đơn` |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

Mã đơn được tạo sau khi số điện thoại và toàn bộ dòng thuốc đã qua kiểm tra. Nếu parse hoặc trùng thuốc lỗi, hàm chưa ghi `orders`, chưa ghi `by_phone`, và chưa tăng `next`. Nhờ vậy đơn sai không chiếm số thứ tự và các dict luôn đồng bộ.

Tra danh sách của một khách: lấy `by_phone[phone]` là `O(1)` trung bình rồi copy/trả danh sách; với `k` mã đơn khách thì thêm `O(k)`. Không duyệt 30.000 đơn toàn sổ.

Tổng thuốc của khách duyệt `k` đơn của khách và số dòng trong các đơn đó, nên xấp xỉ `O(k*m)` (mỗi đơn có tối đa số dòng thuốc của nó). Mỗi lần tra là nhanh; hủy cần tìm/tim trong danh sách khách `O(k)` bằng danh sách.

## 5. So sánh dict với duyệt toàn bộ list đơn

Tra bằng dict: trung bình `O(1)` để tìm danh sách theo số điện thoại, sau đó chỉ xử lý đơn của khách. Duyệt toàn bộ `orders`: phải quét `n` đơn để lọc khách, xấp xỉ `O(n)`. Với 30.000 đơn/3.000 khách và 3.000 lần tra, cách dict tránh 90 triệu phép lọc tiềm năng và đáp ứng giới hạn thực tế.

## 6. Vai trò của `setdefault` và `set`

`dict.setdefault(phone, []).append(order_code)` vừa đảm bảo khóa khách tồn tại, vừa thêm mã đơn theo thứ tự tạo, không cần kiểm tra thủ công. `set` trong `parse_items()` lưu mã đã chuẩn hóa hoa để phát hiện trùng trong cùng một đơn theo trung bình `O(1)`.

## 7. Đo hiệu năng thực tế

Trong môi trường chạy bài, tạo 30.000 đơn cho 3.000 khách và thực hiện 3.000 lần tra danh sách mất `0.235092 giây`; tổng số mã đơn tra được là `30000`. Kết quả nhỏ hơn giới hạn `3 giây`, đồng thời có `python kiem_tra.py` đạt `5/5` mục.
