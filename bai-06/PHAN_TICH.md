# Phân tích và thiết kế: Hasaki Cart Merge CLI

## 1. Cấu trúc dữ liệu

Giỏ hàng là `dict[str, int]`: khóa là SKU đã chuẩn hóa thành chữ hoa, giá trị là số lượng từ 1 đến 50. Python duy trì thứ tự chèn của khóa trong dict. Gán lại giá trị cho khóa đã có không đổi vị trí; xóa rồi thêm lại sẽ tạo vị trí mới ở cuối.

Giỏ khởi tạo: `SRM0101: 2`, `TONER22: 1`.

## 2. Input / Output

| Chức năng | Input | Kết quả thành công | Trường hợp lỗi / biên |
|---|---|---|---|
| 1. Xem giỏ | Không có | In `SKU xSỐ_LƯỢNG`, phân cách bằng dấu phẩy theo thứ tự chèn. Giỏ rỗng in `Giỏ hàng trống.` | Không thay đổi giỏ. |
| 2. Thêm sản phẩm | Một dòng `SKU xSỐ_LƯỢNG` | SKU mới được thêm cuối; SKU trùng được cộng số lượng tại vị trí cũ. CLI báo `Giỏ có <SKU> x<SỐ_LƯỢNG_MỚI>.` | Sai định dạng, SKU 4–10 ký tự không phải chữ/số hoặc số lượng ngoài 1–50: `Dòng sản phẩm sai dạng: <dòng>`. Tổng vượt 50: `Mỗi sản phẩm tối đa 50 cái: <SKU>`. Cả hai lỗi không thay đổi giỏ. |
| 3. Bỏ sản phẩm | SKU bất kỳ; khoảng trắng ngoài được bỏ, chữ thường đổi thành chữ hoa | Nếu có, xóa SKU khỏi dict và báo `Đã bỏ <số lượng> sản phẩm.` | Nếu không có (kể cả SKU sai/không tồn tại), báo `Giỏ không có <SKU_ĐÃ_CHUẨN_HÓA>`. |
| 4. Dán nhiều dòng | Các dòng `SKU xSỐ_LƯỢNG`, phân cách `;` | Cộng dồn SKU trùng; SKU mới theo thứ tự xuất hiện đầu tiên; báo số dòng đã gộp và số SKU trong giỏ. | Mỗi dòng được kiểm tra, kể cả dòng rỗng. Một dòng sai hoặc tổng của SKU vượt 50 làm toàn thao tác thất bại, không có cập nhật nào được áp dụng. Báo lỗi đúng định dạng như chức năng 2. |
| 5. Đo bộ nhớ | Không có; chạy với n = 1.000, 10.000, 100.000 | In tiêu đề và một hàng cho mỗi n: `n | list (byte) | set (byte) | dict (byte)`. | Số đo lấy tại thời điểm chạy bằng `sys.getsizeof`, không hardcode. |
| 6. Thoát | Lựa chọn `6` | In `Đã lưu giỏ hàng. Tạm biệt!` rồi kết thúc. | Lựa chọn khác `1`–`6` in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và tiếp tục vòng lặp. |

SKU không phân biệt hoa thường, được chuẩn hóa chữ hoa. Dòng sản phẩm cần có SKU dài 4–10 ký tự ASCII chữ/số, ký tự `x` hoặc `X`, và số lượng nguyên từ 1 đến 50. Ví dụ dòng rỗng, thiếu `x`, SKU quá ngắn/quá dài/có dấu câu, lượng 0/51 hoặc số thập phân đều bị từ chối.

## 3. Luồng xử lý / mã giả

```text
Khởi tạo dict với SRM0101: 2 và TONER22: 1
Lặp:
    In tiêu đề và menu; đọc lựa chọn
    Nếu 1: hiển thị các cặp theo thứ tự dict
    Nếu 2: phân tích dòng; kiểm tra giới hạn tổng; rồi mới gán SKU
    Nếu 3: chuẩn hóa SKU; nếu có thì xóa, nếu không thì báo lỗi
    Nếu 4:
        Tách chuỗi theo dấu chấm phẩy
        Phân tích từng dòng và cộng vào dict tạm, giữ thứ tự lần đầu
        Sau mỗi dòng, kiểm tra tổng hiện có + phần dán không vượt 50
        Nếu bất kỳ dòng nào lỗi: báo lỗi, không chạm dict giỏ
        Nếu tất cả hợp lệ: cập nhật giỏ từ dict tạm
    Nếu 5: tạo list, set, dict n phần tử; đo vùng chứa bằng getsizeof
    Nếu 6: in lời chào tạm biệt và kết thúc
    Nếu lựa chọn không hợp lệ: báo lỗi, tiếp tục
```

Trong thao tác dán, dict tạm lưu tổng số lượng cuối cùng cho mỗi SKU. Mọi phân tích và kiểm tra giới hạn diễn ra trước `cart.update(...)`; do đó lỗi ở cả dòng sau cùng hoặc tổng vượt 50 đều đảm bảo tính nguyên tử. `dict.update` không di chuyển các khóa đã có, đồng thời thêm khóa mới theo thứ tự lần đầu chúng xuất hiện trong nội dung dán.

## 4. Độ phức tạp: dict và list các cặp

- Với dict, tra cứu/cộng số lượng theo SKU mất **O(1) trung bình**; trường hợp xấu nhất có thể O(n). Cập nhật khóa đã có không quét toàn giỏ. Dict của Python giữ thứ tự chèn, nên vừa gộp trùng nhanh vừa hiển thị được thứ tự thêm lần đầu.
- Với list các cặp `(SKU, số lượng)`, mỗi lần thêm phải tìm SKU trùng bằng cách duyệt tối đa n phần tử, tức **O(n)** mỗi lần thêm (nếu chưa có phải duyệt hết rồi mới nối). Thêm m sản phẩm vào giỏ tăng dần có thể cần **O(m²)** phép so sánh.
- Dict có chi phí bộ nhớ lớn hơn, nhưng phù hợp khi giỏ lớn và cần gộp SKU thường xuyên.

## 5. Số đo bộ nhớ thực tế

Đo bằng `sys.getsizeof` trên Python 3.12 đang chạy trong môi trường bài tập. Tập SKU tạo ra có n khóa duy nhất. Số liệu đo đúng vùng chứa list, set, dict; không cộng bộ nhớ chuỗi SKU hay các đối tượng số lượng.

| n | list (byte) | set (byte) | dict (byte) | set / list | dict / list |
|---:|---:|---:|---:|---:|---:|
| 1.000 | 8.856 | 32.984 | 26.032 | 3,72x | 2,94x |
| 10.000 | 85.176 | 524.504 | 207.616 | 6,16x | 2,44x |
| 100.000 | 800.984 | 4.194.520 | 3.844.864 | 5,24x | 4,80x |

Các số byte ở bảng là kết quả chạy thực tế chức năng đo bộ nhớ trên máy này. Tỷ lệ là kích thước set hoặc dict chia cho kích thước list tại cùng n, làm tròn hai chữ số thập phân.

`sys.getsizeof` đo kích thước trực tiếp của đối tượng vùng chứa theo cách triển khai Python hiện tại; nó không đo đệ quy đối tượng được tham chiếu. Vì vậy bảng không bao gồm bộ nhớ của chuỗi SKU, các giá trị số lượng, allocator/runtime, hay bộ nhớ phụ thuộc của đối tượng con. Kết quả có thể thay đổi theo phiên bản Python, kiến trúc và cách cấp phát.

## 6. Đánh đổi bộ nhớ và tốc độ

Trong lần đo hiệu năng thực tế, 100.000 lần gọi `add_item` với 20.000 SKU lặp lại tạo đúng 20.000 khóa, và SKU `HS000007` có số lượng 5. Thời gian đo là **0,244821 giây**, nhỏ hơn yêu cầu 2 giây trên môi trường này. Với lượng thao tác lớn và yêu cầu gộp trùng, chi phí bộ nhớ cao hơn list là hợp lý để tránh tìm kiếm tuyến tính mỗi lần thêm; ở quy mô nhỏ, khác biệt tốc độ có thể ít quan trọng hơn.

## 7. Kiểm thử

`python kiem_tra.py` đạt **5/5 mục**: phân tích/thêm/giới hạn/thứ tự; xóa và dán nguyên tử; đo bộ nhớ; 100.000 lần thêm; và kịch bản CLI có dữ liệu sai. Trên PowerShell dùng code page không hỗ trợ đủ dấu tiếng Việt, chạy với `$env:PYTHONIOENCODING = 'utf-8'` để hiển thị kết quả test; kiểm thử CLI bên trong cũng đặt UTF-8 cho tiến trình con.
