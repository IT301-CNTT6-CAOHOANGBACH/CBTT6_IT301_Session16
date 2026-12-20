# Phân tích và thiết kế: bán hàng Phúc Long

## 1. Input / Output theo code

`make_menu()` trả dict theo thứ tự `TS01`, `TD02`, `CF03`, `TV04`, `MT05`; mỗi giá trị là `(tên món, giá đồng)`. `main()` tạo `sales = {}` một lần khi bắt đầu ca.

| Chức năng | Input | Xử lý và output |
|---|---|---|
| 1. Xem thực đơn | Lựa chọn `1` | `main()` duyệt `menu.items()` và in `MÃ \| Tên \| Giáđ`, giữ nguyên thứ tự của thực đơn; giá được định dạng bằng `money()`. |
| 2. Bán món | Lựa chọn `2`, mã món và số ly dạng chuỗi | `sell()` xóa khoảng trắng hai đầu, đổi mã thành chữ hoa, kiểm tra mã trong `menu`, rồi kiểm tra số nguyên từ 1 đến 20. Nếu hợp lệ, cộng trực tiếp vào `sales[mã]` và trả `(tên món, tổng số ly trong ca)`. CLI báo `Đã bán <tên>. Trong ca: <tổng> ly`. |
| 3. Thống kê ca | Lựa chọn `3` | `shift_report()` duyệt thực đơn theo thứ tự, tạo một dòng cho mỗi mã có số lượng bán: `<tên>: <số ly> ly, <doanh thu>đ`; dòng cuối luôn là `Tổng doanh thu: <tiền>đ`. Khi chưa bán, danh sách chỉ có `Tổng doanh thu: 0đ`. |
| 4. Món bán chạy nhất | Lựa chọn `4` | `best_sellers()` trả `(danh sách tên món, số ly cao nhất)`. CLI in tất cả tên đồng hạng theo thứ tự thực đơn trên một dòng `Bán chạy nhất: <các tên> (<số ly> ly)`. Ca rỗng gây `ValueError("Ca này chưa bán món nào")`. |
| 5. Thoát | Lựa chọn `5` | In `Đã chốt ca. Tạm biệt!` rồi kết thúc vòng lặp. |
| Lựa chọn không hợp lệ | Bất kỳ nội dung nào khác ngoài `1`–`5` | In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi tiếp tục menu. |

Các lỗi nghiệp vụ được `main()` trình bày bằng tiền tố `Lỗi: `. Mã không tồn tại báo chính xác `Không có món <MÃ>` sau chuẩn hóa; số ly sai báo `Số ly phải từ 1 đến 20`. Mã món được xác thực trước số ly. Chuỗi rỗng, chữ, số âm, `0`, `21`, và chuỗi thập phân như `2.5` đều bị từ chối. Kiểm tra xong toàn bộ dữ liệu mới cập nhật dict, vì vậy bán lỗi không thay đổi `sales`.

## 2. Luồng chương trình

1. Tạo thực đơn bằng `make_menu()` và dict doanh số rỗng.
2. In tiêu đề và năm chức năng; đọc lựa chọn.
3. Với lựa chọn 1, in các món theo thứ tự của `menu`.
4. Với lựa chọn 2, đọc mã và số ly, gọi `sell()`. Khi hợp lệ, một tra cứu/tăng số đếm trực tiếp cập nhật dict; khi sai, in lỗi và quay lại menu.
5. Với lựa chọn 3, in các dòng do `shift_report()` trả về, kể cả dòng tổng doanh thu khi ca chưa bán.
6. Với lựa chọn 4, in món/món đồng hạng; nếu dict rỗng, in `Lỗi: Ca này chưa bán món nào`.
7. Với lựa chọn 5, in lời chốt ca và dừng. Lựa chọn khác báo lỗi và tiếp tục.

## 3. Chạy tay `sales` theo kịch bản kiểm tra CLI

| Sự kiện bán | Kết quả | `sales` sau sự kiện |
|---|---|---|
| Bắt đầu ca; xem món; yêu cầu món bán chạy | Chưa bán, không thay đổi dữ liệu | `{}` |
| Bán `td02`, 3 ly | Chuẩn hóa mã thành `TD02`; bán thành công | `{"TD02": 3}` |
| Bán `XX99`, 1 ly | Mã không tồn tại; không cập nhật | `{"TD02": 3}` |
| Bán `CF03`, 25 ly | Số ly ngoài khoảng; không cập nhật | `{"TD02": 3}` |
| Bán `CF03`, 3 ly | Bán thành công | `{"TD02": 3, "CF03": 3}` |
| Bán `TD02`, 1 ly | Cộng dồn số đã bán | `{"TD02": 4, "CF03": 3}` |
| Thống kê | Theo thứ tự thực đơn: Trà đào 4 ly (200.000đ), Cà phê sữa 3 ly (135.000đ), tổng 335.000đ | Không thay đổi |
| Món bán chạy nhất | Trà đào (4 ly) | Không thay đổi |

Thứ tự phần tử khi biểu diễn dict trên phản ánh các lần ghi; thứ tự báo cáo luôn lấy từ `menu`, không phụ thuộc thứ tự ghi nhận.

## 4. So sánh list và dict đếm

| Tiêu chí | List lưu từng lần bán | Dict cộng dồn theo mã |
|---|---|---|
| Lưu trữ một lần bán | Thêm `(mã, số ly)` vào list, trung bình `O(1)` | Tra mã món và đọc/cộng/ghi khóa trong dict, trung bình `O(1)` |
| Dữ liệu sau `n` lần bán | Có `n` bản ghi, kể cả nhiều lần bán cùng mã | Tối đa `k` khóa, với `k` là số món đã bán và `k ≤ m` |
| Thống kê cuối ca | Phải đọc lại các giao dịch; nếu đếm riêng từng món thì `O(n × m)` | Duyệt `m` món trong menu để tính số ly/doanh thu, `O(m)` |
| Tìm món bán chạy nhất | Cần tổng hợp giao dịch trước; cách quét list cho từng món có thể `O(n × m)` | Duyệt `m` món, `O(m)` |
| Mã chữ thường | Có nguy cơ tách thành khóa khác nếu không chuẩn hóa | `sell()` chuẩn hóa `strip().upper()` trước tra cứu/cập nhật |

Ở đây `m` là số món trong menu, `n` là số lần bán và `k` là số mã có phát sinh. Với mỗi lần bán mới, `sell()` không duyệt menu hay danh sách bán; cập nhật là thời gian trung bình `O(1)` (trường hợp xấu của hash table có thể cao hơn). Toàn bộ `n` lần bán là trung bình `O(n)`. Mỗi lượt thống kê doanh thu hoặc tìm món bán chạy là `O(m)` và không phụ thuộc `n`; xem thực đơn cũng `O(m)`. Bộ nhớ doanh số là `O(k)`.

Dict phù hợp vì yêu cầu là đếm tần suất theo mã: khóa mã chuẩn hóa xác định duy nhất một món, giá trị là tổng số ly. Mỗi giao dịch cập nhật ngay bộ đếm, tránh lưu và đếm lại hàng loạt bản ghi vào cuối ca.
