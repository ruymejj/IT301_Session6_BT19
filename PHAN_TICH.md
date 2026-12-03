# Phân tích và thiết kế: bãi đỗ xe điện

Quy ước: `lot` là list R hàng, mỗi hàng là list C ô; ô chứa mã xe (`str`) hoặc `None` (trống). Vị trí là bộ `(hàng, cột)` đếm từ 0; số ô trên vạch sơn đếm từ 1.

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `make_lot` | `rows: int`, `cols: int` (số nguyên dương) | `list[list[None]]` R × C, mỗi hàng là một list riêng. VD `make_lot(3, 2)` → `[[None, None], [None, None], [None, None]]` | Bẫy 1: ghi `lot[0][0] = "X"` thì `lot[1][0]`, `lot[2][0]` vẫn `None`. Bẫy 2: `(0, 3)`, `(2, -1)`, `(2.0, 3)`, `("2", 3)` (và cả `True`) → `ValueError("Kích thước bãi không hợp lệ")` |
| `find` | `lot: list[list]`, `code: str` | `(hàng, cột)` của xe. VD bãi 2 × 3 đã đỗ XE01..XE04: `find(lot, "XE04")` → `(1, 0)` | Không có xe (hoặc xe vừa rời bãi) → `None` |
| `park` | `lot: list[list]`, `code: str` | `(hàng, cột)` của ô trống đầu tiên theo thứ tự hàng 0 trái → phải, rồi hàng 1… VD 4 xe đầu vào bãi 2 × 3 → `(0,0) (0,1) (0,2) (1,0)` | Bẫy 3: xe đã có → `None`; bãi đầy → `None`; cả hai trường hợp bãi không đổi. Bẫy 4: XE02 rời `(0, 1)` thì `park(lot, "XE05")` → `(0, 1)`, không phải `(1, 1)` |
| `leave` | `lot: list[list]`, `code: str` | `True`, ô của xe trở về `None` | Xe không có trong bãi (`"XE09"`) → `False`, bãi không đổi |
| `slot_number` | `lot: list[list]`, `row: int`, `col: int` | `int` ≥ 1. VD bãi 3 × 4: `(0, 0)` → 1, `(1, 0)` → 5, `(2, 3)` → 12 | Bẫy 5: ô ngoài bãi như `(3, 0)`, `(0, 4)`, `(-1, 0)` → `IndexError("Ô ngoài bãi")` (chỉ số âm cũng bị chặn, không để Python hiểu là “đếm từ cuối”) |
| `occupancy` | `lot: list[list]` | `list[int]`, phần tử thứ i là số xe ở hàng i. VD sau kịch bản: `[3, 1]` | Bãi trống → `[0, 0, …]`; bãi đầy → `[C, C, …]` |

## 2. Sơ đồ tham chiếu; kiểm chứng bằng is

**Cách sai: `[[None] * 3] * 2`.** `[None] * 3` tạo đúng **một** list hàng; `* 2` chỉ chép **tham chiếu** tới list đó hai lần.

```
lot ──► [ • , • ]                 (list ngoài)
          │   │
          └─┬─┘
            ▼
          [ None, None, None ]    (MỘT list hàng duy nhất)
```

Ghi `lot[0][0] = "X"` là sửa chính list hàng đó, nên nhìn qua `lot[1]` cũng thấy `"X"` → bản đồ hiện xe ở cùng cột của mọi hàng.

**Cách dùng trong `make_lot`: `[[None] * cols for _ in range(rows)]`.** Biểu thức `[None] * cols` được tính lại ở mỗi vòng lặp, nên mỗi hàng là một list mới.

```
lot ──► [ • , • ]
          │   │
          │   └──► [ None, None, None ]   (hàng 1, list riêng)
          └──────► [ None, None, None ]   (hàng 0, list riêng)
```

(Các ô `None` đều trỏ tới cùng một đối tượng `None`, nhưng không sao vì ta không sửa `None` mà gán ô sang đối tượng khác.)

Kiểm chứng (Python 3.14.5):

```python
>>> a = [[None] * 3] * 2
>>> a[0] is a[1]
True
>>> a[0][0] = "X"; a
[['X', None, None], ['X', None, None]]
>>> b = [[None] * 3 for _ in range(2)]
>>> b[0] is b[1]
False
>>> b[0][0] = "X"; b
[['X', None, None], [None, None, None]]
```

Test `test_moi_hang_mot_list_rieng` kiểm tra đúng điều này.

## 3. Công thức số ô và công thức ngược

Mỗi hàng có C ô; trước hàng `r` có `r` hàng đầy, tức `r · C` ô. Trong hàng `r`, ô ở cột `c` là ô thứ `c + 1`. Vậy:

- **Xuôi:** `số_ô = r · C + c + 1`
- **Ngược** (với `k = số_ô − 1`, đếm từ 0): `r = k // C`, `c = k % C` — trong Python: `r, c = divmod(số_ô - 1, C)`

Đây chính là cách tính địa chỉ ô ở Lesson 01 (địa chỉ = gốc + (r · C + c) · kích_thước_ô), chỉ khác là ta cộng 1 vì vạch sơn đếm từ 1.

Kiểm tra với bãi 3 × 4 (C = 4):

| (r, c) | Xuôi r·4 + c + 1 | Ngược divmod(số − 1, 4) |
|---|---|---|
| (0, 0) | 0 + 0 + 1 = **1** | divmod(0, 4) = (0, 0) ✓ |
| (0, 3) | 0 + 3 + 1 = **4** | divmod(3, 4) = (0, 3) ✓ |
| (1, 0) | 4 + 0 + 1 = **5** | divmod(4, 4) = (1, 0) ✓ |
| (2, 3) | 8 + 3 + 1 = **12** | divmod(11, 4) = (2, 3) ✓ |
| (3, 0) | ngoài bãi vì r = 3 ≥ R = 3 → `IndexError` | số 13 → divmod(12, 4) = (3, 0), cũng ngoài bãi |

## 4. Số ô phải xét trong park; duyệt một lần

Nếu làm hai việc riêng:

- **Kiểm tra xe trùng** (`find`): trường hợp xấu nhất xe *không* có trong bãi (đây lại là trường hợp thường gặp — xe mới vào) → phải xét đủ **R · C** ô mới dám kết luận.
- **Tìm ô trống đầu tiên:** xấu nhất là bãi đầy hoặc ô trống duy nhất nằm ở cuối → xét **R · C** ô.

Cộng lại: **2 · R · C** ô.

**Duyệt một lần** (cách `park` đang làm): đi qua từng ô theo đúng thứ tự hàng → cột, tại mỗi ô:

1. Nếu ô trống và chưa ghi nhớ ô trống nào → nhớ `(r, c)` (đây là ô trống *đầu tiên* vì ta đi đúng thứ tự đỗ).
2. Nếu ô chứa đúng `code` → trả `None` ngay (xe trùng), chưa ghi gì vào bãi.

Hết vòng lặp mà không thấy xe trùng: nếu có ô đã nhớ thì đỗ vào đó, không thì bãi đầy → `None`. Xấu nhất vẫn xét **R · C** ô (không thể ít hơn, vì muốn biết xe chưa có thì phải nhìn hết bãi), nhưng chỉ một lượt thay vì hai. Big-O không đổi (O(R·C)), hằng số giảm một nửa.

Không thể dừng sớm ngay khi gặp ô trống đầu tiên, vì xe trùng có thể nằm ở phía sau ô đó (ví dụ Bẫy 4: ô `(0, 1)` trống nhưng XE05 có thể đang ở `(1, 2)`).

## 5. Độ phức tạp

R = số hàng, C = số cột.

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `make_lot` | O(R · C) — tạo R · C ô | O(R · C) (chính là bãi trả về) |
| `find` | O(R · C) xấu nhất (xe không có / ở ô cuối); O(1) tốt nhất | O(1) |
| `park` | O(R · C) — một lượt duyệt | O(1) |
| `leave` | O(R · C) — do gọi `find`; gán `None` là O(1) | O(1) |
| `slot_number` | O(1) — chỉ so sánh và một phép nhân, cộng | O(1) |
| `occupancy` | O(R · C) — đếm từng hàng | O(R) cho list kết quả |

**Bộ nhớ của bãi:** O(R · C). Cụ thể trong CPython 64-bit: list ngoài giữ R con trỏ, mỗi list hàng có header (~56 byte) + C con trỏ 8 byte → khoảng `56 + 8R + R·(56 + 8C)` byte (chưa tính chính các chuỗi mã xe).

`occupancy` đếm theo từng hàng (`sum(... for cell in row ...)`), không gộp cả bãi thành một list mới rồi `count`, nên không tốn thêm O(R · C) bộ nhớ tạm.

*Ghi chú:* `find`, `park`, `leave` là O(R · C) vì tìm theo **giá trị**. Nếu trạm lớn, có thể thêm một `dict` mã xe → `(r, c)` để `find`/`leave`/kiểm tra trùng còn O(1) trung bình; đề bài giữ nguyên chữ ký hàm chỉ nhận `lot`, nên bài này không làm.

## Nghiên cứu mở rộng

**Hai cách lưu bảng hai chiều trong Python.**

- **List lồng nhau** `lot[r][c]`: list ngoài chứa R con trỏ, mỗi con trỏ trỏ tới một list hàng riêng. Mỗi list hàng là một đối tượng Python đầy đủ (có header riêng) và có thể nằm ở bất kỳ đâu trong bộ nhớ. Đọc một ô cần hai lần tra chỉ số: lấy hàng, rồi lấy ô.
- **List phẳng** `flat[r * C + c]`: một list duy nhất R · C phần tử, các hàng nối đuôi nhau (hàng 0 rồi hàng 1…). Đây là cách “row-major” mà mảng hai chiều trong C/NumPy được xếp liên tiếp trong bộ nhớ, và chỉ số `r * C + c` chính là công thức số ô ở mục 3 (bỏ +1). Đọc một ô chỉ cần một lần tra chỉ số, nhưng phải tính `r * C + c` trước.

Lưu ý: list Python dù phẳng vẫn chỉ chứa **con trỏ** liên tiếp nhau, còn các đối tượng (chuỗi mã xe) thì nằm rải rác — khác mảng C/NumPy chứa thẳng giá trị.

Kết quả chạy `python3 nghien_cuu.py` (bãi 200 × 50 = 10 000 ô, đọc ô (123, 37) 1 000 000 lần, lấy min của 5 lần đo bằng `timeit.repeat`):

| Cách lưu | Bộ nhớ (byte) | 1 triệu lần đọc (giây) |
|---|---|---|
| Lồng nhau `lot[r][c]` | 92 856 | 0,0091 |
| Phẳng `flat[r * cols + c]` | 80 056 | 0,0156 |
| Phẳng `flat[i]` (chỉ số đã tính sẵn) | 80 056 | 0,0075 |

Phiên bản Python và máy đo: Python 3.14.5, macOS (Darwin 25.6.0), Apple M4 (arm64). Thời gian dao động nhẹ giữa các lần chạy; thứ tự nhanh/chậm thì ổn định.

**Giải thích bộ nhớ.** `sys.getsizeof` của list = header 56 byte + 8 byte mỗi con trỏ.

- Phẳng: 56 + 10 000 · 8 = **80 056** byte.
- Lồng nhau: list ngoài 56 + 200 · 8 = 1 656; mỗi hàng 56 + 50 · 8 = 456, nhân 200 = 91 200; tổng **92 856** byte.
- Chênh 12 800 byte (~16 %) = 200 header của list hàng (200 · 56) + 200 con trỏ của list ngoài (200 · 8). Hàng càng ngắn (C nhỏ) thì phần header chiếm tỉ lệ càng lớn.

**Giải thích thời gian.** Trái với dự đoán “phẳng nhanh hơn vì một lần tra”, `flat[r * cols + c]` lại **chậm hơn** lồng nhau. Lý do: trong CPython, mỗi phép `*` và `+` trên `int` là một lệnh bytecode riêng, phải kiểm tra kiểu và tạo kết quả `int`; hai phép số học này tốn hơn một lần tra chỉ số list (vốn đã được tối ưu rất mạnh). Khi chỉ số đã tính sẵn (`flat[i]`) thì phẳng nhanh nhất vì chỉ còn một lần tra. Ở cả ba cách, một lần đọc chỉ mất cỡ 10 nano-giây — quá nhỏ so với thời gian quét mã xe, gọi mạng, v.v. của ứng dụng thật.

**Lựa chọn cho trạm sạc: list lồng nhau.** Vì:

1. **Khớp với nghiệp vụ và đề bài:** bản đồ hiện theo hàng, `occupancy` đếm theo hàng, kịch bản chạy thử in bãi dạng `[[...], [...]]`. Với list lồng nhau, “hàng i” là `lot[i]` có sẵn; với list phẳng phải cắt lát `flat[i*C:(i+1)*C]` (tạo list mới).
2. **Đọc ô nhanh hơn** khi chỉ số là `(hàng, cột)` (đúng như ứng dụng dùng), theo kết quả đo ở trên.
3. **Bộ nhớ thêm không đáng kể:** 12,8 KB cho 10 000 ô; một bãi xe máy thực tế chỉ vài trăm ô.
4. Chỉ cần nhớ **tạo đúng cách** (`for _ in range(rows)`) để tránh bẫy dùng chung hàng — đã kiểm chứng ở mục 2.

List phẳng sẽ đáng cân nhắc khi bảng rất lớn và dày (hàng triệu ô) hoặc cần đưa sang thư viện số như NumPy/`array`, nơi dữ liệu được lưu liền nhau thật sự và các phép toán chạy trên cả khối.

Nguồn đã đọc:

1. Python FAQ — *How do I create a multidimensional list?* https://docs.python.org/3/faq/programming.html#how-do-i-create-a-multidimensional-list (giải thích vì sao `[[None] * w] * h` dùng chung hàng và cách tạo đúng bằng list comprehension).
2. Python docs — *Common Sequence Operations*, ghi chú về `s * n` chép tham chiếu: https://docs.python.org/3/library/stdtypes.html#common-sequence-operations
3. Python docs — `sys.getsizeof`: https://docs.python.org/3/library/sys.html#sys.getsizeof (chỉ tính bản thân đối tượng, không tính đối tượng nó trỏ tới — vì vậy phải cộng thêm các list hàng).
4. Python docs — `timeit`: https://docs.python.org/3/library/timeit.html (nên lấy `min` của nhiều lần lặp thay vì trung bình).
5. Wikipedia — *Row- and column-major order*: https://en.wikipedia.org/wiki/Row-_and_column-major_order (công thức chỉ số `r * C + c` cho mảng lưu liền nhau theo hàng).
6. Có hỏi trợ lý AI (Claude) để kiểm tra lại cách giải thích kết quả đo thời gian; các số liệu trên là do tự chạy `nghien_cuu.py` trên máy và phần giải thích được viết lại theo cách hiểu của mình.
