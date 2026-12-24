# Checklist soi Shopee & Mẫu báo cáo nghiên cứu đối thủ

Tài liệu tham khảo cho skill `shopee-nghien-cuu-doi-thu-toi-uu`. Dùng làm chuẩn thu thập dữ liệu qua `/browser` và khung lưu báo cáo vào `shopee-research/<ma-sp-hoac-slug>-<YYYY-MM-DD>.md`.

---

## 1. Checklist thu thập dữ liệu trên trang sản phẩm (PDP)

Áp dụng cho cả **Sản phẩm hiện tại của shop** và **từng đối thủ (3-5 shop)**:

- **Định danh:** Tên shop (Mall / Yêu thích / Thường), link sản phẩm, ngày giờ thu thập.
- **Tiêu đề:** Nguyên văn tiêu đề, độ dài ký tự, 60 ký tự đầu.
- **Giá & Phân loại:**
  - Giá gốc (gạch ngang) và giá bán thực tế sau giảm (% giảm).
  - Số lượng phân loại (màu, size, áo lẻ vs bộ).
  - Có phân loại "giá mồi" (rẻ hơn hẳn để kéo click trên SERP) không?
  - Có size/màu chủ lực nào đang `Hết hàng` không?
- **Khuyến mãi & Kéo AOV:**
  - Voucher shop (mức giảm / đơn tối thiểu).
  - Combo khuyến mãi (mua 2 giảm %, mua 3 giảm ...).
  - Mua kèm Deal sốc / Quà tặng kèm.
  - Flash Sale của Shop (nếu đang chạy).
- **Hình ảnh & Video (CTR & CR):**
  - Tỉ lệ ảnh bìa (`1:1` hay `3:4`).
  - Phong cách ảnh bìa: nền màu gì, chụp dáng nào, đơn mẫu hay ghép 2 màu, có chữ/khung/logo không, có bị nhãn Shopee che mất thông tin quan trọng không.
  - Tổng số ảnh, có ảnh cận chất liệu vải / ảnh bảng size / ảnh so sánh / ảnh feedback thật không.
  - Có video sản phẩm không (thời lượng, quay mẫu mặc hay quay cận vải).
- **Mô tả & Vận chuyển:**
  - Danh mục sản phẩm.
  - Cấu trúc mô tả: có rõ chất liệu, bảng size theo cân nặng/số đo, lưu ý sản phẩm (vd: áo lẻ không kèm quần), chính sách đổi size/đổi trả không.
  - Thời gian chuẩn bị hàng: sẵn hàng hay `Hàng đặt trước` (Pre-order).
- **Tín hiệu tin cậy:**
  - Số lượt đã bán (tổng & 30 ngày nếu hiển thị).
  - Điểm đánh giá sao, tổng số đánh giá, số đánh giá có hình ảnh/video.

---

## 2. Checklist khai thác Đánh giá đối thủ (Voice of Customer)

Khi mở mục Đánh giá của từng đối thủ trên trình duyệt:

1. **Lọc "Có hình ảnh / video" hoặc "5 sao":**
   - Ghi lại 3-5 lý do khách hài lòng nhất (đây là tiêu chuẩn tối thiểu thị trường kỳ vọng).
   - Quan sát ảnh khách chụp thật: sản phẩm ngoài đời trông thế nào so với ảnh bìa của đối thủ?
2. **Lọc "1 sao", "2 sao", "3 sao":**
   - Gom nhóm các phàn nàn lặp lại (>= 2 lần trở lên):
     - **Chất liệu:** nóng, mỏng/lộ, xù lông, nhăn, khác mô tả.
     - **Form & Size:** chật ngực/vai/bắp tay, ngắn/dài quá, bảng size tư vấn sai.
     - **Màu sắc & Hình ảnh:** màu ngoài tối/lệch hơn ảnh chụp.
     - **Hoàn thiện:** chỉ thừa, bung nút, thiếu nút, đường may lệch.
     - **Hiểu nhầm sản phẩm:** tưởng nguyên bộ nhưng chỉ giao áo lẻ, tưởng có túi/khóa kéo nhưng không có.
     - **Vận hành:** giao chậm, giao nhầm màu/size, đóng gói sơ sài, shop trả lời chậm.
3. **Chuyển hóa thành hành động cho shop mình:**
   - Mỗi nỗi đau lặp lại -> 1 giải pháp cụ thể (ghi rõ lên ảnh phụ, sửa bảng size, quay video cận vải, thêm ghi chú rõ trong 60 ký tự đầu / đầu mô tả).

---

## 3. Mẫu báo cáo lưu vào `shopee-research/<ma-sp>-<YYYY-MM-DD>.md`

```markdown
# Nghiên cứu đối thủ & Tối ưu sản phẩm: <Tên sản phẩm / Mã SP>

- **Ngày phân tích:** YYYY-MM-DD
- **Sản phẩm của shop:** <Link Shopee>
- **Từ khóa chính đã quét:** `<từ khóa 1>`, `<từ khóa 2>`
- **Số liệu hiện tại (nếu có từ Seller Center):** Lượt truy cập: ... | CTR: ... | CR: ... | Đơn 7/30 ngày: ...

---

## 1. Tóm tắt chẩn đoán phễu
- **Nút thắt số 1:** ...
- **Nút thắt số 2:** ...
- **Cơ hội lớn nhất để vượt đối thủ:** ...

---

## 2. Phân tích SERP & Gợi ý tìm kiếm Shopee
- **Auto-suggest thực tế từ Shopee:** ...
- **Mặt bằng trang 1 (Liên quan / Bán chạy):**
  - Khoảng giá phổ biến: ...
  - Phong cách ảnh bìa đang thắng trên SERP: ...
  - Vị trí hiện tại của sản phẩm shop: ...

---

## 3. Bảng so sánh: Shop mình vs Top đối thủ

| Tiêu chí | Shop mình | Đối thủ 1 (<Tên>) | Đối thủ 2 (<Tên>) | Đối thủ 3 (<Tên>) |
|---|---|---|---|---|
| Link / Loại shop | | | | |
| Giá bán thực tế (% giảm) | | | | |
| Lượt bán / Điểm sao | | | | |
| Tỉ lệ & kiểu ảnh bìa | | | | |
| Số ảnh / Có video? | | | | |
| Tiêu đề (số ký tự) | | | | |
| Phân loại (Màu/Size/Bộ) | | | | |
| Voucher / Combo / Deal sốc | | | | |
| Điểm mạnh nổi bật | | | | |
| Điểm yếu từ review 1-3 sao | | | | |

---

## 4. Khai thác đánh giá đối thủ (Voice of Customer)
- **Khách khen nhiều nhất (cần giữ/đạt chuẩn):**
  - ...
- **Khách chê nhiều nhất (điểm yếu đối thủ -> biến thành USP của mình):**
  - ...

---

## 5. Đề xuất tối ưu chi tiết

### 5.1. Bộ từ khóa bổ sung & Tiêu đề đề xuất
- **Từ khóa đối thủ đang dùng nhưng shop thiếu:** ...
- **Phương án 1 (<X> ký tự):**
  ```text
  ...
  ```
  - 60 ký tự đầu: `...`
- **Phương án 2 (<X> ký tự):**
  ```text
  ...
  ```
  - 60 ký tự đầu: `...`

### 5.2. Nâng cấp Ảnh bìa, Bộ ảnh & Video
- **Ảnh bìa:** ...
- **Ảnh phụ cần bổ sung/sửa:** ...
- **Video sản phẩm:** ...

### 5.3. Tối ưu Mô tả sản phẩm
- Các chỗ cần sửa/bổ sung để giải tỏa nỗi lo khách hàng: ...
- Bản mô tả đề xuất: ...

### 5.4. Giá, Phân loại & Khuyến mãi (an toàn biên lãi)
- ...

---

## 6. Lộ trình thực hiện & Đo lường sau 7-14 ngày
- **Đợt 1 (Làm ngay, ít ảnh hưởng máy học):** ...
- **Đợt 2 (Theo dõi 7 ngày sau hoặc sửa ngay nếu SP chưa có lực bán):** ...
- **Chỉ số cần so sánh lại ngày YYYY-MM-DD:** Lượt hiển thị, CTR, CR, ATC, Giá trị đơn TB.
```
