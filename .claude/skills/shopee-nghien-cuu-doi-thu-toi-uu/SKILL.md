---
name: shopee-nghien-cuu-doi-thu-toi-uu
description: Nghiên cứu đối thủ trực tiếp và tối ưu sản phẩm hiện tại trên Shopee bằng trình duyệt (/browser / browser subagent) - tự động vào shopee.vn (và Seller Center nếu cần) để soi sản phẩm hiện tại của shop, thu thập gợi ý tìm kiếm (auto-suggest), chụp và phân tích kết quả tìm kiếm (SERP), đối chiếu 3-5 đối thủ bán chạy nhất (giá, phân loại, khuyến mãi/combo, tiêu đề, ảnh bìa, video, và khai thác đánh giá 1-3 sao lẫn 5 sao của đối thủ), tìm điểm nghẽn theo phễu (Hiển thị -> CTR -> CR -> AOV), rồi đề xuất phương án tối ưu cụ thể (tiêu đề mới, nâng cấp ảnh bìa/bộ ảnh, mô tả, khuyến mãi an toàn biên lãi) và lưu báo cáo. Dùng skill này mỗi khi người dùng muốn nghiên cứu đối thủ Shopee, soi top bán chạy, so sánh sản phẩm mình với đối thủ, tối ưu sản phẩm đang đăng trên Shopee, hoặc hỏi vì sao sản phẩm ít lượt xem / ít click / khó ra đơn so với shop khác.
---

# Nghiên cứu đối thủ & Tối ưu sản phẩm Shopee (qua `/browser`)

Mục tiêu của skill: dùng trình duyệt thật (`browser` subagent / `/browser`) để **quan sát dữ liệu thực tế trên Shopee**, đối chiếu sản phẩm hiện tại của shop với **3-5 đối thủ bán chạy nhất cùng phân khúc**, chỉ ra chính xác sản phẩm đang thua ở tầng nào của phễu (**Hiển thị -> Click/CTR -> Chuyển đổi/CR -> Giá trị đơn/AOV**) và đưa ra bản tối ưu làm được ngay.

Tài liệu tham khảo kèm theo:
- `references/mau-bao-cao-va-bang-doi-chieu.md` - checklist soi trang sản phẩm (PDP), checklist khai thác đánh giá đối thủ và mẫu báo cáo chuẩn để lưu vào `shopee-research/`.

---

## Quy tắc bắt buộc khi chạy `/browser` trên Shopee

1. **Không tự vượt đăng nhập / 2FA / CAPTCHA / chống bot:**
   - Shopee thường yêu cầu đăng nhập tài khoản mua hàng hoặc hiện xác minh người thật (CAPTCHA/trượt ghép hình) khi duyệt nhiều trang tìm kiếm.
   - Nếu gặp màn hình đăng nhập hoặc CAPTCHA, **dừng ngay**, báo người dùng thao tác trực tiếp trên cửa sổ Chrome rồi dùng `send_message` gọi lại đúng `browser` subagent đó để tiếp tục (không mở subagent mới làm mất tab).
2. **Duyệt tự nhiên, không cào ồ ạt:**
   - Chỉ mở **3-5 đối thủ sát nhất** (không mở hàng chục tab cùng lúc để tránh bị Shopee khóa tạm phiên duyệt).
   - Không dùng `curl`/script scraping để lách Shopee; mọi quan sát thực hiện trực tiếp qua `browser` subagent.
3. **Chỉ đọc & đề xuất - KHÔNG tự ý sửa sản phẩm trên Seller Center:**
   - Tuyệt đối không bấm sửa tiêu đề, giá, ảnh, mô tả hay khuyến mãi trên Shopee Seller Center nếu người dùng chưa duyệt rõ ràng từng hạng mục.
4. **Không bịa số liệu:**
   - Chỉ kết luận dựa trên những gì thực sự thấy trên trình duyệt (hoặc dữ liệu người dùng cung cấp). Mục nào bị ẩn/chưa thấy (như CTR, CR trong Seller Center hoặc giá vốn) thì ghi rõ `Chưa có dữ liệu` và hỏi thêm nếu cần.
5. **Tôn trọng nguyên tắc an toàn thuật toán & biên lãi:**
   - Nếu sản phẩm đang có lực bán hoặc đang chạy GMV Max ổn định, **cảnh báo không sửa đồng loạt** (tiêu đề + ảnh bìa + giá) trong cùng 1 lần vì dễ làm tụt phân phối / reset máy học.
   - Khi đề xuất chỉnh giá hoặc khuyến mãi, ưu tiên bảo vệ biên lãi thật (tính cả phí sàn thực tế và VAT ads theo skill `phan-tich-ads-shopee-tiktok`); khi cần tăng giá/giảm khuyến mãi, ưu tiên chỉnh **% Chương trình của Shop** thay vì sửa trực tiếp giá gốc.

---

## Bước 0: Chốt đầu vào (hỏi gọn 1 lần nếu thiếu)

Trước khi mở trình duyệt, xác định nhanh:
1. **Sản phẩm hiện tại cần tối ưu:** link Shopee sản phẩm (hoặc mã SP để tra trong `social/shopee-links.csv`, hoặc dùng tab sản phẩm đang mở sẵn trên Chrome).
2. **1-3 từ khóa chính** khách hay gõ để tìm sản phẩm này (nếu người dùng chưa có, tự suy ra từ tiêu đề sản phẩm hiện tại rồi xác nhận).
3. **Mục tiêu ưu tiên hiện tại** (nếu người dùng có nói): đang thiếu hiển thị, có hiển thị nhưng ít click (CTR thấp), có click nhưng không ra đơn (CR thấp), hay muốn tăng giá trị đơn (AOV)?
4. *(Tuỳ chọn)* Link đối thủ cụ thể người dùng muốn soi, và giá vốn / biên lãi mục tiêu nếu muốn tối ưu luôn cấu trúc giá & combo.

---

## Bước 1: Audit sản phẩm hiện tại của shop qua `/browser`

Giao cho `browser` subagent mở trang sản phẩm hiện tại của shop trên `shopee.vn` (và nếu người dùng đang mở Seller Center -> đọc thêm số liệu 7-30 ngày của đúng sản phẩm đó: Lượt truy cập, CTR, Tỉ lệ chuyển đổi, Tỉ lệ thêm giỏ hàng).

Thu thập đầy đủ các thông tin thực tế (xem chi tiết cột trong `references/mau-bao-cao-va-bang-doi-chieu.md`):
- **Tiêu đề nguyên văn** + đếm độ dài ký tự thực tế (kiểm tra 60 ký tự đầu hiển thị trên di động).
- **Ảnh bìa & bộ media:** tỉ lệ `1:1` hay `3:4`, ảnh bìa có bị che góc bởi nhãn Shopee không, mức độ sáng/nổi bật, tổng số ảnh, có ảnh cận chất liệu / bảng size / ảnh thật không, **có video sản phẩm không**.
- **Giá & phân loại:** giá gốc, giá sau giảm, % giảm, danh sách phân loại (màu/size, có phân loại nào hết hàng không, có tách áo lẻ / bộ không).
- **Ưu đãi & vận chuyển:** Voucher shop, Mua kèm Deal sốc, Combo khuyến mãi, Freeship, trạng thái `Hàng đặt trước` hay sẵn hàng, khu vực gửi hàng.
- **Mô tả & thuộc tính:** danh mục hiển thị, độ đầy đủ thông số chất liệu/size/chính sách đổi trả, có bị lệch thông tin so với ảnh không.
- **Tín hiệu tin cậy:** lượt đã bán, điểm sao, số lượng đánh giá (và tỉ lệ đánh giá có ảnh/video), tóm tắt điểm khen/chê trong đánh giá hiện có.

---

## Bước 2: Nghiên cứu SERP & 3-5 đối thủ trực tiếp qua `/browser`

Trong cùng phiên `browser` subagent:

### 2.1. Quét tìm kiếm & gợi ý từ khóa (SERP)
Với 1-2 từ khóa chính quan trọng nhất trên `shopee.vn`:
1. Gõ từ khóa vào ô tìm kiếm (chưa bấm Enter ngay) để ghi nhận **8-10 gợi ý tìm kiếm (auto-suggest)** thực tế của Shopee -> đây là từ khóa dài có nhu cầu thật.
2. Xem trang kết quả tìm kiếm ở cả 2 góc nhìn: **Liên quan** và **Bán chạy** (chụp ảnh màn hình hoặc mô tả kỹ top 10-15 ô đầu tiên):
   - Khoảng giá phổ biến của top đầu.
   - Phong cách ảnh bìa nào nổi bật nhất khi đứng cạnh nhau (nền sáng/tối, chụp toàn thân/cận, ghép 2 màu, có khung/chữ tag hay sạch chữ, tỉ lệ `3:4` hay `1:1`).
   - Sản phẩm của shop có xuất hiện trong trang 1 không, đang đứng ở khoảng vị trí nào.
   - Mật độ nhãn `Tài trợ` (quảng cáo), `Yêu thích`, `Mall`.

### 2.2. Chọn lọc & soi sâu 3-5 đối thủ sát nhất
Chọn **3-5 đối thủ** theo cơ cấu cân bằng:
- **2-3 đối thủ top bán chạy nhất** cùng loại sản phẩm & cùng phân khúc giá (học chuẩn thị trường và lý do họ chốt đơn tốt).
- **1-2 đối thủ cùng tầm hoặc mới lên nhanh** (lượt bán vừa phải nhưng đánh giá tốt / ảnh đẹp — dễ học và vượt được ngay).

Với mỗi đối thủ, mở trang sản phẩm và thu thập 5 nhóm dữ liệu:
1. **Tiêu đề & cấu trúc từ khóa:** ghi nguyên văn tiêu đề, lọc ra những từ khóa/cụm lợi ích lặp lại ở >= 2 đối thủ mà shop mình đang thiếu.
2. **Ảnh bìa, bộ ảnh & video:** tỉ lệ ảnh, bố cục ảnh bìa, các tấm ảnh phụ "ăn tiền" (ảnh cận vải, ảnh mẫu nhiều dáng, bảng size trực quan, ảnh cam kết/so sánh, video quay thật).
3. **Giá, phân loại & chiến lược kéo AOV:** giá bán thực tế, cách chia phân loại (màu/size, có giá mồi hay không), Voucher shop (mức đơn tối thiểu), Combo khuyến mãi, Mua kèm Deal sốc, Quà tặng.
4. **Mô tả & thuộc tính:** cách họ trình bày bảng size, chất liệu, chính sách đổi trả, cam kết.
5. **Khai thác Đánh giá đối thủ (Voice of Customer — quan trọng nhất):**
   - Lọc xem **5-10 đánh giá 5 sao có ảnh/video**: khách khen nhất điểm gì? (Vd: vải mát không nhăn, form chuẩn che bụng, giao nhanh, đóng gói đẹp, màu ngoài giống ảnh).
   - Lọc xem **5-10 đánh giá 1-3 sao**: khách phàn nàn nhiều nhất điều gì? (Vd: vải mỏng/xuyên thấu, chật ngực/chật bắp tay, bảng size sai, giao nhầm màu, chỉ thừa/thiếu nút, không có quần kèm mà tưởng có).
   - **Chuyển hóa nỗi đau thành vũ khí:** mỗi điểm chê lặp lại ở đối thủ là một cơ hội để shop mình ghi cam kết / chụp ảnh chứng minh / giải thích rõ ngay trên ảnh bìa, ảnh phụ và mô tả.

---

## Bước 3: Đối chiếu khoảng trống (Gap Analysis) & Chẩn đoán phễu

Lập bảng so sánh trực diện **Shop mình vs 3-5 đối thủ** theo mẫu trong `references/mau-bao-cao-va-bang-doi-chieu.md`, sau đó chẩn đoán đúng nút thắt theo phễu:

| Tầng phễu | Dấu hiệu nhận biết khi soi đối thủ | Nguyên nhân thường gặp |
|---|---|---|
| **1. Hiển thị (SEO / Traffic)** | Sản phẩm không thấy ở trang 1-2; thiếu từ khóa dài mà top bán chạy đều dùng; danh mục/thuộc tính điền thiếu. | Tiêu đề yếu từ khóa, đặt từ khóa chính sai vị trí, thiếu thuộc tính lọc. |
| **2. Tỉ lệ nhấp (CTR)** | Đứng giữa SERP bị chìm màu/nhỏ chủ thể; ảnh bị che bởi nhãn Shopee; giá hiển thị cao hơn mặt bằng nhưng ảnh chưa thể hiện được lý do xứng đáng. | Ảnh bìa yếu, thiếu độ tương phản, sai tỉ lệ `3:4`/`1:1`, không rõ bán lẻ hay cả bộ. |
| **3. Tỉ lệ chuyển đổi (CR)** | Ảnh phụ ít/không có cận vải, không có video thật, thiếu bảng size rõ, không có ưu đãi kích mua, đánh giá có ảnh còn ít, chưa giải tỏa nỗi lo khách hàng. | Khách bấm vào nhưng chưa đủ niềm tin để xuống tiền. |
| **4. Giá trị đơn (AOV) & Lãi** | Đối thủ có Mua kèm Deal sốc (vd: mua áo kèm quần/phụ kiện) hoặc Combo 2 món, còn shop chỉ bán lẻ 1 món. | Lãng phí traffic đã tốn tiền/công kéo vào trang sản phẩm. |

Chốt rõ **1-2 điểm nghẽn lớn nhất cần ưu tiên xử lý trước**, không dàn trải 20 việc cùng lúc.

---

## Bước 4: Đề xuất tối ưu cụ thể (Làm được ngay)

Trình bày phương án tối ưu thành 4 phần rõ ràng, dùng được ngay:

### 4.1. Tối ưu Tiêu đề & Từ khóa (kết hợp `shopee-seo-optimizer`)
- Liệt kê bộ từ khóa tìm được từ **auto-suggest Shopee + top đối thủ** (đánh dấu từ khóa sản phẩm mình đang thiếu).
- Đề xuất **2-3 phương án tiêu đề mới** (100-120 ký tự, đếm chính xác bằng Python NFC nếu cần, không đếm mắt; 60 ký tự đầu chứa từ khóa chính + USP ăn tiền; tuân thủ đầy đủ quy tắc của `shopee-seo-optimizer`).

### 4.2. Tối ưu Ảnh bìa, Bộ ảnh & Video (tăng CTR & CR)
- Nhận xét thẳng ảnh bìa hiện tại khi đặt cạnh top đối thủ trên SERP.
- Đề xuất cụ thể cần sửa/bổ sung tấm nào trong bộ ảnh (vd: ảnh bìa ghép 2 màu nổi bật hơn, thêm ảnh cận chất vải, thêm ảnh bảng size + hướng dẫn chọn size theo cân nặng/vòng ngực, thêm ảnh cam kết khắc phục điểm yếu 1-3 sao của đối thủ, bổ sung video 15-20s).
- **Gợi ý nối quy trình nếu người dùng muốn làm luôn:**
  - Cần tạo bộ ảnh thumbnail/đổi dáng/đổi nền: dùng skill `shopee-tao-thumbnail`.
  - Cần ghép ảnh bìa 2 màu 1:1 chuẩn logo: dùng skill `shopee-anh-bia-ghep-doi`.
  - Cần dựng video sản phẩm 9:16 có gu: dùng skill `video-thoi-trang-gu-01`.

### 4.3. Tối ưu Mô tả & Điểm chốt đơn (giải tỏa nỗi lo từ review đối thủ)
- Viết lại (hoặc đề xuất đoạn bổ sung) cho mô tả sản phẩm theo cấu trúc dễ đọc trên điện thoại: điểm nổi bật -> giải tỏa 2-3 nỗi lo lớn nhất từ review 1-3 sao của đối thủ -> bảng size chi tiết -> chính sách đổi trả -> bảo quản.
- Giữ phong cách/emoji/hashtag riêng của shop (như quy tắc trong `shopee-seo-optimizer`), chỉ góp ý nếu có chi tiết lệch ảnh.

### 4.4. Tối ưu Giá, Phân loại & Khuyến mãi (an toàn biên lãi)
- So sánh mức giá & cấu trúc phân loại với đối thủ (vd: có nên bổ sung phân loại, thêm Deal sốc mua kèm quần/món thứ 2, Combo giảm nhẹ cho đơn >= 2 sản phẩm thay vì giảm sâu đơn 1 sản phẩm).
- Nếu sản phẩm đang chạy ads, nhắc phối hợp kiểm tra ROAS hòa vốn theo skill `phan-tich-ads-shopee-tiktok`.

### 4.5. Lộ trình triển khai an toàn & Đo lường
- Chia rõ **Làm ngay hôm nay** vs **Làm trong 7 ngày** vs **Đo lại sau 7-14 ngày**.
- **Quy tắc thay đổi an toàn:** nếu sản phẩm đang bán đều hoặc đang chạy GMV Max, khuyến nghị tách đợt sửa (vd: đợt 1 tối ưu ảnh phụ + mô tả + Deal sốc/Combo vì ít làm xáo trộn thuật toán tìm kiếm -> đợt 2 mới đổi ảnh bìa hoặc tiêu đề nếu CTR/hiển thị thực sự yếu) và ghi lại mốc chỉ số trước/sau để đánh giá.

---

## Bước 5: Lưu báo cáo nghiên cứu vào workspace

Sau khi hoàn tất phân tích, lưu báo cáo đầy đủ vào:
`shopee-research/<ma-sp-hoac-slug>-<YYYY-MM-DD>.md`

Trong phản hồi gửi người dùng:
- Trình bày ngắn gọn phần **Tóm tắt phát hiện chính**, **Bảng so sánh nhanh**, **Top 3 việc làm ngay** và **2-3 phương án tiêu đề copy được ngay**.
- Gắn link clickable tới file báo cáo vừa lưu trong `shopee-research/` để người dùng mở xem chi tiết bất cứ lúc nào.
- Hỏi rõ người dùng muốn triển khai hạng mục nào trước (ví dụ: làm lại ảnh bìa, viết lại mô tả, hay tối ưu tiếp sản phẩm khác).
