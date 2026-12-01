# PHÂN TÍCH VÀ THIẾT KẾ — FAHASA STOCK CLI

## 1. Mô hình dữ liệu và kiến trúc

- **Cấu trúc kho sách:** Một danh sách `books` gồm `n` phần tử. Mỗi phần tử là một list con có thứ tự cố định 4 trường:
  ```text
  [mã sách (str), tên sách (str), số cuốn tồn (int), giá bán đồng (int)]
  ```
- **Tách lớp kiến trúc:**
  - `kho_sach.py`: Chứa dữ liệu mẫu (`SAMPLE_BOOKS`), các hàm tiện ích (`make_books`, `format_vnd`, `format_book_line`, `normalize_code`, `parse_positive_int`) và toàn bộ hàm nghiệp vụ (`find_book_index`, `find_book`, `get_inventory_summary`, `restock_book`, `add_book`, `sell_book`, `top_stock_books`). Các hàm nghiệp vụ **không gọi `input()` hay `print()`**, mà ném `ValueError` với thông báo lỗi chuẩn khi dữ liệu vi phạm ràng buộc.
  - `main.py`: Chứa vòng lặp menu CLI, đọc dữ liệu từ bàn phím, gọi các hàm nghiệp vụ trong `kho_sach.py`, bắt lỗi `ValueError` và hiển thị thông báo cho người dùng.

---

## 2. Phân tích Input / Output và xử lý bẫy dữ liệu theo từng chức năng

### Chức năng 1 — Xem kho sách
- **Input:** Danh sách `books` hiện tại.
- **Output (trường hợp thường):**
  - Mỗi đầu sách in một dòng có số thứ tự bắt đầu từ 1 theo định dạng:
    `<stt>. <mã sách> | <tên sách> | tồn <số cuốn> | <giá bán định dạng VND>`
  - Dòng tổng kết:
    `Tổng: <a> đầu sách, <b> cuốn, trị giá <c>`
    trong đó `a = len(books)`, `b = sum(tồn)`, `c = sum(tồn * giá bán)`.
- **Trường hợp biên (kho rỗng):**
  - In `Kho sách hiện đang trống.` và `Tổng: 0 đầu sách, 0 cuốn, trị giá 0đ`.

### Chức năng 2 — Nhập sách
- **Input:**
  - Mã sách (`code`, chuẩn hóa bằng `strip().upper()`, không phân biệt chữ hoa/thường).
  - Nếu mã đã có trong kho: nhập `Số lượng nhập thêm`.
  - Nếu mã mới: nhập `Tên sách`, `Giá bán (đồng)`, `Số lượng nhập`.
- **Output (trường hợp thường):**
  - **Mã đã có (cộng dồn):**
    - In `Mã đã có: <tên sách> (tồn <số tồn cũ>).`
    - Cộng dồn `tồn += số lượng nhập thêm` và in `Đã cộng thêm sách. Tồn mới: <tồn mới>.`
  - **Mã mới (thêm cuối kho):**
    - Thêm `[MÃ, tên, số lượng, giá bán]` vào cuối `books` và in `Đã thêm sách mới <MÃ>. Kho có <n> đầu sách.`
- **Các bẫy dữ liệu (kho giữ nguyên không thay đổi):**
  - **Bẫy 3 — Mã sách trống** (rỗng hoặc toàn khoảng trắng): In `Lỗi: Mã sách không được để trống`.
  - **Bẫy 3 — Tên sách trống** (khi thêm mã mới): In `Lỗi: Tên sách không được để trống`.
  - **Bẫy 3 — Gọi `add_book` với mã đã tồn tại:** Ném `ValueError("Mã sách <MÃ> đã tồn tại trong kho")`.
  - **Bẫy 1 — Giá bán sai** (`0`, `-2`, `2.5`, `abc`, bỏ trống): In `Lỗi: Giá bán phải là số nguyên dương`.
  - **Bẫy 1 — Số lượng sai** (`0`, `-2`, `2.5`, `abc`, bỏ trống): In `Lỗi: Số lượng phải là số nguyên dương`.

### Chức năng 3 — Bán sách
- **Input:** `Mã sách` (không phân biệt hoa/thường) và `Số lượng bán`.
- **Output (trường hợp thường):**
  - Trừ số tồn: `tồn -= số lượng bán`.
  - In `Đã bán <số lượng> cuốn <tên sách>. Còn lại: <số cuốn còn lại> cuốn.`
  - Nếu bán đúng bằng số tồn hiện tại: giao dịch hợp lệ, tồn mới bằng `0` cuốn.
- **Các bẫy dữ liệu (tồn kho giữ nguyên):**
  - **Mã sách trống:** In `Lỗi: Mã sách không được để trống`.
  - **Bẫy 2 — Mã không có trong kho:** In `Lỗi: Mã sách <MÃ> không có trong kho`.
  - **Bẫy 1 — Số lượng bán sai** (`0`, `-2`, `2.5`, `abc`, bỏ trống): In `Lỗi: Số lượng phải là số nguyên dương`.
  - **Bẫy 2 — Bán quá số tồn (`số lượng > tồn`):** In `Lỗi: Không đủ sách: còn <n> cuốn`.

### Chức năng 4 — Top 3 sách tồn nhiều nhất
- **Input:** Danh sách `books` hiện tại, tham số `top_k = 3`.
- **Output (trường hợp thường):**
  - In tiêu đề `Top 3 sách tồn nhiều nhất:` và tối đa 3 đầu sách có số cuốn tồn lớn nhất theo thứ tự giảm dần; nếu số tồn bằng nhau thì giữ nguyên thứ tự xuất hiện trong kho.
  - Danh sách `books` gốc **không bị thay đổi thứ tự**.
- **Trường hợp biên:**
  - Nếu kho có ít hơn 3 đầu sách (vd 1 hoặc 2): hiển thị tất cả đầu sách hiện có.
  - Nếu kho rỗng: in `Kho sách hiện đang trống.`

### Chức năng 5 — Thoát và xử lý menu (Bẫy 4)
- **Input:** Lựa chọn `choice` từ bàn phím.
- **Output:**
  - Chọn `5`: In `Đã đóng sổ kho. Hẹn gặp lại!` và kết thúc vòng lặp.
  - **Bẫy 4 — Chọn ngoài `1..5` (vd `0`, `6`, `abc`, bỏ trống):** In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hiển thị lại menu.

---

## 3. Luồng chương trình (Mã giả)

```text
KHỞI TẠO books <- make_books()

LẶP VÔ HẠN:
    IN menu chính (1..5)
    ĐỌC choice (bỏ khoảng trắng hai đầu)

    NẾU choice == "1":
        GỌI handle_view_inventory(books)
            Duyệt books in từng dòng kèm số thứ tự
            Gọi get_inventory_summary(books) -> (số_đầu_sách, tổng_cuốn, tổng_giá_trị)
            In dòng Tổng
    NGƯỢC LẠI NẾU choice == "2":
        GỌI handle_import_book(books)
            Đọc và chuẩn hóa mã sách; nếu rỗng -> in lỗi, quay lại menu
            Tìm mã trong books:
                Nếu đã có:
                    In tên và số tồn hiện tại
                    Đọc số lượng nhập thêm -> kiểm tra nguyên dương
                    Gọi restock_book(books, mã, số_lượng) -> in tồn mới
                Nếu chưa có:
                    Đọc tên sách -> kiểm tra không rỗng
                    Đọc giá bán -> kiểm tra nguyên dương
                    Đọc số lượng nhập -> kiểm tra nguyên dương
                    Gọi add_book(books, mã, tên, số_lượng, giá_bán) -> in kết quả
    NGƯỢC LẠI NẾU choice == "3":
        GỌI handle_sell_book(books)
            Đọc và chuẩn hóa mã sách; nếu rỗng -> in lỗi, quay lại menu
            Kiểm tra mã tồn tại; nếu không có -> in lỗi, quay lại menu
            Đọc số lượng bán -> kiểm tra nguyên dương
            Gọi sell_book(books, mã, số_lượng):
                Nếu vượt tồn -> bắt ValueError, in lỗi, giữ nguyên tồn
                Nếu hợp lệ -> in số cuốn đã bán và số cuốn còn lại
    NGƯỢC LẠI NẾU choice == "4":
        GỌI handle_top_stock(books)
            top_books <- top_stock_books(books, 3)
            In danh sách top_books (không thay đổi books)
    NGƯỢC LẠI NẾU choice == "5":
        IN "Đã đóng sổ kho. Hẹn gặp lại!"
        THOÁT VÒNG LẶP
    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 4. Phân tích chức năng Top 3: Vì sao không sắp xếp trực tiếp trên kho & Bộ nhớ phụ

### 4.1. Vì sao không được sắp xếp thẳng trên danh sách `books` (`books.sort(...)`)?
1. **Phá vỡ thứ tự nghiệp vụ của kho gốc:** Danh sách kho lưu các đầu sách theo thứ tự nhập danh mục (ví dụ `FB001` → `FB005`). Sắp xếp tại chỗ (`in-place`) sẽ xáo trộn thứ tự này, làm thay đổi kết quả của Chức năng 1 ("Xem kho sách") ngay sau khi nhân viên chỉ muốn xem báo cáo Top 3.
2. **Vi phạm yêu cầu không có tác dụng phụ (side effect) của thao tác đọc:** Xem Top 3 là thao tác truy vấn/báo cáo (read-only), tuyệt đối không được làm thay đổi trạng thái dữ liệu gốc.
3. **Ảnh hưởng đến quy tắc hòa (tie-breaking) về sau:** Đề yêu cầu khi hai sách có tồn bằng nhau thì giữ thứ tự ban đầu trong kho. Nếu kho bị xáo trộn từ lần xem trước, thứ tự tương đối gốc giữa các đầu sách sẽ không còn chính xác ở các lần đối chiếu sau.

### 4.2. Bộ nhớ phụ của cách cài đặt theo `n` (số đầu sách)
Trong `top_stock_books(books, top_k=3)`, chương trình dùng hàm dựng sẵn:
```python
sorted_books = sorted(books, key=lambda book: book[IDX_STOCK], reverse=True)
return [list(book) for book in sorted_books[:top_k]]
```
- **Tính ổn định (stability):** `sorted()` của Python sử dụng thuật toán **Timsort**, đảm bảo ổn định ngay cả khi `reverse=True`. Do đó các đầu sách có cùng số lượng tồn (ví dụ `FB002` và `FB004` đều tồn 25 cuốn) vẫn giữ nguyên thứ tự gốc (`FB002` đứng trước `FB004`).
- **Bộ nhớ phụ (Auxiliary Space Complexity): $O(n)$:**
  - `sorted()` tạo ra một danh sách mới chứa `n` tham chiếu tới các phần tử của `books` (tốn $\Theta(n)$).
  - Trong quá trình trộn (merge), Timsort dùng thêm bộ đệm tạm tối đa $\lceil n/2 \rceil$ phần tử ($O(n)$).
  - Bước tạo bản sao các list con `[list(book) for book in sorted_books[:3]]` chỉ sao chép tối đa $k = 3$ đầu sách nên tốn $O(1)$.
  - **Tổng bộ nhớ phụ là $O(n)$** theo số đầu sách `n`.

*(Ghi chú mở rộng: Nếu `n` rất lớn và chỉ cần cố định $k = 3$, có thể duyệt 1 vòng và duy trì danh sách tối đa 3 ứng viên lớn nhất với điều kiện so sánh chặt `>` để giữ ổn định khi hòa; khi đó thời gian giảm xuống $O(n)$ và bộ nhớ phụ giảm xuống $O(1)$.)*

---

## 5. Độ phức tạp thời gian (Big-O) của 4 chức năng theo `n`

Gọi `n` là số đầu sách hiện có trong kho (`n = len(books)`):

| Chức năng | Các thao tác chính | Độ phức tạp thời gian | Giải thích |
| :--- | :--- | :---: | :--- |
| **1. Xem kho sách** | Duyệt toàn bộ `books` để hiển thị và cộng dồn tổng cuốn, tổng trị giá (`get_inventory_summary`) | **$O(n)$** | Mỗi đầu sách được duyệt qua một số lần hằng số (2 lượt tuyến tính: in danh sách và tính tổng). |
| **2. Nhập sách** | Tìm kiếm tuyến tính mã sách (`find_book_index`), sau đó cộng dồn tại chỗ $O(1)$ hoặc `append` vào cuối list $O(1)$ khấu hao | **$O(n)$** | Trường hợp xấu nhất (mã nằm cuối kho hoặc là mã mới chưa tồn tại) phải so sánh với toàn bộ `n` đầu sách. |
| **3. Bán sách** | Tìm kiếm tuyến tính mã sách (`find_book`), kiểm tra tồn kho và trừ số cuốn tại chỗ $O(1)$ | **$O(n)$** | Thời gian phụ thuộc vào thao tác tìm kiếm tuyến tính mã sách trên danh sách `n` phần tử. |
| **4. Top 3 sách tồn nhiều nhất** | Gọi `sorted(books, key=..., reverse=True)` bằng Timsort và cắt 3 phần tử đầu (`[:3]`) | **$O(n \log n)$** | Sắp xếp danh sách `n` phần tử bằng Timsort tốn $O(n \log n)$ trong trường hợp trung bình và xấu nhất; cắt lấy 3 phần tử đầu tốn $O(1)$. |
