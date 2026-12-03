# Phân tích và thiết kế: tách chuỗi tìm kiếm Điện Máy Xanh

## 1. Input / Output và luồng chương trình

| Chức năng | Input | Output khi thành công | Trường hợp lỗi / bẫy |
|---|---|---|---|
| 1. Tách chuỗi | Chuỗi tìm kiếm; bỏ khoảng trắng và chuyển chữ thường bằng `normalize`. | Có cách tách: `Có <k> cách tách. Gợi ý: <các từ>`; gợi ý có ít từ nhất, hòa thì chọn list từ nhỏ nhất theo thứ tự từ điển. | Không tách được: `Không tách được: có đoạn chưa có trong từ điển.`; chuỗi rỗng hoặc ngoài a-z: `Lỗi: Chuỗi chỉ được gồm chữ cái a-z không dấu`. Bẫy 1 so kết quả đếm với bản cũ; bẫy 2 có số cách 0 và gợi ý `None`; bẫy 3 chuỗi 300 ký tự; bẫy 4 kiểm tra thứ tự từ điển khi hòa. |
| 2. Thêm từ khóa | Từ khóa mới; bỏ khoảng trắng, chuyển chữ thường. | Thêm vào cuối từ điển: `Đã thêm <từ>. Từ điển có <số lượng> từ.` | Sai độ dài hoặc có ký tự ngoài a-z: `Lỗi: Từ khóa phải gồm 2 đến 20 chữ cái a-z`; trùng: `Lỗi: Từ khóa <từ> đã có`. Từ điển không đổi nếu bị lỗi. |
| 3. Xem từ điển | Không có. | In toàn bộ từ khóa, sắp xếp theo chữ cái và phân cách bằng `, `. | Không làm thay đổi thứ tự lưu trong từ điển. |
| 4. Đo | Không có; dùng k = 6, 8, 10. | In thời gian ms của `count_slow` và `count_fast` cho `sacduphong` lặp k lần. | Đây là số đo theo máy/Python và có thể dao động; chạy bản cũ ở k lớn có thể chậm do số cách tăng theo hàm mũ. |
| 5. Thoát | Lựa chọn `5`. | `Đã lưu từ điển. Tạm biệt!` | Lựa chọn không phải số 1–5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; menu tiếp tục chạy. |

Luồng menu:

1. Tạo từ điển mẫu, in menu và đọc lựa chọn.
2. Với lựa chọn 1, chuẩn hóa chuỗi, tính số cách bằng `count_fast`, tìm gợi ý bằng `best_split`, rồi in kết quả. Dữ liệu sai được báo lỗi và quay lại menu.
3. Với lựa chọn 2, kiểm tra và thêm từ khóa; lỗi không làm dừng chương trình.
4. Với lựa chọn 3, in bản sắp xếp của từ điển; lựa chọn 4, chạy benchmark và in bảng; lựa chọn 5, in lời chào và kết thúc.

## 2. Phân tích `count_slow`

Với từ điển mẫu, cây lời gọi cho `count_slow("sacduphong", ...)` là:

```text
count("sacduphong")
├── "sac" → count("duphong")
│   ├── "du" → count("phong")
│   │   └── "phong" → count("")
│   └── "duphong" → count("")
└── "sacduphong" → count("")
```

Có 6 lời gọi (tính cả lời gọi với chuỗi rỗng) và 3 cách tách. Với `k` lần lặp `sacduphong`, mỗi cụm có ba cách tách độc lập: `sacduphong`, `sac + duphong`, hoặc `sac + du + phong`, vậy có `3^k` lá/cách tách. Với đúng các tiền tố trong từ điển mẫu, tổng số lời gọi là `T(k) = 3T(k-1) + 3`, `T(0) = 1`, tức `(5 * 3^k - 3) / 2`; do đó thời gian là `Θ(3^k)`. Ví dụ các suffix `sacduphong` lặp r lần được gọi lại sau mỗi cách tách các cụm đứng trước nó. Những suffix lặp này là công việc dư thừa mà bản đệ quy tính lại.

## 3. Thiết kế, độ phức tạp và số đo

### `count_fast`

- Dùng quy hoạch động từ cuối chuỗi về đầu. `ways[n] = 1`; tại vị trí `i`, cộng `ways[i + len(word)]` cho mỗi từ khóa khớp ở `i`.
- Mỗi vị trí `i` được xử lý đúng một lần; mỗi từ khóa được thử tối đa một lần tại vị trí đó. Không đệ quy và không sửa từ điển.
- Với n ký tự, m từ khóa và độ dài từ khóa tối đa L, thời gian là `O(n*m*L)` do so tiền tố, bộ nhớ phụ `O(n)`. Nếu L được giới hạn nhỏ/cố định, thường ghi gọn `O(n*m)`.
- Số cách có thể rất lớn (`3^30` ở bẫy 3), nhưng số ô DP chỉ là n+1; Python giữ số nguyên lớn mà không liệt kê từng cách.

### `best_split`

- Quy hoạch động từ cuối chuỗi về đầu, lưu số từ tối thiểu tại mỗi vị trí, từ được chọn tiếp theo và vị trí kế tiếp.
- Tại cùng một vị trí, nếu số từ bằng nhau, chỉ cần so từ đầu tiên: nếu từ đầu giống nhau thì chúng kết thúc ở cùng vị trí và phần suffix tối ưu cũng giống nhau. Như vậy áp dụng được phép so list từ điển mà không cần tạo lại toàn bộ list ứng viên.
- Mỗi vị trí thử tối đa m từ khóa; độ phức tạp thời gian `O(n*m*L)`, bộ nhớ phụ `O(n)`. Kết quả được dựng lại một lần từ các từ đã chọn.
- Không có đường đi tới cuối chuỗi thì trả `None`. Với `abab`, các ứng viên cùng hai từ được so theo list và chọn `["a", "bab"]`.

### Benchmark trên máy thực hiện

Đo bằng `benchmark((6, 8, 10))`, lấy trung vị của 5 lần chạy độc lập (mỗi lượt đo một lần gọi); Python 3.12 trên máy Windows hiện tại. Thời gian ms, số liệu có thể dao động giữa các lần chạy:

| Số lần lặp | Bản cũ (ms) | Bản mới (ms) |
|---:|---:|---:|
| 6 | 2.604 | 0.224 |
| 8 | 29.763 | 0.193 |
| 10 | 274.811 | 0.214 |

## Nghiên cứu mở rộng: `functools.lru_cache`

- `@lru_cache` ghi nhớ kết quả theo bộ đối số của lần gọi. `cache_info()` trả `CacheInfo(hits, misses, maxsize, currsize)`: `hits` là lần tìm thấy kết quả cũ, `misses` là lần phải tính mới, `currsize` là số mục đang lưu.
- `maxsize` là số kết quả tối đa giữ trong cache. `None` không giới hạn số mục; một số nguyên dương giới hạn mục và loại bỏ mục cũ khi đầy. Giới hạn này tính theo số mục, không phải số byte.
- Đối số phải hashable vì cache dùng chúng làm khóa trong bảng băm. `list` có thể thay đổi nên không hashable; đưa list vào hàm được bọc bởi `lru_cache` gây `TypeError: unhashable type: 'list'`. Chuyển danh sách từ khóa thành `tuple` giúp bộ đối số hashable.
- Cache giữ tham chiếu tới khóa và kết quả đến khi mục bị loại hoặc cache được xóa; do đó cache không giới hạn có thể giữ nhiều bộ nhớ. Dùng giới hạn phù hợp, hoặc gọi `cache_clear()` nếu cần giải phóng các mục đã lưu.
- Chạy `python nghien_cuu.py` minh họa lỗi list, cách sửa bằng tuple, `cache_info()` và thời gian hai giới hạn cache. Một lần chạy ghi nhận:

```text
Lỗi khi truyền list: unhashable type: 'list'
Số cách tách: 59049
cache_info(): CacheInfo(hits=20, misses=31, maxsize=None, currsize=31)
maxsize=None: 0.240 ms
maxsize=2: 0.151 ms
```

Hai thời gian cuối là một lần đo ngắn trên đầu vào nhỏ, nên chênh lệch không có ý nghĩa khái quát; cache bị giới hạn có thể phải tính lại mục đã bị loại, còn `maxsize=None` tiêu tốn bộ nhớ tăng theo số mục được lưu.

Nghiên cứu có dùng AI để giải thích và hệ thống hóa; các mô tả API được đối chiếu với tài liệu chính thức:

1. Python Standard Library, [`functools.lru_cache`](https://docs.python.org/3/library/functools.html#functools.lru_cache).
2. Python Glossary, [hashable](https://docs.python.org/3/glossary.html#term-hashable).
