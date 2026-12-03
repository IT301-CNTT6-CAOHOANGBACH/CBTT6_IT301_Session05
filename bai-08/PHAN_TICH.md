# Phân tích và thiết kế: GrabFood Combo Advisor CLI

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp biên / dữ liệu sai |
|---|---|---|---|
| 1. Xem thực đơn | Không có; dùng thực đơn mẫu 7 món. | In từng dòng theo dạng `mã | tên | giá`, giá có dấu chấm phân cách hàng nghìn và hậu tố `đ`. | Không yêu cầu dữ liệu nhập. |
| 2. Gợi ý combo | Ngân sách là chuỗi nhập từ bàn phím, phải là số nguyên từ 10.000 đến 2.000.000. | In combo có tổng lớn nhất không quá ngân sách; bằng tổng thì ít món hơn, rồi so thứ tự món trong thực đơn. Ví dụ: `Combo 100.000đ (3 món): Cơm tấm sườn, Chả trứng thêm, Sườn thêm`. | `best_combo` trả `[]` nếu món rẻ nhất quá ngân sách; CLI in `Không có món nào vừa ngân sách.`. Ngân sách sai in `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000`. |
| 3. Đếm combo | Chọn giải pháp `1` hoặc `2`, sau đó nhập ngân sách như chức năng 2. | In `Có <số lượng> combo trong <ngân sách>.`; combo rỗng không được tính. | Hàm đếm trả 0 nếu không có tập món không rỗng nào vừa ngân sách; ví dụ 5.000đ có đúng 1 combo (Trà đá). CLI báo lỗi ngân sách theo thông báo ở chức năng 2. Lựa chọn giải pháp sai in `Lựa chọn không hợp lệ.`. |
| 4. Đo hai giải pháp | Không có; dùng giá giả lập cho 16, 18, 20 món và ngân sách 150.000đ. | In tiêu đề và thời gian mỗi giải pháp theo mili giây. | Không phụ thuộc thực đơn mẫu hay dữ liệu bàn phím. |
| 5. Thoát | Chọn `5`. | In `Chúc ngon miệng!` rồi kết thúc. | Lựa chọn menu chính sai in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; nhập hết dữ liệu đầu vào cũng kết thúc gọn. |

Hai hàm đếm chỉ nhận list giá và ngân sách, `best_combo` chỉ nhận menu và ngân sách; các hàm nghiệp vụ không đọc/ghi terminal. Các hàm không sửa list đầu vào. CLI chịu trách nhiệm đọc, xác thực dữ liệu và trình bày kết quả.

## 2. Luồng chương trình

1. Tạo bản sao thực đơn mẫu, in menu chính.
2. Đọc lựa chọn:
   - `1`: in thực đơn.
   - `2`: đọc, xác thực ngân sách; gọi `best_combo`; in combo hoặc thông báo không có món phù hợp.
   - `3`: đọc giải pháp `1`/`2`, sau đó ngân sách; gọi hàm đếm tương ứng và in số combo.
   - `4`: gọi `benchmark((16, 18, 20))`, in các hàng kết quả.
   - `5`: in lời chào và thoát.
3. Nếu lựa chọn menu chính không phải số 1–5, báo lỗi và quay lại menu. Ngân sách không phải số nguyên hoặc ngoài khoảng cho phép được báo lỗi, sau đó vẫn quay lại menu.

## 3. Hai giải pháp đếm combo

### Giải pháp 1 — duyệt mọi tập món

Tại mỗi món, đệ quy thành hai nhánh: lấy món hoặc bỏ món. Khi đến cuối danh sách, tăng kết quả nếu tổng dương và không vượt ngân sách. Với `n` món, giải pháp xét đủ `2^n` tập con (trong đó có tập rỗng), tức `2^n - 1` combo không rỗng; cây nhị phân có `2^(n+1) - 1` lần gọi. Thời gian `O(2^n)`, ngăn xếp đệ quy `O(n)`.

Cây gọi với 3 món (`L` = lấy, `B` = bỏ):

```text
                         (món 1)
                    L /           \ B
                  (món 2)         (món 2)
                L /    \ B       L /    \ B
             (món 3) (món 3)  (món 3) (món 3)
              / \     / \      / \     / \
             L   B   L   B    L   B   L   B
```

Tám lá lần lượt tương ứng với mọi lựa chọn lấy/bỏ của ba món. Chỉ đếm lá có tổng trong ngân sách và khác 0, nên tập rỗng không được tính.

### Giải pháp 2 — đệ quy xây dựng combo hợp lệ

Sắp xếp một **bản sao** của list giá tăng dần. Từ vị trí `start`, lần lượt chọn từng món có thể thêm mà tổng mới không vượt ngân sách; sau khi chọn, đệ quy chỉ xét các vị trí phía sau. Mỗi combo được tạo đúng một lần nhờ thứ tự chỉ số tăng dần.

```text
đếm(start, tổng):
    kết quả = 0
    với i từ start đến cuối:
        nếu tổng + giá[i] > ngân sách:
            dừng vòng lặp
        kết quả += 1                 # combo hiện tại
        kết quả += đếm(i + 1, tổng + giá[i])
    trả kết quả
```

Giải pháp bỏ qua nhánh chọn món `i` cùng mọi món phía sau trong vòng lặp khi tổng đã vượt ngân sách. Điều này đúng vì giá đã sắp tăng: món phía sau có giá không nhỏ hơn món `i`, nên thay bằng món phía sau cũng không thể làm tổng giảm xuống dưới ngân sách. Việc bỏ qua chỉ áp dụng khi giả định giá món không âm, đúng với dữ liệu giá thực đơn. Nhánh bỏ món không bị mất: các combo không chứa `i` được tạo bởi các lần lặp tiếp theo hoặc bởi lần gọi bắt đầu sau chỉ số đã chọn.

Thời gian phụ thuộc số tiền tố combo còn khả thi; trường hợp xấu nhất vẫn có thể là `O(2^n)`. Ngăn xếp đệ quy tối đa `O(n)`. Khi ngân sách nhỏ so với giá trị các món, số nhánh hợp lệ nhỏ hơn rất nhiều so với mọi tập con. Việc sắp xếp chỉ tác động lên bản sao, không thay đổi list giá của bên gọi.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | Xét toàn bộ `2^n` tập con dù tổng đã vượt ngân sách. | Bỏ qua sớm nhánh không thể hợp lệ; nhanh rõ rệt khi ngân sách nhỏ. |
| Bộ nhớ phụ | `O(n)` cho ngăn xếp đệ quy. | `O(n)` cho bản sao đã sắp xếp và ngăn xếp. |
| Độ sâu đệ quy | `n`. | Tối đa `n`. |
| Độ dễ đọc | Rất trực tiếp: lấy hoặc bỏ từng món. | Cần hiểu tổ hợp theo thứ tự tăng và điều kiện dừng vòng lặp. |
| Phù hợp thực đơn 40 món | Không phù hợp do tăng theo hàm mũ trên mọi tập con. | Phù hợp với ngân sách nhỏ; yêu cầu 40 món, 200.000đ chạy dưới 1 giây. |

### Số đo chức năng 4

Máy đo: Windows, Python 3.12.3, Intel Core i5-1135G7 @ 2.40GHz. Bảng dưới là trung vị của 5 lần chạy độc lập; mỗi lần đo một lượt gọi, ngân sách 150.000đ.

| Số món | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 16 | 24.48 | 0.08 |
| 18 | 92.44 | 0.10 |
| 20 | 382.76 | 0.14 |

### Lựa chọn

Chọn giải pháp 2 để phục vụ đếm combo trong CLI vì hai cách cho cùng kết quả nhưng giải pháp 2 tận dụng ngân sách để cắt nhánh, đáp ứng yêu cầu thực đơn 40 món. Giải pháp 1 vẫn được giữ lại làm cách đối chiếu đơn giản và để đo mức tăng chi phí khi duyệt toàn bộ tập con.
