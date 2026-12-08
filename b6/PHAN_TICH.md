# PHAN_TICH.md — SSI Price Lab CLI

## 1. Phân tích chức năng, Input/Output và bẫy dữ liệu

| Chức năng | Input | Output / xử lý |
|---|---|---|
| 1. Thêm giá | List `prices`, chuỗi giá nhập | Nếu là số nguyên trong `[1.000, 10.000.000]`, thêm vào cuối list và trả số phiên mới. Sai dữ liệu: `ValueError("Giá phải là số nguyên từ 1.000 đến 10.000.000")`. |
| 2. Xem k phiên | List `prices`, số nguyên dương `k` | Trả `(list k giá cuối theo thứ tự cũ → mới, trung bình nguyên làm tròn xuống)`. Nếu `k > len(prices)`, lấy toàn bộ. Nếu list rỗng, trả `([], None)`. |
| 3. Mua/bán tốt nhất | List giá theo thứ tự phiên | Trả `(phiên_mua, phiên_bán, lãi)` hoặc `None` nếu không có lãi. Chỉ bán ở phiên sau phiên mua. Hòa lãi: ưu tiên phiên bán sớm, rồi phiên mua sớm. |
| 4. Đo hiệu năng | Dãy kích thước `sizes`, số lần lặp `number` | Trả list `(n, milliseconds_per_call, sys.getsizeof(prices))`. Dữ liệu giả lập bằng `make_big_prices`. |
| 5. Thoát | Lựa chọn menu `5` | In lời nhắc bài học, kết thúc vòng lặp. |

### Các trường hợp biên

- **Giá nhập sai:** chuỗi rỗng, chữ, số thập phân, số âm, nhỏ hơn 1.000 hoặc lớn hơn 10.000.000 đều báo `Giá phải là số nguyên từ 1.000 đến 10.000.000`; không thêm dữ liệu.
- **k sai:** `0`, số âm, chữ hoặc số thập phân đều báo `Số phiên phải là số nguyên dương`.
- **k lớn hơn số phiên:** trả toàn bộ danh sách hiện có, trung bình tính trên số phần tử thực tế.
- **Danh sách rỗng / một phiên:** `best_trade` trả `None`, không có cặp mua-bán hợp lệ.
- **Giá giảm dần:** không được bán ở phiên trước; không có lãi thì trả `None`.
- **Nhiều cặp cùng lãi:** cập nhật kết quả chỉ khi lãi *lớn hơn* lãi tốt nhất; do duyệt phiên bán tăng dần nên giữ phiên bán sớm. Giá thấp nhất cũng chỉ cập nhật khi *nhỏ hơn*, nên giữ phiên mua sớm nhất nếu giá thấp nhất trùng nhau.
- **Menu sai:** in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi quay lại menu, không kết thúc chương trình.

## 2. Luồng xử lý / mã giả

### `add_price(prices, text)`
1. Bỏ khoảng trắng đầu/cuối và chuyển chuỗi thành số nguyên.
2. Kiểm tra đầu vào là biểu diễn số nguyên và nằm trong khoảng 1.000–10.000.000.
3. Nếu sai, phát sinh `ValueError` với đúng thông báo.
4. Nếu đúng, append giá vào cuối list; trả `len(prices)`.

### `recent_average(prices, k)`
1. Kiểm tra `k` là số nguyên dương.
2. Nếu `prices` rỗng, trả `([], None)`.
3. Lấy lát cắt `prices[-k:]`, tính `sum(recent) // len(recent)`.
4. Trả list giá gần nhất và trung bình làm tròn xuống.

### `best_trade(prices)` — một lượt, bộ nhớ phụ O(1)
```text
nếu có ít hơn 2 phiên: trả None
min_price = giá phiên đầu
min_index = chỉ số phiên đầu
best_profit = 0
best_buy = best_sell = chưa có

duyệt sell_index từ 1 đến n-1:
    profit = prices[sell_index] - min_price
    nếu profit > best_profit:
        lưu profit, min_index và sell_index thành kết quả tốt nhất
    nếu giá phiên hiện tại < min_price:
        cập nhật min_price và min_index

nếu best_profit <= 0: trả None
trả (best_buy + 1, best_sell + 1, best_profit)
```

Việc tính lãi trước rồi mới cập nhật giá thấp nhất bảo đảm phiên bán luôn sau phiên mua. Điều kiện `>` thay vì `>=` xử lý quy tắc hòa lãi. Điều kiện cập nhật giá thấp nhất `<` thay vì `<=` giữ phiên mua sớm nhất.

### `benchmark(sizes, number)`
Với từng `n`: tạo list giá giả lập, dùng `timeit.timeit` đo `best_trade` lặp `number` lần, chia tổng thời gian cho `number` và đổi sang mili giây; đồng thời lấy `sys.getsizeof(prices)`.

### Vòng lặp CLI
1. Khởi tạo `prices = make_prices()`.
2. In menu, đọc lựa chọn.
3. Gọi đúng hàm nghiệp vụ theo lựa chọn; bắt `ValueError` và in `Lỗi: ...`.
4. Lựa chọn không hợp lệ thì thông báo và lặp lại.
5. Chỉ lựa chọn `5` mới kết thúc.

## 3. Chạy tay `best_trade` trên 10 phiên mẫu

Dữ liệu: `[97500, 98200, 96800, 95400, 99100, 101300, 100200, 102800, 101900, 103500]` (đồng). `min trước` là giá thấp nhất ở các phiên *trước phiên đang xét*; lãi ứng viên = giá hiện tại trừ `min trước`. Sau khi xét ứng viên mới cập nhật mức thấp nhất.

| Phiên | Giá đóng cửa | Min trước phiên | Lãi ứng viên (đồng) | Lãi tốt nhất sau phiên |
|---:|---:|---:|---:|---|
| 1 | 97.500 | — | — | chưa có |\n| 2 | 98.200 | 97.500 | 700 | 1→2: 700 |\n| 3 | 96.800 | 97.500 | -700 | 1→2: 700 |\n| 4 | 95.400 | 96.800 | -1.400 | 1→2: 700 |\n| 5 | 99.100 | 95.400 | 3.700 | 4→5: 3.700 |\n| 6 | 101.300 | 95.400 | 5.900 | 4→6: 5.900 |\n| 7 | 100.200 | 95.400 | 4.800 | 4→6: 5.900 |\n| 8 | 102.800 | 95.400 | 7.400 | 4→8: 7.400 |\n| 9 | 101.900 | 95.400 | 6.500 | 4→8: 7.400 |\n| 10 | 103.500 | 95.400 | 8.100 | 4→10: 8.100 |\n
Kết quả cuối: **mua phiên 4, bán phiên 10, lãi 8.100đ/cổ phiếu**.

## 4. So sánh thuật toán thử mọi cặp và một lượt

| Cách làm | Số phép so sánh / bước | Độ phức tạp thời gian | Bộ nhớ phụ |
|---|---:|---:|---:|
| Thử mọi cặp mua–bán hợp lệ | `n(n-1)/2` cặp | `O(n²)` | `O(1)` nếu chỉ lưu kết quả tốt nhất |
| Một lượt giữ giá thấp nhất | khoảng `n-1` lượt, mỗi lượt vài phép so sánh | `O(n)` | `O(1)` |

Với `n = 500.000`, cách thử mọi cặp cần `500.000 × 499.999 / 2 = 124.999.750.000` cặp. Nếu giả sử vòng lặp Python xử lý khoảng 10 triệu cặp/giây, thời gian xấp xỉ **12.500 giây, tức khoảng 3,5 giờ** (ước tính minh họa; tốc độ thực tế tùy máy). Cách một lượt chỉ xử lý 499.999 phiên bán; bài kiểm tra trên máy hiện tại hoàn thành dưới giới hạn 1 giây.

## 5. Đo hiệu năng trên máy chạy bài

Đo bằng `timeit`, `number=5`; thời gian trong bảng là trung bình mỗi lần gọi. Kết quả đo được trong phiên chạy hiện tại:

| n | `best_trade` (ms) | Tăng thời gian | `getsizeof` list giá (byte) | Tăng kích thước |
|---:|---:|---:|---:|---:|
| 50,000 | 3.42 | — | 444376 | — |
| 100,000 | 6.20 | x1.82 | 800984 | x1.80 |
| 200,000 | 12.75 | x2.06 | 1624056 | x2.03 |

Thời gian tăng gần tuyến tính khi `n` tăng gấp đôi, phù hợp với `O(n)`. Kích thước list cũng tăng xấp xỉ gấp đôi, nhưng không nhất thiết đúng chính xác do cơ chế cấp phát dư dung lượng của list Python.

**`sys.getsizeof(prices)` chỉ đo phần đối tượng list và vùng chứa các tham chiếu (con trỏ) tới phần tử; không cộng kích thước các đối tượng số nguyên được tham chiếu bên trong.** Muốn ước lượng tổng bộ nhớ cần cộng thêm kích thước từng đối tượng phần tử (và lưu ý các đối tượng có thể được chia sẻ).

## 6. Kiểm tra

Chạy trong thư mục có đủ `gia_co_phieu.py`, `main.py`, `kiem_tra.py`:

```bash
python kiem_tra.py
```

Bộ kiểm tra đi kèm đạt **7/7 mục**, bao gồm 500.000 phiên trong 1 giây và chạy CLI với các dữ liệu nhập sai.
