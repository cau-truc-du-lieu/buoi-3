"""Chương trình CLI quản lý kho sách - Fahasa Stock CLI (chi nhánh Nguyễn Huệ)."""

import sys
from typing import List

from kho_sach import (
    IDX_CODE,
    IDX_STOCK,
    IDX_TITLE,
    add_book,
    find_book,
    format_book_line,
    format_vnd,
    get_inventory_summary,
    make_books,
    normalize_code,
    parse_positive_int,
    restock_book,
    sell_book,
    top_stock_books,
)


def configure_utf8_io() -> None:
    """Đảm bảo luồng nhập/xuất dùng UTF-8 để hiển thị đúng tiếng Việt trên Windows."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                # Bỏ qua nếu môi trường không hỗ trợ đổi encoding luồng
                pass


def print_menu() -> None:
    """Hiển thị menu chính của chương trình."""
    print("===== FAHASA NGUYỄN HUỆ - QUẢN LÝ KHO SÁCH =====")
    print("1. Xem kho sách")
    print("2. Nhập sách")
    print("3. Bán sách")
    print("4. Top 3 sách tồn nhiều nhất")
    print("5. Thoát")


def handle_view_inventory(books: List[list]) -> None:
    """Chức năng 1: Xem toàn bộ kho sách và thống kê tổng."""
    if not books:
        print("Kho sách hiện đang trống.")
    else:
        for order, book in enumerate(books, start=1):
            print(format_book_line(order, book))

    total_titles, total_copies, total_value = get_inventory_summary(books)
    print(
        f"Tổng: {total_titles} đầu sách, {total_copies} cuốn, "
        f"trị giá {format_vnd(total_value)}"
    )


def handle_import_book(books: List[list]) -> None:
    """Chức năng 2: Nhập thêm sách đã có (cộng dồn) hoặc thêm đầu sách mới."""
    raw_code = input("Mã sách: ")
    norm_code = normalize_code(raw_code)
    if not norm_code:
        print("Lỗi: Mã sách không được để trống")
        return

    existing_book = find_book(books, norm_code)
    if existing_book is not None:
        print(
            f"Mã đã có: {existing_book[IDX_TITLE]} "
            f"(tồn {existing_book[IDX_STOCK]})."
        )
        raw_qty = input("Số lượng nhập thêm: ")
        try:
            quantity = parse_positive_int(raw_qty, "Số lượng")
            new_stock = restock_book(books, norm_code, quantity)
            print(f"Đã cộng thêm sách. Tồn mới: {new_stock}.")
        except ValueError as err:
            print(f"Lỗi: {err}")
        return

    # Mã chưa có trong kho: hỏi thông tin đầu sách mới
    raw_title = input("Tên sách: ")
    if not raw_title.strip():
        print("Lỗi: Tên sách không được để trống")
        return

    raw_price = input("Giá bán (đồng): ")
    try:
        price = parse_positive_int(raw_price, "Giá bán")
    except ValueError as err:
        print(f"Lỗi: {err}")
        return

    raw_qty = input("Số lượng nhập: ")
    try:
        quantity = parse_positive_int(raw_qty, "Số lượng")
        new_book = add_book(books, norm_code, raw_title, quantity, price)
        print(
            f"Đã thêm sách mới {new_book[IDX_CODE]}. "
            f"Kho có {len(books)} đầu sách."
        )
    except ValueError as err:
        print(f"Lỗi: {err}")


def handle_sell_book(books: List[list]) -> None:
    """Chức năng 3: Bán sách tại quầy và cập nhật số cuốn còn lại."""
    raw_code = input("Mã sách: ")
    norm_code = normalize_code(raw_code)
    if not norm_code:
        print("Lỗi: Mã sách không được để trống")
        return

    existing_book = find_book(books, norm_code)
    if existing_book is None:
        print(f"Lỗi: Mã sách {norm_code} không có trong kho")
        return

    raw_qty = input("Số lượng bán: ")
    try:
        quantity = parse_positive_int(raw_qty, "Số lượng")
        remaining = sell_book(books, norm_code, quantity)
        print(
            f"Đã bán {quantity} cuốn {existing_book[IDX_TITLE]}. "
            f"Còn lại: {remaining} cuốn."
        )
    except ValueError as err:
        print(f"Lỗi: {err}")


def handle_top_stock(books: List[list]) -> None:
    """Chức năng 4: Xem top 3 đầu sách tồn kho nhiều nhất (không đổi kho gốc)."""
    top_books = top_stock_books(books, top_k=3)
    if not top_books:
        print("Kho sách hiện đang trống.")
        return

    print("Top 3 sách tồn nhiều nhất:")
    for order, book in enumerate(top_books, start=1):
        print(format_book_line(order, book))


def run_cli() -> None:
    """Vòng lặp chính điều phối menu Fahasa Stock CLI."""
    configure_utf8_io()
    books = make_books()

    while True:
        print_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nĐã đóng sổ kho. Hẹn gặp lại!")
            break

        try:
            if choice == "1":
                handle_view_inventory(books)
            elif choice == "2":
                handle_import_book(books)
            elif choice == "3":
                handle_sell_book(books)
            elif choice == "4":
                handle_top_stock(books)
            elif choice == "5":
                print("Đã đóng sổ kho. Hẹn gặp lại!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except (EOFError, KeyboardInterrupt):
            print("\nĐã đóng sổ kho. Hẹn gặp lại!")
            break
        except Exception as err:
            # Bảo vệ vòng lặp để chương trình không bao giờ dừng đột ngột vì lỗi
            print(f"Lỗi: {err}")

        print()


if __name__ == "__main__":
    run_cli()
