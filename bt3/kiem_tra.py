"""Bộ kiểm tra tự động 8 mục cho Vietjet VJ123 Check-in CLI."""

import ast
import os
import subprocess
import sys

import check_in


def muc_1_du_lieu_mau():
    """Mục 1: Kiểm tra make_passengers() trả về bản sao độc lập của 6 hành khách mẫu."""
    ds1 = check_in.make_passengers()
    ds2 = check_in.make_passengers()

    assert len(ds1) == 6, f"Kỳ vọng 6 hành khách, nhận được {len(ds1)}"
    expected_codes = ["AB123", "BK207", "CK310", "DN452", "HV518", "QT609"]
    actual_codes = [p[0] for p in ds1]
    assert actual_codes == expected_codes, f"Mã mẫu không khớp: {actual_codes}"
    assert actual_codes == sorted(actual_codes), "Danh sách mẫu phải tăng dần theo mã"

    # Sửa bản sao không được làm thay đổi lần gọi khác
    ds1[0][1] = "Đã thay đổi"
    ds1.append(["ZZ999", "Khách thử", 10])
    assert len(ds2) == 6 and ds2[0][1] == "Nguyễn Minh An", "make_passengers() phải trả về bản sao độc lập"


def muc_2_xem_danh_sach_va_k():
    """Mục 2: Kiểm tra xem k người đầu, k người cuối (gồm k > n) và kiểm tra k sai."""
    ds = check_in.make_passengers()

    first_3 = check_in.get_first_k_passengers(ds, 3)
    assert [p[0] for p in first_3] == ["AB123", "BK207", "CK310"]

    last_2 = check_in.get_last_k_passengers(ds, 2)
    assert [p[0] for p in last_2] == ["HV518", "QT609"]

    assert len(check_in.get_first_k_passengers(ds, 99)) == 6
    assert len(check_in.get_last_k_passengers(ds, 99)) == 6

    # Bẫy 4: kiểm tra số nguyên dương k
    assert check_in.parse_positive_int("3") == (3, None)
    for bad_k in ["0", "-2", "2.5", "abc", "", "²", False]:
        val, err = check_in.parse_positive_int(bad_k)
        assert val is None and err == "Lỗi: Số hành khách phải là số nguyên dương", f"k={bad_k!r} không báo đúng lỗi"


def muc_3_dinh_dang_ma_dat_cho():
    """Mục 3: Kiểm tra Bẫy 1 — định dạng mã đặt chỗ (2 chữ cái + 3 chữ số, nhận chữ thường)."""
    for valid_code in ["AB123", "ab123", "  dn452 ", "Zz000"]:
        assert check_in.is_valid_booking_code(valid_code), f"Mã hợp lệ bị từ chối: {valid_code!r}"

    for invalid_code in ["A1234", "AB12", "ABC12", "12345", "AB12C", "ĂB123", "", "AB 123"]:
        assert not check_in.is_valid_booking_code(invalid_code), f"Mã sai định dạng lại được chấp nhận: {invalid_code!r}"


def muc_4_check_in_chen_dung_vi_tri():
    """Mục 4: Kiểm tra check-in hợp lệ & Bẫy 3 — chèn đầu, chèn giữa, chèn cuối."""
    ds = check_in.make_passengers()

    # Chèn vào đầu (vị trí 1/7)
    ok, res = check_in.check_in_passenger(ds, "aa001", "Nguyễn Đầu Danh Sách", "10")
    assert ok and res == ("AA001", 1, 7), f"Chèn đầu sai: {ok}, {res}"
    assert ds[0] == ["AA001", "Nguyễn Đầu Danh Sách", 10]

    # Chèn vào cuối (vị trí 8/8)
    ok, res = check_in.check_in_passenger(ds, "ZZ999", "Trần Cuối Danh Sách", "0")
    assert ok and res == ("ZZ999", 8, 8), f"Chèn cuối sai: {ok}, {res}"
    assert ds[-1] == ["ZZ999", "Trần Cuối Danh Sách", 0]

    # Chèn vào giữa (sau BK207, trước CK310 -> vị trí 4/9)
    ok, res = check_in.check_in_passenger(ds, "ca100", "Lê Giữa Danh Sách", "40")
    assert ok and res == ("CA100", 4, 9), f"Chèn giữa sai: {ok}, {res}"

    codes = [p[0] for p in ds]
    assert codes == sorted(codes), f"Danh sách mất thứ tự sau check-in: {codes}"


def muc_5_check_in_du_lieu_sai():
    """Mục 5: Kiểm tra Bẫy 1 & Bẫy 2 — check-in sai giữ nguyên danh sách và đúng thông báo."""
    ds = check_in.make_passengers()
    snapshot = [p.copy() for p in ds]

    cases = [
        ("A1234", "Nguyễn A", "10", "Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số"),
        ("AB12", "Nguyễn A", "10", "Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số"),
        ("dn452", "Trùng Mã", "10", "Lỗi: Mã đặt chỗ DN452 đã check-in"),
        ("CA100", "   ", "10", "Lỗi: Họ tên không được để trống"),
        ("CA100", "Nguyễn A", "-1", "Lỗi: Hành lý phải là số nguyên từ 0 đến 40"),
        ("CA100", "Nguyễn A", "41", "Lỗi: Hành lý phải là số nguyên từ 0 đến 40"),
        ("CA100", "Nguyễn A", "12.5", "Lỗi: Hành lý phải là số nguyên từ 0 đến 40"),
        ("CA100", "Nguyễn A", "abc", "Lỗi: Hành lý phải là số nguyên từ 0 đến 40"),
        ("CA100", "Nguyễn A", "1_0", "Lỗi: Hành lý phải là số nguyên từ 0 đến 40"),
    ]
    for code, name, luggage, expected_msg in cases:
        ok, msg = check_in.check_in_passenger(ds, code, name, luggage)
        assert not ok, f"Đáng lẽ phải lỗi với {(code, name, luggage)}"
        assert msg == expected_msg, f"Thông báo sai: nhận {msg!r}, kỳ vọng {expected_msg!r}"
        assert ds == snapshot, "Danh sách bị thay đổi khi check-in lỗi"


def muc_6_tra_cuu_va_so_sanh():
    """Mục 6: Kiểm tra tìm tuần tự vs tìm có dừng sớm trên 4 mã DN452, CA000, AA000, ZZ999."""
    ds = check_in.make_passengers()

    # DN452: có trong danh sách, cả hai đều 4 bước
    p1, c1 = check_in.linear_search(ds, "dn452")
    p2, c2 = check_in.early_stop_search(ds, "DN452")
    assert p1 is not None and p1[0] == "DN452" and c1 == 4
    assert p2 is not None and p2[0] == "DN452" and c2 == 4

    # CA000: không có, tuần tự 6 bước, dừng sớm 3 bước
    p1, c1 = check_in.linear_search(ds, "CA000")
    p2, c2 = check_in.early_stop_search(ds, "CA000")
    assert p1 is None and c1 == 6
    assert p2 is None and c2 == 3

    # AA000: không có, tuần tự 6 bước, dừng sớm 1 bước
    p1, c1 = check_in.linear_search(ds, "AA000")
    p2, c2 = check_in.early_stop_search(ds, "AA000")
    assert p1 is None and c1 == 6
    assert p2 is None and c2 == 1

    # ZZ999: không có, cả hai đều 6 bước
    p1, c1 = check_in.linear_search(ds, "ZZ999")
    p2, c2 = check_in.early_stop_search(ds, "ZZ999")
    assert p1 is None and c1 == 6
    assert p2 is None and c2 == 6


def muc_7_thong_ke_va_quy_tac_code():
    """Mục 7: Kiểm tra thống kê hành lý O(1) và ràng buộc hàm nghiệp vụ không gọi input/print."""
    ds = check_in.make_passengers()
    total_kg, overweight_count = check_in.luggage_statistics(ds)
    # 15 + 23 + 7 + 20 + 25 + 10 = 100; vượt 20 kg có 23 và 25 (20 kg không tính vượt)
    assert total_kg == 100, f"Tổng kg sai: {total_kg}"
    assert overweight_count == 2, f"Số khách vượt 20 kg sai: {overweight_count}"

    # Kiểm tra AST: check_in.py không gọi input() hay print(), luggage_statistics không tạo list phụ
    check_in_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_in.py")
    with open(check_in_path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename=check_in_path)

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in ("input", "print"), f"check_in.py không được gọi {node.func.id}()"

    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "luggage_statistics":
            for sub in ast.walk(node):
                assert not isinstance(sub, (ast.List, ast.ListComp)), "luggage_statistics không được tạo list phụ"
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name):
                    assert sub.func.id != "list", "luggage_statistics không được gọi list()"


def muc_8_kiem_thu_cli_main():
    """Mục 8: Tự chạy main.py với kịch bản gồm cả thao tác đúng và dữ liệu sai."""
    main_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.py")
    inputs = [
        # Chức năng 1: Xem 3 người đầu
        "1", "2", "3",
        # Chức năng 1: Xem toàn bộ
        "1", "1",
        # Chức năng 1: Xem 2 người cuối
        "1", "3", "2",
        # Bẫy 4: k sai và menu phụ xem sai
        "1", "2", "0",
        "1", "3", "abc",
        "1", "9",
        # Chức năng 3: Tìm tuần tự & dừng sớm theo đúng màn hình mẫu
        "3", "1", "DN452",
        "3", "2", "DN452",
        "3", "2", "CA000",
        "3", "2", "AA000",
        # Bẫy 1 & Bẫy 4 ở tra cứu
        "3", "2", "A1234",
        "3", "9",
        # Chức năng 2: Check-in sai (Bẫy 1, Bẫy 2)
        "2", "AB12", "Nguyễn A", "10",
        "2", "DN452", "Trùng Mã", "15",
        "2", "CA100", "   ", "15",
        "2", "CA100", "Nguyễn A", "45",
        # Chức năng 2: Check-in hợp lệ ở hai đầu (Bẫy 3) và chữ thường
        "2", "aa001", "Nguyễn Đầu", "22",
        "2", "ZZ999", "Trần Cuối", "18",
        # Chức năng 4: Thống kê hành lý (100 + 22 + 18 = 140 kg; vượt 20 kg = 3 khách)
        "4",
        # Bẫy 4: Menu chính sai
        "9",
        "abc",
        # Chức năng 5: Thoát
        "5",
    ]
    input_data = "\n".join(inputs) + "\n"

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    proc = subprocess.run(
        [sys.executable, main_path],
        input=input_data,
        text=True,
        encoding="utf-8",
        capture_output=True,
        env=env,
        timeout=15,
    )

    assert proc.returncode == 0, f"main.py thoát với mã lỗi {proc.returncode}:\n{proc.stderr}"
    out = proc.stdout

    expected_snippets = [
        "===== VIETJET VJ123 - QUẦY CHECK-IN =====",
        "1. AB123 | Nguyễn Minh An | 15 kg",
        "2. BK207 | Trần Thu Bình | 23 kg",
        "3. CK310 | Lê Hoàng Cường | 7 kg",
        "Tổng: 6 hành khách",
        "Lỗi: Số hành khách phải là số nguyên dương",
        "Lựa chọn không hợp lệ.",
        "Tìm tuần tự: DN452 | Phạm Ngọc Dung | 20 kg (so sánh 4 mã).",
        "Tìm có dừng sớm: DN452 | Phạm Ngọc Dung | 20 kg (so sánh 4 mã).",
        "Tìm có dừng sớm: không có CA000 (so sánh 3 mã).",
        "Tìm có dừng sớm: không có AA000 (so sánh 1 mã).",
        "Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số",
        "Lỗi: Mã đặt chỗ DN452 đã check-in",
        "Lỗi: Họ tên không được để trống",
        "Lỗi: Hành lý phải là số nguyên từ 0 đến 40",
        "Đã check-in AA001 ở vị trí 1/7.",
        "Đã check-in ZZ999 ở vị trí 8/8.",
        "Tổng hành lý ký gửi: 140 kg",
        "Số hành khách vượt 20 kg: 3 hành khách",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Đóng quầy check-in. Chúc chuyến bay tốt đẹp!",
    ]

    for snippet in expected_snippets:
        assert snippet in out, f"Thiếu thông báo kỳ vọng trong output của main.py:\n  {snippet!r}\n--- OUTPUT ---\n{out}"


def run_all_tests():
    """Chạy toàn bộ 8 mục kiểm tra và in kết quả chi tiết."""
    if hasattr(sys.stdout, "reconfigure") and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")

    tests = [
        ("Mục 1 - Dữ liệu mẫu make_passengers()", muc_1_du_lieu_mau),
        ("Mục 2 - Xem danh sách & kiểm tra k", muc_2_xem_danh_sach_va_k),
        ("Mục 3 - Định dạng mã đặt chỗ (Bẫy 1)", muc_3_dinh_dang_ma_dat_cho),
        ("Mục 4 - Check-in chèn đúng vị trí (Bẫy 3)", muc_4_check_in_chen_dung_vi_tri),
        ("Mục 5 - Check-in dữ liệu sai (Bẫy 2)", muc_5_check_in_du_lieu_sai),
        ("Mục 6 - Tìm tuần tự & tìm có dừng sớm", muc_6_tra_cuu_va_so_sanh),
        ("Mục 7 - Thống kê O(1) & quy tắc hàm nghiệp vụ", muc_7_thong_ke_va_quy_tac_code),
        ("Mục 8 - Kiểm thử tích hợp CLI main.py", muc_8_kiem_thu_cli_main),
    ]

    passed = 0
    for label, test_fn in tests:
        try:
            test_fn()
            print(f"[ĐẠT] {label}")
            passed += 1
        except AssertionError as exc:
            print(f"[KHÔNG ĐẠT] {label}: {exc}")
        except Exception as exc:
            print(f"[LỖI] {label}: {type(exc).__name__}: {exc}")

    print(f"\nKết quả: {passed}/{len(tests)} mục đạt.")
    if passed != len(tests):
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()
