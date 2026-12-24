# Chẩn đoán quảng cáo Shopee GMV Max theo giờ (qua trình duyệt)

Tài liệu chuẩn hoá quy trình kiểm tra trực tiếp Shopee Ads bằng trình duyệt (`browser` subagent / `/browser`) mỗi 1 giờ để chẩn đoán có cơ sở và đề xuất hướng xử lý, không chỉnh theo cảm tính.

## 1. Nguyên lý cốt lõi

Shopee không hiển thị sản phẩm giống nhau cho mọi người mà cá nhân hoá theo tệp khách mà sàn đánh giá có khả năng mua (theo tầm giá, thói quen mua chính hãng hay hàng rẻ...).
Vì vậy:
- Tăng ngân sách hay hạ ROAS mục tiêu chưa chắc giúp hiển thị nhiều hơn nếu khung giờ/hôm đó có ít khách phù hợp.
- Mỗi ngày, từng khung giờ, tệp khách tìm sản phẩm lại khác nhau.

Phân biệt đúng 2 nút điều chỉnh của **GMV Max**:
- **ROAS mục tiêu = bộ lọc tệp khách.** Đặt càng cao, Shopee càng chỉ tìm khách có khả năng mua tốt (tệp hẹp hơn). Đặt càng thấp, Shopee mở rộng sang cả khách có khả năng mua thấp hơn.
- **Ngân sách = sức tranh giành hiển thị** trong cùng nhóm khách đã lọc. Ngân sách lớn hơn giúp giành được nhiều hiển thị tốt hơn; ngân sách nhỏ hơn dễ thua các shop cạnh tranh.

---

## 2. Quy trình kiểm tra 4 bước mỗi 1 giờ qua trình duyệt

Khi chạy phiên kiểm tra (thủ công hoặc theo lịch 1 giờ/lần):

### Bước 1: Đọc số liệu trực tiếp trên Shopee Seller Center

Dùng `browser` subagent mở trang **Quảng cáo Shopee / Dịch vụ Hiển thị Shopee** (nếu chưa đăng nhập, dừng lại nhờ người dùng đăng nhập trong tab đó rồi tiếp tục).
Lọc dữ liệu **Hôm nay** (và/hoặc xem biểu đồ/số liệu chênh lệch **1 giờ gần nhất** so với lần ghi trước trong `shopee-ads/nhat-ky-theo-gio.csv`).

Thu thập cho từng chiến dịch đang chạy:
- **Số dư ví quảng cáo hiện tại** so với tổng ngân sách ngày của toàn bộ chiến dịch đang bật (cảnh báo nạp tiền sớm nếu số dư quá mỏng dễ khiến Shopee bóp phân phối)
- Tên chiến dịch (đúng chữ trên giao diện), trạng thái, trạng thái **Hỗ trợ Kinh phí Hiệu suất** (Hợp lệ / Ngưng xét duyệt)
- **CPC (giá mỗi lượt bấm)** trong 1 giờ vừa qua (hoặc tính từ `delta_chi_phi / delta_click` giữa 2 lần kiểm tra cách nhau 1 giờ)
- **Lượt xem (hiển thị)** trong 1 giờ vừa qua (`delta_luot_xem`)
- Click, chi phí, lượt thêm vào giỏ hàng (ATC), số đơn (nếu có)
- **Ngân sách ngày** và **ROAS mục tiêu** đang cài
- *(Khi chẩn đoán sâu để tìm nguyên nhân không ra đơn hoặc muốn tăng đơn giữ ROAS)*: mở trang chi tiết từng chiến dịch ở **cả 2 khung "Hôm nay" và "7 ngày qua"** để xem phân bổ chi phí, ATC và trạng thái thực tế (`Đang chạy` vs `Đã xóa`) của từng sản phẩm bên trong.

Đối chiếu với mốc nền:
- Mốc so sánh là **cùng khung giờ** của những **ngày thường bán tốt trong 30 ngày gần nhất** (loại trừ các ngày sale lớn như ngày đôi, giữa tháng, lương về vì số liệu cao bất thường). Ví dụ: kiểm tra lúc 08:00 thì so với khung 07:00-08:00 ngày thường bán tốt, không so với buổi tối.
- Nếu `shopee-ads/nhat-ky-theo-gio.csv` chưa đủ lịch sử để có mốc cùng khung giờ, ghi nhận phiên này làm dữ liệu nền, đối chiếu tạm với mức CPC/lượt xem mục tiêu trong `shopee-ads/theo-doi-chien-dich.md` (nếu có) và báo rõ cho người dùng là đang thu thập mốc nền.

**Bắt buộc chốt câu trạng thái cho từng chiến dịch trước khi đề xuất:**
> "Hiện tại giá mỗi lượt bấm (CPC) đang [cao / thấp / bình thường], lượt xem đang [nhiều / ít / bình thường] so với cùng khung giờ lúc bán tốt."

Chỉ khi trả lời được câu này mới đưa ra đề xuất chỉnh.

### Bước 2: Kiểm tra cài đặt trước khi chẩn đoán thị trường

So sánh **ngân sách** và **ROAS mục tiêu** hiện tại trên giao diện với mức lúc bán tốt (hoặc cấu trúc chuẩn trong `shopee-ads/theo-doi-chien-dich.md`):
- Nếu hôm nay vừa có thay đổi cài đặt (ví dụ hạ ngân sách từ 500k xuống 300k làm giảm hiển thị): nguyên nhân có thể do chính thay đổi đó -> **đề xuất đưa về mức cũ trước, không chỉnh thêm biến nào khác.**
- Nếu cài đặt giữ nguyên mà kết quả đổi -> chuyển sang Bước 3.

### Bước 3: Bắt bệnh theo ma trận CPC & Lượt xem

| Trạng thái (so cùng khung giờ ngày thường bán tốt) | Nguyên nhân khả dĩ | Hướng giải quyết đề xuất | Điểm cần chấp nhận / Lưu ý |
|---|---|---|---|
| **Trường hợp 1: CPC rẻ + Lượt xem ít** | Ngân sách chưa đủ sức tranh giành nhóm khách tốt; ads chỉ nhặt được hiển thị rẻ, ít khả năng ra đơn. | **Tăng ngân sách**, giữ nguyên ROAS mục tiêu để không đổi tệp khách. | Chi phí ads có thể tăng lên, nhưng giữ được tệp khách có khả năng mua tốt. |
| **Trường hợp 2: CPC đắt + Lượt xem ít** | Vẫn giành được tệp khách tốt nhưng khung giờ/hôm nay số khách tốt đang ít -> tăng ngân sách ít tác dụng. | **Hạ ROAS mục tiêu**, giữ nguyên ngân sách để Shopee mở rộng tệp khách. | Chất lượng khách có thể giảm nhẹ, bù lại có thêm hiển thị. **Không hạ dưới ROAS hoà vốn** hoặc sàn an toàn ghi trong `shopee-ads/theo-doi-chien-dich.md`. |
| **CPC bình thường/cao + Lượt xem ổn/nhiều** | Đang phân phối đúng tệp tốt. | **Giữ nguyên**, không chỉnh cảm tính (không vội hạ ROAS để bán thêm). | Theo dõi tiếp sau 1 giờ. |
| **CPC rẻ + Lượt xem nhiều** | Có thể đang mở rộng tệp rộng. | **Giữ nguyên** nếu vẫn ra đơn/ROAS ổn; nếu click nhiều nhưng không ra đơn kéo dài nhiều giờ mới cân nhắc tăng nhẹ ROAS mục tiêu. | Kiểm tra thêm số đơn/tỉ lệ chuyển đổi trước khi kết luận. |

### Bước 4: Quy tắc chỉnh 1 biến & kiểm tra lại sau 1 giờ

1. **Chỉ đề xuất, không tự ý bấm sửa trên Seller Center** trừ khi người dùng xác nhận rõ ràng.
2. **Mỗi lần chỉ chỉnh 1 biến:** hoặc **Ngân sách**, hoặc **ROAS mục tiêu** - tuyệt đối không chỉnh cả hai cùng lúc, để sau 1 giờ biết chắc kết quả thay đổi do biến nào tạo ra.
3. **Đo lại sau đúng 1 giờ:**
   - So sánh CPC và Lượt xem 1 giờ sau khi chỉnh với 1 giờ trước khi chỉnh.
   - Ví dụ: ban đầu CPC rẻ + Lượt xem ít -> tăng ngân sách -> sau 1 giờ thấy **CPC tăng lên nhưng Lượt xem vẫn ít**. Điều này cho thấy đã giành được khách tốt hơn nhưng số khách tốt hôm nay đang ít -> giả thuyết ban đầu chưa đúng, bước tiếp theo mới cân nhắc hạ ROAS mục tiêu.
4. **Ghi nhật ký bắt buộc** vào `shopee-ads/nhat-ky-theo-gio.csv` sau mỗi lần kiểm tra.

---

## 3. Nhật ký theo giờ (`shopee-ads/nhat-ky-theo-gio.csv`)

Cấu trúc cột:
```csv
ngay,gio_kiem_tra,chien_dich,cpc,luot_xem,click,chi_phi,don,ngan_sach,roas_muc_tieu,trang_thai_so_moc,de_xuat_hoac_da_chinh,ket_qua_sau_1h
```

- `cpc`, `luot_xem`, `click`, `chi_phi`, `don`: ưu tiên ghi số liệu **trong 1 giờ vừa qua** (nếu trang chỉ hiện luỹ kế trong ngày, ghi rõ trong ghi chú hoặc tự trừ đi dòng giờ liền trước của cùng ngày để ra số 1 giờ).
- `ket_qua_sau_1h`: điền cập nhật vào dòng của lần chỉnh trước khi đến phiên kiểm tra 1 giờ sau đó.
- Ô chưa có số liệu thì để trống, không tự ước đoán.

## 4. Chế độ kiểm tra định kỳ mỗi 1 giờ

Khi người dùng yêu cầu chạy kiểm tra định kỳ mỗi 1 giờ:
- Dùng công cụ `schedule` (hoặc hướng dẫn người dùng dùng `/schedule` với chu kỳ 1 giờ, ví dụ cron `0 * * * *` trong khung giờ hoạt động của shop).
- Mỗi lượt chạy tự động thực hiện:
  1. Gọi `browser` subagent mở/làm mới tab quản lý Shopee Ads và đọc số liệu các chiến dịch đang bật.
  2. Tính chênh lệch 1 giờ gần nhất so với dòng trước trong `shopee-ads/nhat-ky-theo-gio.csv` và so với mốc cùng khung giờ.
  3. Cập nhật `ket_qua_sau_1h` cho lần chỉnh trước (nếu có) và thêm dòng mới vào `shopee-ads/nhat-ky-theo-gio.csv`.
  4. Báo cáo ngắn gọn cho người dùng theo bảng: Chiến dịch | CPC (1h) | Lượt xem (1h) | So mốc cùng giờ | Cài đặt hiện tại | Đề xuất hành động (chỉ 1 biến hoặc Giữ nguyên).
- Nếu tab Shopee yêu cầu đăng nhập lại hoặc có CAPTCHA, dừng ngay và báo người dùng xử lý trên trình duyệt.
