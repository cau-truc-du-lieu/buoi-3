"""Module nghiệp vụ cho hệ thống Vietjet VJ123 - Quầy Check-in.

Mỗi hành khách được lưu dưới dạng list 3 phần tử:
    [mã_đặt_chỗ, họ_tên, hành_lý_kg]

Danh sách hành khách luôn được duy trì sắp xếp tăng dần theo mã đặt chỗ.
Tất cả hàm trong module này là hàm nghiệp vụ thuần túy, không gọi input() hay print().
"""

# Hằng số cấu hình nghiệp vụ
MIN_LUGGAGE_KG = 0
MAX_LUGGAGE_KG = 40
OVERWEIGHT_THRESHOLD_KG = 20

# Hằng số thông báo lỗi chuẩn
ERR_INVALID_CODE = "Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số"
ERR_EMPTY_NAME = "Lỗi: Họ tên không được để trống"
ERR_INVALID_LUGGAGE = "Lỗi: Hành lý phải là số nguyên từ 0 đến 40"
ERR_INVALID_K = "Lỗi: Số hành khách phải là số nguyên dương"

# Dữ liệu 6 hành khách mẫu (đã sắp xếp tăng dần theo mã đặt chỗ)
_SAMPLE_PASSENGERS = [
    ["AB123", "Nguyễn Minh An", 15],
    ["BK207", "Trần Thu Bình", 23],
    ["CK310", "Lê Hoàng Cường", 7],
    ["DN452", "Phạm Ngọc Dung", 20],
    ["HV518", "Hoàng Văn Hùng", 25],
    ["QT609", "Quách Thị Trang", 10],
]


def make_passengers():
    """Có sẵn: Trả về bản sao độc lập của 6 hành khách mẫu đã sắp xếp tăng dần theo mã."""
    return [passenger.copy() for passenger in _SAMPLE_PASSENGERS]


def format_passenger(passenger):
    """Định dạng thông tin một hành khách thành chuỗi 'MÃ | Họ tên | X kg'."""
    code, full_name, luggage_kg = passenger
    return f"{code} | {full_name} | {luggage_kg} kg"


def normalize_booking_code(raw_code):
    """Chuẩn hóa mã đặt chỗ: bỏ khoảng trắng hai đầu và chuyển sang chữ in hoa."""
    if not isinstance(raw_code, str):
        return ""
    return raw_code.strip().upper()


def is_valid_booking_code(raw_code):
    """Kiểm tra mã đặt chỗ hợp lệ: đúng 2 chữ cái ASCII (A-Z) theo sau bởi 3 chữ số (0-9).

    Chấp nhận chữ thường (sẽ được chuẩn hóa thành chữ hoa khi lưu/tra cứu).
    """
    code = normalize_booking_code(raw_code)
    if len(code) != 5:
        return False
    letters_part = code[:2]
    digits_part = code[2:]
    is_two_ascii_letters = all("A" <= ch <= "Z" for ch in letters_part)
    is_three_ascii_digits = all("0" <= ch <= "9" for ch in digits_part)
    return is_two_ascii_letters and is_three_ascii_digits


def parse_positive_int(raw_value):
    """Chuyển chuỗi đầu vào thành số nguyên dương (> 0).

    Trả về:
        (value, None) nếu hợp lệ.
        (None, ERR_INVALID_K) nếu không phải số nguyên dương.
    """
    if isinstance(raw_value, bool):
        return None, ERR_INVALID_K
    if isinstance(raw_value, int):
        if raw_value > 0:
            return raw_value, None
        return None, ERR_INVALID_K
    if isinstance(raw_value, str):
        cleaned = raw_value.strip()
        if cleaned and all("0" <= ch <= "9" for ch in cleaned):
            value = int(cleaned)
            if value > 0:
                return value, None
    return None, ERR_INVALID_K


def parse_luggage_kg(raw_value):
    """Chuyển đổi và kiểm tra hành lý ký gửi phải là số nguyên từ 0 đến 40.

    Trả về:
        (luggage_kg, None) nếu hợp lệ.
        (None, ERR_INVALID_LUGGAGE) nếu không hợp lệ.
    """
    if isinstance(raw_value, bool):
        return None, ERR_INVALID_LUGGAGE
    if isinstance(raw_value, int):
        value = raw_value
    elif isinstance(raw_value, str):
        cleaned = raw_value.strip()
        if not cleaned:
            return None, ERR_INVALID_LUGGAGE
        digits = cleaned[1:] if cleaned[0] in ("+", "-") else cleaned
        if not digits or not all("0" <= ch <= "9" for ch in digits):
            return None, ERR_INVALID_LUGGAGE
        value = int(cleaned)
    else:
        return None, ERR_INVALID_LUGGAGE

    if MIN_LUGGAGE_KG <= value <= MAX_LUGGAGE_KG:
        return value, None
    return None, ERR_INVALID_LUGGAGE


def get_first_k_passengers(passengers, k):
    """Trả về tối đa k hành khách đầu danh sách (k > số lượng thì trả về toàn bộ)."""
    if k <= 0:
        return []
    return passengers[:k]


def get_last_k_passengers(passengers, k):
    """Trả về tối đa k hành khách cuối danh sách (k > số lượng thì trả về toàn bộ)."""
    if k <= 0:
        return []
    if k >= len(passengers):
        return passengers[:]
    return passengers[-k:]


def check_in_passenger(passengers, raw_code, raw_name, raw_luggage):
    """Kiểm tra dữ liệu và chèn hành khách vào đúng vị trí để giữ danh sách tăng dần.

    Quy tắc kiểm tra và thông báo lỗi:
        - Mã đặt chỗ sai định dạng -> 'Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số'
        - Mã đặt chỗ đã tồn tại -> 'Lỗi: Mã đặt chỗ <mã> đã check-in'
        - Họ tên trống -> 'Lỗi: Họ tên không được để trống'
        - Hành lý không phải số nguyên trong [0, 40] -> 'Lỗi: Hành lý phải là số nguyên từ 0 đến 40'

    Nếu có lỗi, danh sách `passengers` được giữ nguyên.

    Trả về:
        (True, (code, position_1_based, total_count)) nếu check-in thành công.
        (False, error_message) nếu dữ liệu không hợp lệ.
    """
    code = normalize_booking_code(raw_code)
    if not is_valid_booking_code(code):
        return False, ERR_INVALID_CODE

    # Kiểm tra trùng mã (tận dụng thứ tự tăng dần để dừng sớm)
    insert_index = len(passengers)
    for idx, passenger in enumerate(passengers):
        current_code = passenger[0]
        if current_code == code:
            return False, f"Lỗi: Mã đặt chỗ {code} đã check-in"
        if current_code > code:
            insert_index = idx
            break

    full_name = raw_name.strip() if isinstance(raw_name, str) else ""
    if not full_name:
        return False, ERR_EMPTY_NAME

    luggage_kg, luggage_err = parse_luggage_kg(raw_luggage)
    if luggage_err is not None:
        return False, luggage_err

    # Chèn vào đúng vị trí để giữ thứ tự tăng dần theo mã đặt chỗ
    passengers.insert(insert_index, [code, full_name, luggage_kg])
    return True, (code, insert_index + 1, len(passengers))


def linear_search(passengers, raw_code):
    """Tìm kiếm tuần tự theo mã đặt chỗ từ đầu đến cuối danh sách.

    Trả về:
        (passenger, comparisons): hành khách tìm thấy (hoặc None) và số lần so sánh mã.
    """
    target_code = normalize_booking_code(raw_code)
    comparisons = 0
    for passenger in passengers:
        comparisons += 1
        if passenger[0] == target_code:
            return passenger, comparisons
    return None, comparisons


def early_stop_search(passengers, raw_code):
    """Tìm kiếm có dừng sớm trên danh sách đã sắp xếp tăng dần theo mã đặt chỗ.

    Khi gặp mã lớn hơn mã cần tìm thì dừng ngay vì các phần tử phía sau cũng lớn hơn.

    Trả về:
        (passenger, comparisons): hành khách tìm thấy (hoặc None) và số lần so sánh mã.
    """
    target_code = normalize_booking_code(raw_code)
    comparisons = 0
    for passenger in passengers:
        comparisons += 1
        current_code = passenger[0]
        if current_code == target_code:
            return passenger, comparisons
        if current_code > target_code:
            return None, comparisons
    return None, comparisons


def luggage_statistics(passengers):
    """Tính tổng khối lượng hành lý (kg) và số hành khách có hành lý vượt 20 kg.

    Thuật toán duyệt một lần và chỉ dùng biến đếm nguyên nên bộ nhớ phụ là O(1),
    không tạo bất kỳ list phụ nào.

    Trả về:
        (total_kg, overweight_count)
    """
    total_kg = 0
    overweight_count = 0
    for passenger in passengers:
        weight = passenger[2]
        total_kg += weight
        if weight > OVERWEIGHT_THRESHOLD_KG:
            overweight_count += 1
    return total_kg, overweight_count
