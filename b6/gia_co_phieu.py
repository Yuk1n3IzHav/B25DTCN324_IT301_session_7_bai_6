"""Nghiệp vụ theo dõi giá đóng cửa một mã cổ phiếu trên ứng dụng SSI iBoard.

Giá đóng cửa lưu trong list số nguyên (đồng), phiên cũ trước, phiên mới sau.
Đây là bài học xử lý mảng, không phải khuyến nghị đầu tư.
"""
import sys
import timeit

SAMPLE = [97500, 98200, 96800, 95400, 99100, 101300, 100200, 102800, 101900, 103500]


def make_prices():
    """Có sẵn. Trả về bản sao giá 10 phiên mẫu của mã FPT."""
    return SAMPLE[:]


def make_big_prices(n):
    """Có sẵn. Giá giả lập n phiên."""
    return [50000 + (k * 7919) % 30000 for k in range(n)]


def money(amount):
    """Có sẵn. 103500 -> "103.500đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_price(prices, text):
    """Thêm giá phiên mới vào cuối; giá hợp lệ từ 1.000 đến 10.000.000 đồng."""
    try:
        # Chỉ chấp nhận chuỗi biểu diễn số nguyên, không nhận số thực hay dấu thập phân.
        value = int(text.strip())
        if str(value) != text.strip() and text.strip() not in (f"+{value}",):
            raise ValueError
        if not 1000 <= value <= 10_000_000:
            raise ValueError
    except (ValueError, AttributeError):
        raise ValueError("Giá phải là số nguyên từ 1.000 đến 10.000.000")
    prices.append(value)
    return len(prices)


def recent_average(prices, k):
    """Trả về (list k giá gần nhất, trung bình làm tròn xuống); rỗng trả ([], None)."""
    if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
        raise ValueError("Số phiên phải là số nguyên dương")
    if not prices:
        return [], None
    recent = prices[-k:]
    return recent, sum(recent) // len(recent)


def best_trade(prices):
    """Tìm lãi tối đa trong một lượt, O(1) bộ nhớ phụ; phiên đánh số từ 1."""
    if len(prices) < 2:
        return None

    # Khởi tạo mức giá thấp nhất bằng phiên đầu; luôn bán ở phiên sau phiên mua.
    min_price = prices[0]
    min_index = 0
    best_profit = 0
    best_buy = best_sell = None

    for sell_index in range(1, len(prices)):
        profit = prices[sell_index] - min_price

        # Chỉ cập nhật khi lãi lớn hơn: giữ lần bán sớm nhất nếu hòa.
        if profit > best_profit:
            best_profit = profit
            best_buy = min_index
            best_sell = sell_index

        # Chỉ thay mức thấp nhất khi nhỏ hơn: giữ phiên mua sớm nhất nếu hòa.
        if prices[sell_index] < min_price:
            min_price = prices[sell_index]
            min_index = sell_index

    if best_profit <= 0:
        return None
    return best_buy + 1, best_sell + 1, best_profit


def benchmark(sizes, number=5):
    """Đo best_trade (ms/lần) và sys.getsizeof(list giá), trả list (n, ms, byte)."""
    rows = []
    for n in sizes:
        prices = make_big_prices(n)
        elapsed = timeit.timeit(lambda: best_trade(prices), number=number)
        milliseconds = elapsed * 1000 / number
        rows.append((n, milliseconds, sys.getsizeof(prices)))
    return rows
