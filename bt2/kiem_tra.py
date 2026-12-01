"""Bộ kiểm thử tự động 7 mục cho Fahasa Stock CLI.

Chạy bằng lệnh:
    python kiem_tra.py
"""

import ast
import os
import subprocess
import sys

import kho_sach
from kho_sach import (
    SAMPLE_BOOKS,
    add_book,
    find_book,
    format_vnd,
    get_inventory_summary,
    make_books,
    parse_positive_int,
    restock_book,
    sell_book,
    top_stock_books,
)


def configure_utf8_output() -> None:
    """Đảm bảo in tiếng Việt không lỗi trên console Windows."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass


def assert_raises_message(func, args, expected_message: str) -> None:
    """Kiểm tra hàm ném ValueError chứa đúng thông báo mong đợi."""
    try:
        func(*args)
    except ValueError as err:
        assert str(err) == expected_message, (
            f"Thông báo lỗi sai: mong đợi '{expected_message}', "
            f"nhận được '{err}'"
        )
        return
    raise AssertionError(
        f"Mong đợi ValueError('{expected_message}') nhưng không có lỗi nào được ném"
    )


def test_1_sample_data_and_helpers() -> None:
    """Mục 1: Dữ liệu mẫu, hàm tiện ích và quy tắc không dùng input/print trong kho_sach.py."""
    # Kiểm tra kho_sach.py không gọi input() hay print()
    module_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kho_sach.py")
    with open(module_path, "r", encoding="utf-8") as file_obj:
        tree = ast.parse(file_obj.read(), filename="kho_sach.py")

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in {"input", "print"}, (
                f"kho_sach.py không được gọi {node.func.id}()"
            )

    # Kiểm tra make_books() trả về bản sao độc lập
    books_a = make_books()
    books_b = make_books()
    assert books_a == SAMPLE_BOOKS
    books_a[0][2] = 999
    books_a.append(["FB999", "Test", 1, 1000])
    assert books_b == SAMPLE_BOOKS
    assert SAMPLE_BOOKS[0][2] == 12
    assert len(SAMPLE_BOOKS) == 5

    # Kiểm tra format_vnd
    assert format_vnd(0) == "0đ"
    assert format_vnd(79000) == "79.000đ"
    assert format_vnd(6867000) == "6.867.000đ"

    # Kiểm tra parse_positive_int với dữ liệu đúng và Bẫy 1
    assert parse_positive_int("15", "Số lượng") == 15
    assert parse_positive_int(" 135000 ", "Giá bán") == 135000

    for bad_input in ("0", "-2", "2.5", "abc", "", "   "):
        assert_raises_message(
            parse_positive_int,
            (bad_input, "Số lượng"),
            "Số lượng phải là số nguyên dương",
        )
        assert_raises_message(
            parse_positive_int,
            (bad_input, "Giá bán"),
            "Giá bán phải là số nguyên dương",
        )


def test_2_view_inventory_and_find() -> None:
    """Mục 2: Xem tổng tồn kho và tìm kiếm mã sách không phân biệt hoa thường."""
    books = make_books()
    total_titles, total_copies, total_value = get_inventory_summary(books)
    assert total_titles == 5
    assert total_copies == 74
    assert total_value == 6867000
    assert format_vnd(total_value) == "6.867.000đ"

    # Kho rỗng
    assert get_inventory_summary([]) == (0, 0, 0)

    # Tìm sách không phân biệt hoa thường và có khoảng trắng
    found = find_book(books, "  fb005 ")
    assert found is not None and found[1] == "Mắt Biếc"
    assert find_book(books, "FB999") is None
    assert find_book(books, "   ") is None


def test_3_restock_existing_book() -> None:
    """Mục 3: Nhập cộng dồn sách đã có và kiểm tra Bẫy 1."""
    books = make_books()
    new_stock = restock_book(books, "fb005", 6)
    assert new_stock == 10
    assert len(books) == 5
    assert books[4][2] == 10

    snapshot = [list(book) for book in books]
    for bad_qty in (0, -2, 2.5, "abc", True, False):
        assert_raises_message(
            restock_book,
            (books, "FB001", bad_qty),
            "Số lượng phải là số nguyên dương",
        )
    assert_raises_message(
        restock_book,
        (books, "FB999", 5),
        "Mã sách FB999 không có trong kho",
    )
    assert_raises_message(
        restock_book,
        (books, "   ", 5),
        "Mã sách không được để trống",
    )
    assert books == snapshot


def test_4_add_new_book_and_traps() -> None:
    """Mục 4: Thêm đầu sách mới và kiểm tra Bẫy 1, Bẫy 3."""
    books = make_books()
    added = add_book(books, " fb006 ", " Hai Số Phận ", 20, 135000)
    assert added == ["FB006", "Hai Số Phận", 20, 135000]
    assert len(books) == 6
    assert books[-1] == ["FB006", "Hai Số Phận", 20, 135000]

    snapshot = [list(book) for book in books]

    # Bẫy 3: Mã trống, mã đã có, tên trống
    assert_raises_message(
        add_book,
        (books, "   ", "Sách Mới", 5, 50000),
        "Mã sách không được để trống",
    )
    assert_raises_message(
        add_book,
        (books, "fb001", "Trùng Mã", 5, 50000),
        "Mã sách FB001 đã tồn tại trong kho",
    )
    assert_raises_message(
        add_book,
        (books, "FB007", "   ", 5, 50000),
        "Tên sách không được để trống",
    )

    # Bẫy 1: Giá bán hoặc số lượng sai
    for bad_val in (0, -10, 2.5, "abc", True):
        assert_raises_message(
            add_book,
            (books, "FB007", "Sách Hợp Lệ", 5, bad_val),
            "Giá bán phải là số nguyên dương",
        )
        assert_raises_message(
            add_book,
            (books, "FB007", "Sách Hợp Lệ", bad_val, 50000),
            "Số lượng phải là số nguyên dương",
        )

    assert books == snapshot


def test_5_sell_book_and_traps() -> None:
    """Mục 5: Bán sách, bán hết về 0 và kiểm tra Bẫy 1, Bẫy 2."""
    books = make_books()

    # Bán thường
    remaining = sell_book(books, "FB001", 5)
    assert remaining == 7
    assert books[0][2] == 7

    # Bán đúng bằng số tồn -> còn 0 cuốn
    remaining_zero = sell_book(books, "fb005", 4)
    assert remaining_zero == 0
    assert books[4][2] == 0

    snapshot = [list(book) for book in books]

    # Bẫy 2: Mã không có trong kho
    assert_raises_message(
        sell_book,
        (books, "fb999", 1),
        "Mã sách FB999 không có trong kho",
    )

    # Bẫy 2: Bán quá tồn (kể cả khi tồn đang là 0)
    assert_raises_message(
        sell_book,
        (books, "FB005", 1),
        "Không đủ sách: còn 0 cuốn",
    )
    assert_raises_message(
        sell_book,
        (books, "FB002", 26),
        "Không đủ sách: còn 25 cuốn",
    )

    # Bẫy 1: Số lượng bán sai
    for bad_qty in (0, -3, 1.5, "abc", False):
        assert_raises_message(
            sell_book,
            (books, "FB002", bad_qty),
            "Số lượng phải là số nguyên dương",
        )

    assert books == snapshot


def test_6_top_3_stable_and_non_mutating() -> None:
    """Mục 6: Top 3 tồn nhiều nhất, giữ thứ tự kho khi hòa và không đổi kho gốc."""
    books = make_books()
    original_snapshot = [list(book) for book in books]

    top3 = top_stock_books(books, top_k=3)
    assert [book[0] for book in top3] == ["FB002", "FB004", "FB001"]
    assert [book[2] for book in top3] == [25, 25, 12]

    # Kho gốc phải giữ nguyên thứ tự và giá trị
    assert books == original_snapshot

    # Chỉnh sửa danh sách top3 trả về không được làm thay đổi kho gốc
    top3[0][2] = 9999
    assert books == original_snapshot

    # Trường hợp ít hơn 3 đầu sách và kho rỗng
    small = books[:2]
    assert [book[0] for book in top_stock_books(small, 3)] == ["FB002", "FB001"]
    assert top_stock_books([], 3) == []


def test_7_cli_integration() -> None:
    """Mục 7: Tự động chạy main.py với kịch bản đầy đủ (đúng + mọi bẫy) và kiểm tra output."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_path = os.path.join(script_dir, "main.py")

    # Kịch bản mô phỏng thao tác nhân viên bao gồm mọi chức năng và tất cả 4 bẫy
    cli_inputs = [
        "4",                      # Xem Top 3 trước
        "1",                      # Xem kho -> kiểm tra thứ tự kho gốc không đổi
        "2", "fb005", "6",        # Nhập cộng dồn FB005: 4 -> 10
        "2", "FB006", "Hai Số Phận", "135000", "20",  # Thêm sách mới FB006
        "2", "fb001", "0",        # Bẫy 1: số lượng = 0
        "2", "fb001", "-2",       # Bẫy 1: số lượng âm
        "2", "fb001", "2.5",      # Bẫy 1: số lượng số thực
        "2", "fb001", "abc",      # Bẫy 1: số lượng chữ
        "2", "FB007", "Sách Lỗi Giá", "abc",  # Bẫy 1: giá bán sai
        "2", "",                  # Bẫy 3: mã sách trống
        "2", "FB008", "   ",      # Bẫy 3: tên sách trống
        "3", "fb999",             # Bẫy 2: bán mã không tồn tại
        "3", "fb003", "99",       # Bẫy 2: bán quá tồn (còn 8 cuốn)
        "3", "fb003", "8",        # Bán đúng bằng tồn -> còn 0 cuốn
        "9",                      # Bẫy 4: menu số ngoài 1..5
        "abc",                    # Bẫy 4: menu nhập chữ
        "1",                      # Xem kho cuối: kiểm tra tổng sách & trị giá đúng
        "5",                      # Thoát chương trình
    ]
    stdin_payload = "\n".join(cli_inputs) + "\n"

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    result = subprocess.run(
        [sys.executable, main_path],
        input=stdin_payload,
        text=True,
        encoding="utf-8",
        capture_output=True,
        cwd=script_dir,
        env=env,
        timeout=15,
    )

    assert result.returncode == 0, (
        f"main.py thoát với mã lỗi {result.returncode}.\nSTDERR:\n{result.stderr}"
    )
    assert "Traceback" not in result.stderr, f"Phát hiện Traceback:\n{result.stderr}"

    output = result.stdout
    expected_fragments = [
        "===== FAHASA NGUYỄN HUỆ - QUẢN LÝ KHO SÁCH =====",
        "Top 3 sách tồn nhiều nhất:",
        "1. FB002 | Nhà Giả Kim | tồn 25 | 79.000đ",
        "2. FB004 | Cây Cam Ngọt Của Tôi | tồn 25 | 108.000đ",
        "3. FB001 | Đắc Nhân Tâm | tồn 12 | 86.000đ",
        "1. FB001 | Đắc Nhân Tâm | tồn 12 | 86.000đ",
        "Tổng: 5 đầu sách, 74 cuốn, trị giá 6.867.000đ",
        "Mã đã có: Mắt Biếc (tồn 4).",
        "Đã cộng thêm sách. Tồn mới: 10.",
        "Đã thêm sách mới FB006. Kho có 6 đầu sách.",
        "Lỗi: Số lượng phải là số nguyên dương",
        "Lỗi: Giá bán phải là số nguyên dương",
        "Lỗi: Mã sách không được để trống",
        "Lỗi: Tên sách không được để trống",
        "Lỗi: Mã sách FB999 không có trong kho",
        "Lỗi: Không đủ sách: còn 8 cuốn",
        "Còn lại: 0 cuốn.",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        # Kiểm tra tổng cuối:
        # Ban đầu: 5 đầu, 74 cuốn, 6.867.000đ
        # +6 FB005 (110k) = +660.000đ
        # +20 FB006 (135k) = +2.700.000đ
        # -8 FB003 (90k) = -720.000đ
        # => 6 đầu, 74 + 6 + 20 - 8 = 92 cuốn, 6.867.000 + 660.000 + 2.700.000 - 720.000 = 9.507.000đ
        "Tổng: 6 đầu sách, 92 cuốn, trị giá 9.507.000đ",
        "Đã đóng sổ kho. Hẹn gặp lại!",
    ]

    for fragment in expected_fragments:
        assert fragment in output, (
            f"Không tìm thấy đoạn thông báo bắt buộc trong output CLI:\n"
            f"  Thiếu: {fragment!r}\n"
            f"--- OUTPUT ---\n{output}"
        )


def main() -> None:
    """Chạy lần lượt cả 7 mục kiểm thử và in kết quả tổng hợp."""
    configure_utf8_output()

    tests = [
        ("Mục 1: Dữ liệu mẫu, hàm tiện ích & tách lớp I/O", test_1_sample_data_and_helpers),
        ("Mục 2: Xem kho sách & tìm kiếm mã sách", test_2_view_inventory_and_find),
        ("Mục 3: Nhập cộng dồn sách đã có & Bẫy 1", test_3_restock_existing_book),
        ("Mục 4: Thêm sách mới & Bẫy 1, Bẫy 3", test_4_add_new_book_and_traps),
        ("Mục 5: Bán sách & Bẫy 1, Bẫy 2", test_5_sell_book_and_traps),
        ("Mục 6: Top 3 tồn nhiều nhất (ổn định, không đổi kho)", test_6_top_3_stable_and_non_mutating),
        ("Mục 7: Kiểm thử tích hợp CLI main.py (cả 4 bẫy)", test_7_cli_integration),
    ]

    passed = 0
    for name, test_fn in tests:
        try:
            test_fn()
            print(f"[ĐẠT] {name}")
            passed += 1
        except AssertionError as err:
            print(f"[TRƯỢT] {name}\n  Chi tiết: {err}")
        except Exception as err:
            print(f"[LỖI] {name}\n  Ngoại lệ: {type(err).__name__}: {err}")

    print(f"\nKết quả: {passed}/{len(tests)} mục đạt.")
    if passed != len(tests):
        sys.exit(1)


if __name__ == "__main__":
    main()
