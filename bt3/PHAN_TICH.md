# PHÂN TÍCH VÀ THIẾT KẾ — VIETJET VJ123 CHECK-IN CLI

## 1. Cấu trúc dữ liệu và dữ liệu mẫu

- Mỗi hành khách là một `list` gồm 3 phần tử: `[mã_đặt_chỗ, họ_tên, hành_lý_kg]`.
  - `mã_đặt_chỗ` (`str`): gồm đúng 2 chữ cái ASCII (`A–Z`, không phân biệt hoa/thường khi nhập, lưu dạng in hoa) và 3 chữ số (`0–9`).
  - `họ_tên` (`str`): chuỗi không rỗng sau khi bỏ khoảng trắng đầu/cuối.
  - `hành_lý_kg` (`int`): số nguyên từ `0` đến `40`.
- Danh sách hành khách `passengers` là một `list` các hành khách, **luôn duy trì sắp xếp tăng dần theo `mã_đặt_chỗ`**.
- Hàm `make_passengers()` trả về bản sao độc lập của 6 hành khách mẫu:

| STT | Mã đặt chỗ | Họ tên | Hành lý (kg) |
| :-: | :-: | :--- | :-: |
| 1 | `AB123` | Nguyễn Minh An | 15 |
| 2 | `BK207` | Trần Thu Bình | 23 |
| 3 | `CK310` | Lê Hoàng Cường | 7 |
| 4 | `DN452` | Phạm Ngọc Dung | 20 |
| 5 | `HV518` | Hoàng Văn Hùng | 25 |
| 6 | `QT609` | Quách Thị Trang | 10 |

---

## 2. Input / Output của từng chức năng (trường hợp thường và các bẫy)

### Chức năng 1 — Xem danh sách hành khách

- **Input:**
  - Lựa chọn menu phụ: `1` (toàn bộ), `2` (k người đầu), hoặc `3` (k người cuối).
  - Nếu chọn `2` hoặc `3`: nhập số lượng `k`.
- **Output (trường hợp thường):**
  - Chọn `1`: in toàn bộ danh sách theo định dạng `<i>. <mã> | <họ tên> | <kg> kg`, kèm dòng cuối `Tổng: <n> hành khách`.
  - Chọn `2`: in `min(k, n)` hành khách đầu tiên (nếu `k > n` thì in tất cả).
  - Chọn `3`: in `min(k, n)` hành khách cuối cùng (nếu `k > n` thì in tất cả).
- **Xử lý bẫy (Bẫy 4):**
  - Menu phụ không thuộc `{1, 2, 3}` (ví dụ `0`, `4`, `abc`) → in `Lựa chọn không hợp lệ.` và quay lại menu chính.
  - `k` không phải số nguyên dương (`0`, `-3`, `2.5`, `abc`, rỗng) → in `Lỗi: Số hành khách phải là số nguyên dương` và quay lại menu chính.

### Chức năng 2 — Check-in hành khách

- **Input:** `mã đặt chỗ`, `họ tên`, `hành lý ký gửi (kg)`.
- **Output (trường hợp thường):**
  - Chuẩn hóa mã sang chữ in hoa, chèn hành khách vào đúng vị trí để danh sách giữ thứ tự tăng dần.
  - In: `Đã check-in <mã> ở vị trí <i>/<n>.` (với `i` tính từ 1, `n` là tổng số hành khách sau khi thêm).
- **Xử lý bẫy:**
  - **Bẫy 1 (Mã sai định dạng):** Ví dụ `A1234`, `AB12`, `12345`, `AB12C` → in `Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số`, danh sách giữ nguyên. (Nhập chữ thường hợp lệ như `ca100` → tự động chuyển thành `CA100` và chấp nhận).
  - **Bẫy 2 (Check-in sai):**
    - Mã đã check-in (ví dụ `DN452` hoặc `dn452`) → in `Lỗi: Mã đặt chỗ <mã> đã check-in`, danh sách giữ nguyên.
    - Họ tên trống hoặc chỉ gồm khoảng trắng → in `Lỗi: Họ tên không được để trống`, danh sách giữ nguyên.
    - Hành lý không phải số nguyên trong `[0, 40]` (ví dụ `-1`, `41`, `12.5`, `abc`, rỗng) → in `Lỗi: Hành lý phải là số nguyên từ 0 đến 40`, danh sách giữ nguyên.
  - **Bẫy 3 (Chèn ở hai đầu):**
    - Mã nhỏ hơn mọi mã hiện có (ví dụ `AA001`) → chèn vào vị trí `1/<n>`.
    - Mã lớn hơn mọi mã hiện có (ví dụ `ZZ999`) → chèn vào vị trí `<n>/<n>`.

### Chức năng 3 — Tra cứu mã đặt chỗ

- **Input:**
  - Lựa chọn menu phụ: `1` (Tìm tuần tự) hoặc `2` (Tìm có dừng sớm).
  - `mã đặt chỗ` cần tra cứu.
- **Output (trường hợp thường):**
  - Nếu tìm thấy: `<Cách tìm>: <mã> | <họ tên> | <kg> kg (so sánh <c> mã).`
  - Nếu không tìm thấy: `<Cách tìm>: không có <mã> (so sánh <c> mã).`
  - Với `<Cách tìm>` là `Tìm tuần tự` hoặc `Tìm có dừng sớm`.
- **Xử lý bẫy:**
  - **Bẫy 4 (Menu phụ sai):** Không thuộc `{1, 2}` → in `Lựa chọn không hợp lệ.` và không hỏi mã.
  - **Bẫy 1 (Mã sai định dạng):** In `Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số`. (Mã chữ thường hợp lệ như `dn452` vẫn chuẩn hóa thành `DN452` và tra cứu bình thường).

### Chức năng 4 — Thống kê hành lý

- **Input:** Không cần nhập thêm (dùng trực tiếp danh sách `passengers` hiện tại).
- **Output:**
  - `Tổng hành lý ký gửi: <tổng_kg> kg`
  - `Số hành khách vượt 20 kg: <số_lượng> hành khách` (chỉ tính hành khách có khối lượng **lớn hơn hẳn 20 kg**, tức `weight > 20`; khách đúng `20 kg` như `DN452` không bị tính là vượt).
- **Ràng buộc:** Không tạo list phụ, sử dụng bộ nhớ phụ $O(1)$.

### Chức năng 5 — Thoát & Menu chính sai

- **Chức năng 5:** In `Đóng quầy check-in. Chúc chuyến bay tốt đẹp!` và kết thúc chương trình.
- **Bẫy 4 (Menu chính sai):** Nhập ngoài `1..5` (ví dụ `0`, `9`, `abc`, rỗng) → in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hiển thị lại menu chính.

---

## 3. Luồng chương trình (Mã giả)

```text
KHỞI TẠO passengers ← make_passengers()

LẶP VÔ HẠN:
    HIỂN THỊ menu chính (1..5)
    ĐỌC choice (bắt EOFError/KeyboardInterrupt để thoát an toàn)

    NẾU choice == "1":
        HIỂN THỊ menu phụ (1: Toàn bộ, 2: k đầu, 3: k cuối)
        ĐỌC sub_choice
        NẾU sub_choice == "1":
            IN toàn bộ passengers + "Tổng: <n> hành khách"
        NGƯỢC LẠI NẾU sub_choice ∈ {"2", "3"}:
            ĐỌC raw_k
            KIỂM TRA k là số nguyên dương; nếu sai thì IN lỗi và QUAY LẠI menu chính
            LẤY k người đầu (hoặc k người cuối) và IN ra màn hình
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."

    NGƯỢC LẠI NẾU choice == "2":
        ĐỌC raw_code, raw_name, raw_luggage
        GỌI check_in_passenger(passengers, raw_code, raw_name, raw_luggage):
            1. Chuẩn hóa & kiểm tra định dạng mã (2 chữ cái ASCII + 3 chữ số)
            2. Duyệt danh sách:
               - Gặp mã bằng nhau → trả lỗi đã check-in
               - Gặp mã lớn hơn → ghi nhận vị trí chèn và dừng duyệt
            3. Kiểm tra họ tên khác rỗng
            4. Kiểm tra hành lý là số nguyên thuộc [0, 40]
            5. Chèn [code, full_name, luggage_kg] vào vị trí đã tìm
        IN kết quả thành công hoặc thông báo lỗi tương ứng

    NGƯỢC LẠI NẾU choice == "3":
        HIỂN THỊ menu phụ (1: Tìm tuần tự, 2: Tìm có dừng sớm)
        ĐỌC sub_choice
        NẾU sub_choice ∉ {"1", "2"}:
            IN "Lựa chọn không hợp lệ."
        NGƯỢC LẠI:
            ĐỌC raw_code
            NẾU mã sai định dạng:
                IN "Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số"
            NGƯỢC LẠI:
                GỌI linear_search hoặc early_stop_search
                IN thông tin hành khách (hoặc "không có <mã>") kèm số lần so sánh

    NGƯỢC LẠI NẾU choice == "4":
        total_kg ← 0, overweight_count ← 0
        VỚI MỖI passenger TRONG passengers:
            total_kg ← total_kg + passenger[2]
            NẾU passenger[2] > 20:
                overweight_count ← overweight_count + 1
        IN total_kg và overweight_count

    NGƯỢC LẠI NẾU choice == "5":
        IN "Đóng quầy check-in. Chúc chuyến bay tốt đẹp!"
        THOÁT VÒNG LẶP

    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 4. So sánh thuật toán tìm tuần tự và tìm có dừng sớm

Với danh sách 6 hành khách mẫu đã sắp xếp:
`[AB123, BK207, CK310, DN452, HV518, QT609]`

### Bảng số lần so sánh mã

| Mã cần tìm | Có trong DS? | Tìm tuần tự (số mã so sánh) | Tìm có dừng sớm (số mã so sánh) | Số bước tiết kiệm | Chi tiết dừng sớm |
| :-: | :-: | :-: | :-: | :-: | :--- |
| `DN452` | Có (vị trí 4) | 4 | 4 | 0 | So sánh `AB123`, `BK207`, `CK310`, `DN452` → khớp |
| `CA000` | Không | 6 | 3 | 3 (giảm 50%) | So sánh `AB123`, `BK207`, `CK310` (`CK310 > CA000`) → dừng |
| `AA000` | Không | 6 | 1 | 5 (giảm 83.3%) | So sánh `AB123` (`AB123 > AA000`) → dừng ngay |
| `ZZ999` | Không | 6 | 6 | 0 | Mọi mã đều nhỏ hơn `ZZ999` → phải duyệt hết |

### Khi nào dừng sớm có lợi, khi nào không?

- **Có lợi khi:**
  - Mã cần tìm **không có trong danh sách** và **nhỏ hơn ít nhất một mã** trong danh sách (càng nằm về đầu bảng chữ cái thì tiết kiệm càng nhiều, như `AA000` chỉ tốn 1 bước thay vì $n$ bước, `CA000` tốn 3 bước thay vì 6 bước).
  - Xét trung bình trên các truy vấn tìm không thấy phân bố đều, tìm có dừng sớm chỉ mất khoảng $\frac{n}{2}$ phép so sánh thay vì luôn mất $n$ phép so sánh như tìm tuần tự.
- **Không có lợi khi:**
  1. Mã cần tìm **tồn tại trong danh sách** (ví dụ `DN452`): cả hai thuật toán đều dừng ngay tại vị trí tìm thấy nên số lần so sánh bằng nhau (thực tế mỗi bước dừng sớm còn kiểm tra thêm điều kiện `>`).
  2. Mã cần tìm **không tồn tại và lớn hơn mọi mã hiện có** (ví dụ `ZZ999`): điều kiện dừng sớm không bao giờ kích hoạt nên vẫn phải duyệt hết cả $n$ phần tử.

### Độ phức tạp Big-O trường hợp xấu nhất

- **Tìm tuần tự:** $O(n)$ — trường hợp xấu nhất xảy ra khi mã ở cuối danh sách hoặc không tồn tại (cần $n$ phép so sánh).
- **Tìm có dừng sớm:** $O(n)$ — trường hợp xấu nhất xảy ra khi mã ở cuối danh sách hoặc không tồn tại và lớn hơn mọi mã hiện có (vẫn cần $n$ phép so sánh).
- **Nhận xét:** Tìm có dừng sớm **không cải thiện độ phức tạp tiệm cận Big-O** ở trường hợp xấu nhất (cùng bậc $O(n)$), nhưng cải thiện đáng kể hệ số thực tế (trung bình giảm khoảng một nửa số bước) cho các truy vấn không tìm thấy. (Nếu muốn giảm bậc xuống $O(\log n)$, cần dùng **tìm kiếm nhị phân**).

---

## 5. Phân tích độ phức tạp Check-in giữ thứ tự và Thống kê hành lý

### Chi phí Check-in giữ thứ tự theo $n$

Danh sách `passengers` là kiểu `list` của Python (mảng động lưu liên tiếp trong bộ nhớ) đang có $n$ phần tử đã sắp xếp. Thao tác check-in gồm 2 giai đoạn:

1. **Giai đoạn 1 — Tìm vị trí chèn `idx` (kèm kiểm tra trùng mã):**
   - Duyệt tuyến tính từ đầu danh sách đến phần tử đầu tiên có mã $\ge$ mã mới:
     - Chèn ở đầu (`idx = 0`, ví dụ `AA000`): $1$ bước so sánh — $O(1)$.
     - Chèn ở giữa (`idx ≈ n/2`): $\approx \frac{n}{2}$ bước so sánh — $O(n)$.
     - Chèn ở cuối (`idx = n`, ví dụ `ZZ999`): $n$ bước so sánh — $O(n)$.
2. **Giai đoạn 2 — Chèn phần tử bằng `passengers.insert(idx, item)`:**
   - Do cấu trúc mảng liên tiếp, cần dịch phải toàn bộ $n - \text{idx}$ phần tử từ vị trí `idx` trở về cuối:
     - Chèn ở đầu (`idx = 0`): dịch $n$ phần tử — $O(n)$.
     - Chèn ở giữa (`idx ≈ n/2`): dịch $\approx \frac{n}{2}$ phần tử — $O(n)$.
     - Chèn ở cuối (`idx = n`): dịch $0$ phần tử — $O(1)$ khấu hao.

- **Tổng số bước theo $n$:**
  $$T(n) \approx (\text{idx} + 1) + (n - \text{idx}) = n + 1 \text{ bước} = \Theta(n)$$
  Dù chèn ở đầu, ở giữa hay ở cuối danh sách, tổng chi phí tìm vị trí + dịch chuyển vẫn luôn tỉ lệ tuyến tính với $n$ (xấu nhất $O(n)$).

### Vì sao chức năng 4 (Thống kê hành lý) chỉ cần bộ nhớ phụ $O(1)$?

- Hàm `luggage_statistics(passengers)` chỉ duyệt qua danh sách `passengers` hiện có đúng một lần bằng vòng lặp `for` và cập nhật trực tiếp 2 biến tích lũy vô hướng:
  - `total_kg`: cộng dồn khối lượng hành lý từng khách.
  - `overweight_count`: tăng thêm 1 nếu `weight > 20`.
- Thuật toán **không tạo bất kỳ cấu trúc dữ liệu phụ nào có kích thước tỉ lệ theo $n$** (không tạo list chứa danh sách cân nặng `[p[2] for p in passengers]`, không tạo list lọc khách vượt 20 kg `[p for p in passengers if p[2] > 20]`).
- Số lượng ô nhớ cấp phát thêm là hằng số cố định (chỉ vài biến nguyên và tham chiếu phần tử hiện tại), hoàn toàn không tăng khi số hành khách $n$ tăng → **độ phức tạp không gian phụ là $O(1)$** (thời gian chạy là $O(n)$).
