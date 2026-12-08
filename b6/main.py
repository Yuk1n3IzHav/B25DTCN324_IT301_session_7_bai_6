"""Chương trình menu dòng lệnh theo dõi giá cổ phiếu SSI. Chạy: python main.py"""
from gia_co_phieu import make_prices, money, add_price, recent_average, best_trade, benchmark

SIZES = (50000, 100000, 200000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SSI IBOARD - THEO DÕI GIÁ FPT =====")
    print("1. Thêm giá phiên mới")
    print("2. Xem k phiên gần nhất")
    print("3. Thời điểm mua bán tốt nhất trong quá khứ")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def main():
    """Vòng lặp menu; lỗi dữ liệu được thông báo và chương trình tiếp tục."""
    prices = make_prices()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            price_text = input("Giá đóng cửa (đồng): ")
            try:
                session = add_price(prices, price_text)
                print(f"Đã thêm phiên {session}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "2":
            k_text = input("Số phiên: ").strip()
            try:
                # int() chấp nhận khoảng trắng nhưng không chấp nhận số thập phân.
                k = int(k_text)
                recent, average = recent_average(prices, k)
                if average is None:
                    print("Chưa có dữ liệu giá.")
                else:
                    print(", ".join(money(price) for price in recent))
                    print(f"Trung bình {len(recent)} phiên: {money(average)}")
            except ValueError:
                print("Lỗi: Số phiên phải là số nguyên dương")

        elif choice == "3":
            result = best_trade(prices)
            if result is None:
                print("Không có cách mua bán nào có lãi.")
            else:
                buy_session, sell_session, profit = result
                print(
                    f"Mua phiên {buy_session}, bán phiên {sell_session}: "
                    f"lãi {money(profit)} mỗi cổ phiếu."
                )

        elif choice == "4":
            rows = benchmark(SIZES)
            print("n | best_trade (ms) | getsizeof list giá (byte)")
            previous_ms = None
            for n, milliseconds, size_bytes in rows:
                ratio = ""
                if previous_ms is not None and previous_ms > 0:
                    ratio = f" (x{milliseconds / previous_ms:.1f})"
                print(f"{n} | {milliseconds:.2f}{ratio} | {size_bytes}")
                previous_ms = milliseconds

        elif choice == "5":
            print("Lưu ý: số liệu chỉ để học, không phải khuyến nghị đầu tư. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
