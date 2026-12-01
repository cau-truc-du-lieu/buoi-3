"""Chương trình CLI cho quầy check-in chuyến bay Vietjet VJ123."""

import sys

from check_in import (
    ERR_INVALID_CODE,
    check_in_passenger,
    early_stop_search,
    format_passenger,
    get_first_k_passengers,
    get_last_k_passengers,
    is_valid_booking_code,
    linear_search,
    luggage_statistics,
    make_passengers,
    normalize_booking_code,
    parse_positive_int,
)

# Hằng số thông báo giao diện CLI
MSG_INVALID_MAIN_CHOICE = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
MSG_INVALID_SUB_CHOICE = "Lựa chọn không hợp lệ."
MSG_GOODBYE = "Đóng quầy check-in. Chúc chuyến bay tốt đẹp!"


def configure_utf8_streams():
    """Đảm bảo stdin/stdout dùng UTF-8 khi chạy qua pipe (tránh lỗi tiếng Việt trên Windows)."""
    if hasattr(sys.stdout, "reconfigure") and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stdin, "reconfigure") and not sys.stdin.isatty():
        sys.stdin.reconfigure(encoding="utf-8")


def print_main_menu():
    """Hiển thị menu chính của quầy check-in."""
    print("===== VIETJET VJ123 - QUẦY CHECK-IN =====")
    print("1. Xem danh sách hành khách")
    print("2. Check-in hành khách")
    print("3. Tra cứu mã đặt chỗ")
    print("4. Thống kê hành lý")
    print("5. Thoát")


def print_passenger_list(passengers, show_total=False):
    """In danh sách hành khách theo thứ tự đánh số bắt đầu từ 1."""
    for index, passenger in enumerate(passengers, start=1):
        print(f"{index}. {format_passenger(passenger)}")
    if show_total:
        print(f"Tổng: {len(passengers)} hành khách")


def handle_view_passengers(passengers):
    """Xử lý chức năng 1: Xem toàn bộ, k người đầu hoặc k người cuối."""
    print("1. Toàn bộ  2. k người đầu  3. k người cuối")
    sub_choice = input("Chọn cách xem: ").strip()

    if sub_choice == "1":
        print_passenger_list(passengers, show_total=True)
        return

    if sub_choice in ("2", "3"):
        raw_k = input("Số hành khách: ")
        k, error_message = parse_positive_int(raw_k)
        if error_message is not None:
            print(error_message)
            return

        if sub_choice == "2":
            subset = get_first_k_passengers(passengers, k)
        else:
            subset = get_last_k_passengers(passengers, k)
        print_passenger_list(subset, show_total=False)
        return

    print(MSG_INVALID_SUB_CHOICE)


def handle_check_in(passengers):
    """Xử lý chức năng 2: Nhập thông tin và check-in hành khách vào đúng thứ tự."""
    raw_code = input("Mã đặt chỗ: ")
    raw_name = input("Họ tên: ")
    raw_luggage = input("Hành lý ký gửi (kg): ")

    success, result = check_in_passenger(passengers, raw_code, raw_name, raw_luggage)
    if success:
        code, position, total = result
        print(f"Đã check-in {code} ở vị trí {position}/{total}.")
    else:
        print(result)


def handle_search_passenger(passengers):
    """Xử lý chức năng 3: Tra cứu mã đặt chỗ theo tìm tuần tự hoặc tìm có dừng sớm."""
    print("1. Tìm tuần tự  2. Tìm có dừng sớm")
    sub_choice = input("Chọn cách tìm: ").strip()

    if sub_choice not in ("1", "2"):
        print(MSG_INVALID_SUB_CHOICE)
        return

    raw_code = input("Mã đặt chỗ: ")
    if not is_valid_booking_code(raw_code):
        print(ERR_INVALID_CODE)
        return

    code = normalize_booking_code(raw_code)
    if sub_choice == "1":
        method_label = "Tìm tuần tự"
        passenger, comparisons = linear_search(passengers, code)
    else:
        method_label = "Tìm có dừng sớm"
        passenger, comparisons = early_stop_search(passengers, code)

    if passenger is not None:
        print(f"{method_label}: {format_passenger(passenger)} (so sánh {comparisons} mã).")
    else:
        print(f"{method_label}: không có {code} (so sánh {comparisons} mã).")


def handle_luggage_stats(passengers):
    """Xử lý chức năng 4: Thống kê tổng kg hành lý và số khách vượt 20 kg (bộ nhớ O(1))."""
    total_kg, overweight_count = luggage_statistics(passengers)
    print(f"Tổng hành lý ký gửi: {total_kg} kg")
    print(f"Số hành khách vượt 20 kg: {overweight_count} hành khách")


def main():
    """Vòng lặp chính của chương trình Vietjet Check-in CLI."""
    configure_utf8_streams()
    passengers = make_passengers()

    while True:
        print_main_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                handle_view_passengers(passengers)
            elif choice == "2":
                handle_check_in(passengers)
            elif choice == "3":
                handle_search_passenger(passengers)
            elif choice == "4":
                handle_luggage_stats(passengers)
            elif choice == "5":
                print(MSG_GOODBYE)
                break
            else:
                print(MSG_INVALID_MAIN_CHOICE)
        except (EOFError, KeyboardInterrupt):
            print()
            print(MSG_GOODBYE)
            break
        print()


if __name__ == "__main__":
    main()
