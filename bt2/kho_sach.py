"""Module nghiệp vụ quản lý kho sách cho Fahasa Stock CLI.

Mỗi đầu sách trong danh sách kho là một list con theo thứ tự cố định:
    [mã sách (str), tên sách (str), số cuốn tồn (int), giá bán đồng (int)]

Các hàm nghiệp vụ trong module này không gọi input() hay print().
"""

from typing import List, Optional, Tuple

# Chỉ số các trường trong một đầu sách
IDX_CODE = 0
IDX_TITLE = 1
IDX_STOCK = 2
IDX_PRICE = 3

# Dữ liệu mẫu ban đầu
SAMPLE_BOOKS = [
    ["FB001", "Đắc Nhân Tâm", 12, 86000],
    ["FB002", "Nhà Giả Kim", 25, 79000],
    ["FB003", "Tuổi Trẻ Đáng Giá Bao Nhiêu", 8, 90000],
    ["FB004", "Cây Cam Ngọt Của Tôi", 25, 108000],
    ["FB005", "Mắt Biếc", 4, 110000],
]


def make_books() -> List[list]:
    """(Có sẵn) Trả về bản sao độc lập của danh sách sách mẫu SAMPLE_BOOKS."""
    return [list(book) for book in SAMPLE_BOOKS]


def format_vnd(amount: int) -> str:
    """(Có sẵn) Định dạng số tiền VND với dấu chấm ngăn cách hàng nghìn.

    Ví dụ: 79000 -> '79.000đ'
    """
    return f"{amount:,}".replace(",", ".") + "đ"


def format_book_line(order: int, book: list) -> str:
    """Định dạng một dòng hiển thị thông tin đầu sách kèm số thứ tự."""
    return (
        f"{order}. {book[IDX_CODE]} | {book[IDX_TITLE]} | "
        f"tồn {book[IDX_STOCK]} | {format_vnd(book[IDX_PRICE])}"
    )


def normalize_code(code: str) -> str:
    """Chuẩn hóa mã sách: bỏ khoảng trắng hai đầu và chuyển sang chữ hoa."""
    if not isinstance(code, str):
        return ""
    return code.strip().upper()


def parse_positive_int(raw_text: str, field_name: str = "Số lượng") -> int:
    """Chuyển chuỗi nhập từ người dùng thành số nguyên dương.

    Args:
        raw_text: Chuỗi người dùng nhập.
        field_name: Tên trường để đưa vào thông báo lỗi ('Số lượng' hoặc 'Giá bán').

    Returns:
        Số nguyên dương đã chuyển đổi.

    Raises:
        ValueError: Với thông báo '<field_name> phải là số nguyên dương'
            nếu chuỗi rỗng, không phải số nguyên (vd '2.5', 'abc'), hoặc <= 0.
    """
    error_message = f"{field_name} phải là số nguyên dương"
    if not isinstance(raw_text, str):
        raise ValueError(error_message)

    cleaned = raw_text.strip()
    if not cleaned:
        raise ValueError(error_message)

    try:
        value = int(cleaned)
    except ValueError as exc:
        raise ValueError(error_message) from exc

    if value <= 0:
        raise ValueError(error_message)
    return value


def _validate_positive_int(value: int, field_name: str) -> int:
    """Kiểm tra tham số số nguyên dương cho các hàm nghiệp vụ (loại trừ bool)."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field_name} phải là số nguyên dương")
    return value


def find_book_index(books: List[list], code: str) -> int:
    """Tìm vị trí (chỉ số) của đầu sách theo mã sách (không phân biệt hoa thường).

    Args:
        books: Danh sách kho sách.
        code: Mã sách cần tìm.

    Returns:
        Chỉ số của đầu sách trong kho nếu tìm thấy, ngược lại trả về -1.
    """
    target_code = normalize_code(code)
    if not target_code:
        return -1

    for idx, book in enumerate(books):
        if normalize_code(book[IDX_CODE]) == target_code:
            return idx
    return -1


def find_book(books: List[list], code: str) -> Optional[list]:
    """Tìm và trả về đầu sách theo mã sách, hoặc None nếu không có trong kho."""
    idx = find_book_index(books, code)
    if idx == -1:
        return None
    return books[idx]


def get_inventory_summary(books: List[list]) -> Tuple[int, int, int]:
    """Tính thống kê tổng quan của kho sách.

    Args:
        books: Danh sách kho sách.

    Returns:
        Bộ 3 số nguyên (số_đầu_sách, tổng_số_cuốn, tổng_trị_giá_đồng).
    """
    total_titles = len(books)
    total_copies = 0
    total_value = 0

    for book in books:
        stock = book[IDX_STOCK]
        price = book[IDX_PRICE]
        total_copies += stock
        total_value += stock * price

    return total_titles, total_copies, total_value


def restock_book(books: List[list], code: str, quantity: int) -> int:
    """Nhập thêm sách (cộng dồn số lượng) cho một đầu sách đã có trong kho.

    Args:
        books: Danh sách kho sách.
        code: Mã sách đã có (không phân biệt hoa thường).
        quantity: Số lượng nhập thêm (số nguyên dương).

    Returns:
        Số cuốn tồn mới sau khi cộng dồn.

    Raises:
        ValueError:
            - 'Mã sách không được để trống' nếu mã trống.
            - 'Mã sách <MÃ> không có trong kho' nếu không tìm thấy mã.
            - 'Số lượng phải là số nguyên dương' nếu quantity không hợp lệ.
    """
    norm_code = normalize_code(code)
    if not norm_code:
        raise ValueError("Mã sách không được để trống")

    book = find_book(books, norm_code)
    if book is None:
        raise ValueError(f"Mã sách {norm_code} không có trong kho")

    valid_qty = _validate_positive_int(quantity, "Số lượng")
    book[IDX_STOCK] += valid_qty
    return book[IDX_STOCK]


def add_book(
    books: List[list],
    code: str,
    title: str,
    quantity: int,
    price: int,
) -> list:
    """Thêm một đầu sách mới vào cuối danh sách kho.

    Args:
        books: Danh sách kho sách.
        code: Mã sách mới (không rỗng, chưa tồn tại trong kho).
        title: Tên sách (không rỗng).
        quantity: Số lượng nhập ban đầu (số nguyên dương).
        price: Giá bán theo đồng (số nguyên dương).

    Returns:
        Đầu sách mới vừa được thêm vào kho.

    Raises:
        ValueError:
            - 'Mã sách không được để trống' nếu mã sách rỗng hoặc chỉ có khoảng trắng.
            - 'Mã sách <MÃ> đã tồn tại trong kho' nếu mã đã có trong kho.
            - 'Tên sách không được để trống' nếu tên sách rỗng hoặc chỉ có khoảng trắng.
            - 'Giá bán phải là số nguyên dương' nếu giá bán không hợp lệ.
            - 'Số lượng phải là số nguyên dương' nếu số lượng không hợp lệ.
    """
    norm_code = normalize_code(code)
    if not norm_code:
        raise ValueError("Mã sách không được để trống")

    if find_book_index(books, norm_code) != -1:
        raise ValueError(f"Mã sách {norm_code} đã tồn tại trong kho")

    clean_title = title.strip() if isinstance(title, str) else ""
    if not clean_title:
        raise ValueError("Tên sách không được để trống")

    valid_price = _validate_positive_int(price, "Giá bán")
    valid_qty = _validate_positive_int(quantity, "Số lượng")

    new_book = [norm_code, clean_title, valid_qty, valid_price]
    books.append(new_book)
    return new_book


def sell_book(books: List[list], code: str, quantity: int) -> int:
    """Bán sách tại quầy: kiểm tra tồn kho và trừ số cuốn đã bán.

    Args:
        books: Danh sách kho sách.
        code: Mã sách cần bán (không phân biệt hoa thường).
        quantity: Số lượng bán (số nguyên dương, không vượt quá số tồn).

    Returns:
        Số cuốn còn lại trong kho sau khi bán (có thể bằng 0).

    Raises:
        ValueError:
            - 'Mã sách không được để trống' nếu mã trống.
            - 'Mã sách <MÃ> không có trong kho' nếu mã không tồn tại.
            - 'Số lượng phải là số nguyên dương' nếu số lượng không hợp lệ.
            - 'Không đủ sách: còn <n> cuốn' nếu số lượng bán lớn hơn số tồn.
    """
    norm_code = normalize_code(code)
    if not norm_code:
        raise ValueError("Mã sách không được để trống")

    book = find_book(books, norm_code)
    if book is None:
        raise ValueError(f"Mã sách {norm_code} không có trong kho")

    valid_qty = _validate_positive_int(quantity, "Số lượng")

    current_stock = book[IDX_STOCK]
    if valid_qty > current_stock:
        raise ValueError(f"Không đủ sách: còn {current_stock} cuốn")

    book[IDX_STOCK] -= valid_qty
    return book[IDX_STOCK]


def top_stock_books(books: List[list], top_k: int = 3) -> List[list]:
    """Lấy danh sách top_k đầu sách có số lượng tồn nhiều nhất.

    Sắp xếp giảm dần theo số cuốn tồn; nếu tồn bằng nhau thì giữ nguyên
    thứ tự ban đầu trong kho (nhờ tính ổn định của thuật toán Timsort
    trong hàm sorted()). Danh sách kho gốc không bị thay đổi.

    Args:
        books: Danh sách kho sách.
        top_k: Số lượng đầu sách tối đa cần lấy (mặc định 3).

    Returns:
        Danh sách bản sao của tối đa top_k đầu sách tồn nhiều nhất.
    """
    if top_k <= 0 or not books:
        return []

    # Dùng sorted() tạo danh sách mới để không làm thay đổi thứ tự kho gốc.
    # Timsort của Python ổn định kể cả khi reverse=True nên giữ nguyên thứ tự gốc khi hòa.
    sorted_books = sorted(books, key=lambda book: book[IDX_STOCK], reverse=True)
    return [list(book) for book in sorted_books[:top_k]]
