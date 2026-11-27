---
name: quay-video-ban-hang
description: Lên kịch bản quay video ngắn bán hàng (TikTok, Reels, Shorts) áp dụng Mô hình 6 yếu tố Tiếp thị theo bối cảnh kết hợp nguyên tắc dịch Ưu điểm thành Lợi ích, kèm hướng dẫn góc máy, bối cảnh, chuyển động và tùy chọn xuất prompt đa cảnh cho Google Flow. Kích hoạt khi người dùng muốn tạo kịch bản quay video bán hàng, lên phân cảnh quay sản phẩm, hoặc biến thông tin sản phẩm thành video chốt đơn.
---

# Quay Video Bán Hàng (Bối Cảnh + Lợi Ích)

Xây dựng kịch bản quay video ngắn 9:16 đánh thức nhu cầu qua bối cảnh thực tế và chuyển hóa thông số sản phẩm thành lợi ích rõ ràng cho khách hàng.

## Khi nào sử dụng

- Người dùng muốn lên kịch bản quay video bán hàng ngắn (TikTok, Reels, Shorts).
- Người dùng cần hướng dẫn góc máy, bối cảnh, chuyển động và lời thoại để tự quay hoặc dựng video AI.
- Người dùng muốn áp dụng tư duy tiếp thị theo bối cảnh và bán lợi ích cho sản phẩm cụ thể.

## Quy trình thực hiện

### Bước 1: Thu thập thông tin đầu vào
Nếu người dùng chỉ nêu tên sản phẩm chung chung, hỏi nhanh tối đa 2-3 ý: sản phẩm và 2-3 ưu điểm nổi bật, nhóm khách hàng mục tiêu, và hình thức thực hiện (tự quay bằng điện thoại hay tạo video AI trên Google Flow). Nếu đã đủ thông tin, thực hiện thẳng Bước 2.

### Bước 2: Xây dựng Bối cảnh (Mô hình 6 yếu tố)
Chốt nhanh 6 yếu tố để đánh thức nhu cầu có sẵn:

1. **Đúng khách là ai:** Chân dung, lối sống và nỗi khổ thật sự của nhóm khách mục tiêu.
2. **Đúng lúc nào:** Khoảnh khắc thường ngày dễ nảy sinh nhu cầu nhất.
3. **Ngòi nổ:** Sự việc cụ thể vừa xảy ra khiến khách bắt đầu lo và muốn giải quyết ngay.
4. **Khách muốn gì:** Mong muốn thật sự bên trong, không dừng ở nhu cầu bề mặt.
5. **Khách lo gì:** Băn khoăn, do dự đang cản trở việc đặt hàng.
6. **Cách giúp họ:** Khớp giải pháp sản phẩm vào đúng nỗi khổ và nỗi lo đó.

### Bước 3: Dịch Ưu điểm thành Lợi ích
Chuyển từng thông số/ưu điểm của sản phẩm sang kết quả thực tế khách nhận được (giấu ưu điểm vào bên trong lợi ích).

- Ví dụ cấu trúc: Thay vì nói "[Thông số/Ưu điểm]", hãy thể hiện bằng "[Tình huống thực tế + Kết quả khách cảm nhận được]".

### Bước 4: Thiết lập Thông số Quay (Đồng nhất hình ảnh)
Khai báo ngắn gọn 3 biến cố định để giữ đồng nhất xuyên suốt video:

- **[Character]:** Người quay/người mẫu (phong thái, trang phục, biểu cảm).
- **[Background]:** Không gian quay thực tế khớp với bối cảnh sống của khách và ánh sáng phù hợp.
- **[Product / Outfit]:** Sản phẩm chính và cách tương tác trực tiếp trên khung hình.

### Bước 5: Phân cảnh quay chi tiết (9:16, 20-45 giây)
Chia thành 4 cảnh rõ ràng, mỗi cảnh ghi đủ: **Thời lượng**, **Góc máy & Chuyển động**, **Hành động minh họa lợi ích**, và **Lời thoại (Voice-over)**:

1. **Cảnh 1 - Hook Ngòi nổ (3-5 giây):** Cận cảnh hoặc POV trực diện vào tình huống gây khó chịu/lo lắng để giữ chân người xem.
2. **Cảnh 2 - Nỗi khổ & Mong muốn (5-10 giây):** Trung cảnh thể hiện cảm xúc thật và điều khách đang mong mỏi.
3. **Cảnh 3 - Giải pháp qua Lợi ích & Xóa nỗi lo (10-20 giây):** Toàn cảnh/trung cận thao tác dùng sản phẩm thực tế, chứng minh trực quan lợi ích và xử lý thẳng điểm khách hay do dự.
4. **Cảnh 4 - Kết & CTA tự nhiên (3-5 giây):** Tạo dáng/cận cảnh kết quả hài lòng và lời kêu gọi hành động nhẹ nhàng.

### Bước 6: Xuất Prompt Google Flow (Chỉ khi người dùng chọn làm video AI)
Chuyển 4 phân cảnh ở Bước 5 thành 4 Node prompt tiếng Anh chuẩn tỷ lệ 9:16, gắn biến `[Character]`, `[Background]`, `[Product/Outfit]` để giữ đồng nhất nhân vật và không gian.

## Lưu ý tránh lỗi

- Không mở đầu bằng lời giới thiệu sản phẩm hay liệt kê thông số kỹ thuật.
- Luôn thể hiện lợi ích bằng hành động/hình ảnh nhìn thấy được, không chỉ đọc lời thoại.
- Giữ lời thoại ngắn gọn, tự nhiên như đang nói chuyện với đúng một người khách.