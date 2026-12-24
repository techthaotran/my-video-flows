# Nhật ký thay đổi cấu hình Shopee Ads (`thaongoc.aobaba`)

*Ghi nhận mọi thay đổi về ngân sách, ROAS mục tiêu, thêm/gỡ sản phẩm và bật/tắt chiến dịch để đối chiếu kết quả sau 1 giờ và sau 3 - 7 ngày.*

| Ngày | Giờ | Chiến dịch | Thay đổi đã thực hiện | Lý do / Chẩn đoán | Mốc đánh giá |
|---|---|---|---|---|---|
| `2026-12-23` | `16:34` | `CD: Áo lẻ 1` | Hạ 1 biến ROAS `20.0 -> 18.0` (giữ `150k`) | Trường hợp 2 (CPC 1h đắt `~670đ`, lượt xem ít) | Đã đánh giá 21:01: CPC hạ còn `~98đ - 365đ`, click ngày `+69,4%`, ROAS ngày `22,43` (tốt) |
| `2026-12-23` | `16:34` | `CD: Bộ 1` | Hạ 1 biến ROAS `20.0 -> 18.0` (giữ `100k`) | Trường hợp 2 (CPC 1h `663đ`, lượt xem ít `+50`) | 18:00 CPC tụt mạnh còn `191đ` nhưng lượt xem vẫn ít -> chuyển sang Trường hợp 1 |
| `2026-12-23` | `~19:00` | `CD: Bộ 1` | Tăng 1 biến Ngân sách `100k -> 150k` (giữ ROAS `18.0`) | Trường hợp 1 lúc 18:00 (CPC rẻ `191đ`, lượt xem ít `+50`) | 21:01: Lượt xem bật mạnh vượt hôm qua `+6,7%`, chờ đo tiếp click/đơn ngày 24/12 |
| `2026-12-23` | `~21:44` | `GMS (cấp độ Shop)` (`202498567`) | **TẮT / Kết thúc** | 10 SP bị khóa ở ROAS `22` chỉ tiêu `393đ/ngày`, 0 đơn, 7N ROAS `5,43`; tắt để tách mã ngon ra chạy riêng không trùng lặp | Theo dõi từ 24/12 |
| `2026-12-23` | `~21:44` | `CD: Bộ 2` (`208194525`) | Gỡ `A008 Bộ` & `A005 Bộ`, giữ độc quyền `A004 Bộ` (`150k`, ROAS `16.0`) | `A004 Bộ` chiếm `99,8%` chi phí (`27.675đ`), 6 đơn ROAS `16,52`, làm 2 mã kia bị bỏ đói (`24đ - 35đ`) | 27/12/2026 |
| `2026-12-23` | `~21:44` | `CD: SET Bộ 3` (`208400323`) | **Tạo mới:** `A008 Bộ` + `A005 Bộ` · `100k` · ROAS `18.0` · Tắt Đẩy nhanh | Giải phóng 2 mã Set Bộ mạnh khỏi `CD: Bộ 2` để tăng nguồn đơn mới; **Hợp lệ Hỗ trợ Kinh phí** | 25/12 (48h) & 27/12/2026 |
| `2026-12-23` | `~21:44` | `CD: A006 + Quần` (`208415402`) | **Tạo mới:** `A006 Áo lẻ` + `Quần ống rộng` · `100k` · ROAS `18.0` · Tắt Đẩy nhanh | Giải phóng 2 mã giá `150k - 170k` đang bị đóng băng ở GMS (`96đ - 136đ`); **Hợp lệ Hỗ trợ Kinh phí** | 25/12 (48h) & 27/12/2026 |

| `2026-12-24` | `~07:10` | `GMS (cấp độ Shop)` (`202498567`) | **TẮT / Kết thúc hẳn** | Tự bật lại lúc `00:00 24/12` (Ngân sách Không giới hạn, ROAS `6.9`), đốt `946đ` (riêng `A001` ngừng bán `933đ`/1 click) và đè trùng `A006` + `Quần` | Đã xác nhận `ended` lúc `09:01`, không phát sinh thêm chi phí |
| `2026-12-24` | `10:43` | `CD: Áo lẻ 1` (`208072841`) | Tăng 1 biến Ngân sách `150k -> 250k` (giữ ROAS `18.0`, Tắt Đẩy nhanh) | Trường hợp 1 lúc `10:35` (CPC rất rẻ `32đ`, kỳ `62đ`, lượt xem ít-TB `62/h`) | Đo sau 1 giờ lúc `12:00` |
| `2026-12-24` | `10:43` | `CD: Bộ 2` (`208194525`) | Tăng 1 biến Ngân sách `150k -> 250k` (giữ ROAS `16.0`, Tắt Đẩy nhanh) | Trường hợp 1 lúc `10:35` (CPC siêu rẻ `57đ`, CTR `4,00%`, lượt xem rất ít `31/h`) | Đo sau 1 giờ lúc `12:00` (chặn hạ về `150k` nếu CPC > `1.000đ` mà ít xem / 0 đơn) |
| `2026-12-24` | `12:28` | `CD: Áo lẻ 1` (`208072841`) | Hạ 1 biến ROAS `18.0 -> 16.0` (giữ `250k`, Tắt Đẩy nhanh) | Sau >1h nâng `250k` vẫn tiêu cực chậm (`+21đ`, tổng `299đ`), bộ lọc `18.0` khóa quá chặt | Đo sơ bộ lúc `13:00` (32p) và chốt đủ 1 giờ lúc `14:00` |
