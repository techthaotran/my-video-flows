---
name: flow-video-thoi-trang-dong-nhat
description: Tạo video lookbook thời trang dọc 9:16 trên Google Flow với độ đồng nhất cao về khuôn mặt người mẫu, trang phục và ánh sáng qua nhiều cảnh, phỏng theo phong cách quay, góc máy và cảm xúc của 9 video mẫu (1.mp4-9.mp4 trong output/video/video-gu) hoặc một video mẫu mới bất kỳ. Bắt buộc có 2 bước xét duyệt (duyệt kịch bản + Master Look, rồi duyệt toàn bộ ảnh Keyframe 0 credit) trước khi tốn credit tạo video. Dùng khi người dùng muốn tạo video thời trang đồng nhất nhân vật/trang phục trên Google Flow, chọn tạo theo mẫu 1-9, hoặc muốn duyệt kịch bản và ảnh từng cảnh trước khi quay video.
---

# Tạo video thời trang đồng nhất trên Google Flow

Skill này tạo chuỗi clip thời trang dọc `9:16` trên Google Flow giữ chặt **khuôn mặt người mẫu + phom dáng/chi tiết trang phục + ánh sáng** qua nhiều góc máy, bằng quy trình **Khóa 3 Tầng** và **2 Cổng Xét Duyệt bắt buộc** (không bao giờ tự ý tiêu credit tạo video khi người dùng chưa duyệt kịch bản và ảnh).

> **Quy tắc bắt buộc khi dùng `flow` MCP & tạo hình:**
> - **Diễn giải ý tưởng bằng tiếng Việt trước khi tạo hình (BẮT BUỘC):** Trước MỌI lần gọi tool tạo mới hoặc sửa/tạo lại ảnh (Master Look, bộ Keyframe hay sửa 1 cảnh lỗi), phải trình bày rõ bằng **tiếng Việt** để người dùng duyệt trước: (1) dùng những ảnh tham chiếu nào, (2) cỡ cảnh/góc máy/tư thế/tay cầm phụ kiện, (3) các chi tiết trang phục sẽ khóa chặt (màu, chất vải/hoa văn, cổ áo, số lượng & vị trí nút, độ cao khe xẻ), và (4) điểm cần sửa cụ thể nếu là tạo lại. **Chỉ dịch sang prompt tiếng Anh và bấm tạo sau khi người dùng xác nhận** (trừ khi người dùng đã nói rõ "chạy luôn không cần hỏi").
> - Không upload lại ảnh đã có trên project Flow (kiểm tra `flow_assets`, tái sử dụng qua `asset:<tên>` hoặc cache SHA-256).
> - Mặc định `download: false` (giữ kết quả trên Flow); chỉ tải về máy khi người dùng yêu cầu hoặc khi cần xoá watermark / ghép clip cục bộ.
> - Luôn báo rõ tổng chi phí credit dự kiến trước khi chạy video (`Nano Banana` ảnh = **0 credits**; `Omni 1.2 Flash` video 720p = **3 credits/giây**, 360p = **1 credit/giây**).

---

## Bước 0: Thu thập đầu vào (hỏi gọn 1 lần nếu thiếu)

Cần có trước khi bắt đầu:
1. **Chọn phong cách video mẫu:**
   - Chọn **1 trong 9 mẫu có sẵn** trong `output/video/video-gu/` (xem chi tiết tại `references/mau-video-presets.md`):
     - **Mẫu 1 (`1.mp4`) — Street Luxury Editorial:** Dạo phố vỉa hè sang trọng, ánh sáng dịu, bokeh hậu cảnh, bước đi chậm nhìn xa rồi quay sang cười nhẹ, vuốt tóc, ôm túi.
     - **Mẫu 2 (`2.mp4`) — Café Lifestyle Storytelling:** Bước qua cửa kính, ngồi ghế gỗ ngoài trời cười tươi, đứng quầy xem menu, đi cầu thang gỗ vịn lan can, đứng trước thang máy.
     - **Mẫu 3 (`3.mp4`) — Indoor POV Get-Ready / Try-on:** Trong phòng tông be ấm, máy tĩnh + zoom cận/toàn thân, đeo khuyên tai, chỉnh cạp váy, xoay lưng khoe dáng, nhấc chân khoe giày.
     - **Mẫu 4 (`4.mp4`) — Styling 1 Set 2 Phong Cách:** Phòng tối giản kem-gỗ, khoe dáng toàn thân + xoay lưng + cận mặt, đổi phụ kiện theo 2 mood (ví dụ: Dạo phố vs Đi biển).
     - **Mẫu 5 (`5.mp4`) — Outdoor Café Facade Lookbook:** Trước mặt tiền tiệm bánh/café cửa gỗ kính, đổi liên tục cận mặt → trung cảnh → toàn thân → góc nghiêng 90°, nháy mắt, tựa tay khung cửa.
     - **Mẫu 6 (`6.mp4`) — Street Chic / Urban Motion:** Đường phố có xe cộ mờ phía sau, bước đi dọc vỉa hè, tựa cột đèn, cận chi tiết eo/thắt lưng/túi, đeo kính râm thần thái.
     - **Mẫu 7 (`7.mp4`) — Indochine / Nhà Cổ Á Đông:** Tường vàng ngói cổ & lá xanh, ghế gỗ nắng xiên tôn chất vải lụa/gấm, cửa gỗ nhà cổ nền gạch bông; cử chỉ chậm rãi, đoan trang, quý phái (rất hợp áo bà ba, áo dài cách tân).
     - **Mẫu 8 (`8.mp4`) — Sweet Girl Multi-Outfit Try-on (3 bộ / 3 màu):** Phòng tối giản sáng sạch, mở đầu mặc sẵn bộ 1 + giơ móc treo 2 bộ còn lại, nhịp jump-cut gọn luân phiên Trung cảnh → Toàn thân → Cận chất liệu cho từng màu/bộ (rất hợp bán 1 mẫu nhiều màu).
     - **Mẫu 9 (`9.mp4`) — Princess Vibe Soft Lookbook (2 bộ / 2 màu + Show phụ kiện):** Phòng tối giản tông sáng, mở đầu mặc sẵn bộ 1 + giơ móc bộ 2, có cảnh riêng giơ túi/giày (hoặc phụ kiện áo bà ba), nhịp chậm rãi, thướt tha, dịu dàng.
   - **Hoặc** người dùng gửi **1 video mẫu mới bất kỳ** → Đọc video bằng `read_file` để rút ra danh sách cảnh, góc máy và biểu cảm tương ứng.
2. **Ảnh người mẫu** (rõ mặt, ánh sáng đều) và **Ảnh trang phục** (rõ phom, màu, họa tiết). Nếu người mẫu đã mặc sẵn trang phục trong ảnh thì dùng thẳng làm ứng viên Master Look.
3. **Bối cảnh & phụ kiện mong muốn** (nếu không cung cấp thì lấy theo phong cách của mẫu đã chọn).
   - **Kho nguyên liệu mặc định trong workspace:** luôn kiểm tra thư mục `assets/` (`assets/models/`, `assets/background/`, `assets/quan/`, `assets/giay/`, `assets/phu-kien/`) khi người dùng nhắc tên ngắn như *"nhà cổ"*, *"quán cafe"*, *"túi hồng"*, *"quần trắng"*, *"người mẫu 1"*.
4. **Độ phân giải video dự kiến:** `720p` (mặc định, 12–15 credits/clip 4–5s) hoặc chạy nháp `360p` (4–5 credits/clip).

---

## Bước 1: Lập Kịch Bản (Shot List) & Tạo Ảnh Master Look (0 credit)

Đọc `references/mau-video-presets.md` để lấy khung Shot List của mẫu người dùng chọn (thường gồm **5–6 cảnh**, mỗi cảnh **4–5 giây**, sau này cắt lấy 1.5–2.5 giây đẹp nhất).

1. **Trình bày Kịch Bản (Shot List)** dưới dạng bảng dễ đọc:
   - Cột: `Cảnh | Thời lượng video (s) | Cỡ cảnh & Góc máy | Hành động & Cảm xúc | Bối cảnh & Phụ kiện`.
   - Ghi rõ **Dự toán credit video** (số cảnh × thời lượng × đơn giá credit).
2. **Tạo Ảnh Master Look (0 credit)** bằng `flow_generate` (`type: "image"`, `aspect_ratio: "9:16"`):
   - Tạo **Master Chính Diện (Full-Body):** hợp nhất 100% khuôn mặt người mẫu + đúng phom/họa tiết trang phục + phụ kiện (túi, giày) trong ánh sáng sạch.
   - Nếu kịch bản có cảnh nghiêng 90° hoặc quay lưng, tạo thêm **Master Góc Nghiêng / Sau Lưng** từ chính Master Chính Diện (dùng `reference_previous: true`) để giữ đồng bộ kiểu tóc, chất vải, độ dài váy.
   - Lưu Master Chính Diện thành nhân vật/asset cố định bằng `flow_character` kèm đoạn `look` mô tả chính xác những gì có trong ảnh (kiểu tóc, cổ áo, họa tiết, độ dài váy, thắt lưng, túi xách).

### CỔNG XÉT DUYỆT 1 (BẮT BUỘC DỪNG)
Trình bày cho người dùng:
- Bảng **Kịch Bản (Shot List)** + dự toán credit.
- Link/kết quả **Ảnh Master Look** trên Flow (tải về xem nếu người dùng cần).
- **Hỏi xác nhận:** Người dùng có muốn sửa cảnh nào trong kịch bản, đổi góc máy/cảm xúc, hay chỉnh lại ảnh Master Look không?
- **KHÔNG đi tiếp sang Bước 2** cho tới khi người dùng duyệt xong kịch bản và Master Look.

---

## Bước 2: Tạo Toàn Bộ Ảnh Keyframe Các Cảnh (0 credit)

### 2.1. Trình bày ý tưởng tạo hình bằng tiếng Việt (bắt buộc duyệt trước khi chạy)
Trước khi gọi `flow_generate` hoặc `flow_agent_images` (kể cả khi sửa/tạo lại 1 hay nhiều ảnh), lập **Phiếu Diễn Giải Ý Tưởng (tiếng Việt)** ngắn gọn cho từng cảnh gồm:
- **Ảnh tham chiếu sẽ dùng:** ghi rõ ảnh người mẫu/bối cảnh + ảnh trang phục gốc (ưu tiên đủ **2 góc chính diện + nghiêng 3/4** nếu người dùng cung cấp).
- **Bố cục & hành động:** cỡ cảnh (`toàn thân`, `trung cảnh`, `cận chi tiết`, `nghiêng 3/4`), tư thế, biểu cảm, **tay trái / tay phải cầm hoặc đeo phụ kiện gì**.
- **Chi tiết trang phục khóa chặt:** màu sắc, chất liệu/hoa văn, cổ áo (ví dụ viền ngọc trai may liền sát cổ, không vòng cổ rời), số lượng & vị trí hàng nút, thân áo phẳng mượt không nếp gấp dọc, độ cao khe xẻ tà trước.
- **Điểm cần sửa (nếu là tạo lại):** nêu rõ đang sửa lỗi gì của bản trước và giữ nguyên những gì.

Chờ người dùng xác nhận (hoặc điều chỉnh) rồi mới dịch sang prompt tiếng Anh và chạy tạo ảnh.

### 2.2. Tạo ảnh Keyframe (0 credit)
Dùng `flow_generate` (`type: "image"`, `aspect_ratio: "9:16"`, 0 credit) hoặc `flow_agent_images` (khi cần dựng nhanh cả bộ 5–6 cảnh trong 1 batch bằng Nano Banana 3):

- **Quy tắc khóa đồng nhất tuyệt đối cho mỗi Keyframe:**
  - Truyền tối đa 3 `reference_images` (khi dùng `flow_generate`):
    1. `asset:<Master Look>` (chính diện cho cảnh mặt/toàn thân; bản nghiêng/lưng cho cảnh xoay dáng).
    2. Ảnh trang phục gốc (nếu có cả góc chính diện và nghiêng 3/4 thì đính kèm đủ để AI không tự chế cấu trúc áo) hoặc ảnh bối cảnh/phụ kiện đặc biệt.
    3. Bật `reference_previous: true` từ Cảnh 2 trở đi để giữ **màu da, kiểu tóc, chất vải và tông ánh sáng khớp tuyệt đối** giữa các cảnh.
  - **Khóa cấu trúc áo bà ba / áo gấm 2 da (bắt buộc khi ảnh có hàng nút trước & hoa văn chìm):**
    - Khóa thân trước phẳng mượt, không nẹp gồ/nếp gấp dọc chỗ hàng nút và khe xẻ thấp gọn đúng gốc: `100% flat, smooth, closed front bodice along the button line (no raised vertical placket ridge, no vertical center fold/crease, no high front opening), 5 tiny matching fabric-covered buttons spaced evenly down past the waist, very low subtle hem slit below the bottom button`.
    - Khóa độ nét hoa văn đồng đều toàn thân áo (chống mờ/bết vùng eo và giữa 2 đường ben dọc quanh nút 4–5): `razor-sharp, crisp, uniform floral jacquard brocade weave from collar to hem, zero blurred or smudged patches around the waist, vertical darts, or lower buttons`.
    - Nếu cổ áo có viền ngọc trai may liền: `single row of small white pearls sewn directly onto the round collar rim, bare neck skin above with NO separate necklace`.
  - Mô tả prompt ảnh tiếng Anh rõ: cỡ cảnh (`medium close-up`, `full-body shot`, `90-degree side profile`, `detail close-up`), tư thế mở đầu tự nhiên, ánh sáng tự nhiên mềm (`soft natural daylight` / `warm indoor light`), hậu cảnh xóa phông nhẹ (`85mm lens shallow depth of field`).

### 2.3. Tự kiểm tra & Xoá watermark ảnh (khi người dùng yêu cầu tải về)
Trước khi giao ảnh đã tải về cho người dùng:
1. **Kiểm tra độ phân giải đồng đều:** chạy `file` trên thư mục ảnh để chắc chắn mọi cảnh đều cùng chuẩn 2K (ví dụ `1530×2720`), không bị lẫn cảnh thấp phân giải (768px).
2. **Tự mở xem từng ảnh bằng `read_file` và soi 3 vùng hay lỗi nhất:**
   - Hàng nút & độ cao khe xẻ tà trước (không bị rãnh/nếp gấp dọc cao).
   - Độ nét hoa văn vùng eo – quanh nút 4–5 (không bị mờ/bết so với ngực và gấu áo).
   - Viền cổ, bàn tay và vị trí phụ kiện (không đổi tay cầm túi/giày).
3. **Xoá dấu sao Gemini sạch 100% bằng đảo alpha theo từng ảnh** (KHÔNG dùng blur/delogo tạo vệt mờ hình chữ nhật):
   ```bash
   /Users/ggj/.venvs/video-gu/bin/python3 \
     .claude/skills/flow-video-thoi-trang-dong-nhat/scripts/dewatermark_images.py \
     <thư_mục_lưu_ảnh_sạch> <ảnh_1.png> <ảnh_2.png> ... \
     --names C1.png,C2.png,... \
     --check <đường_dẫn_watermark_check.png>
   ```
   Luôn mở xem `watermark_check.png` bằng `read_file` để xác nhận sạch 100% (kể cả khi dấu sao đè lên tay áo gấm) trước khi bàn giao.

### CỔNG XÉT DUYỆT 2 (BẮT BUỘC DỪNG)
Báo cho người dùng toàn bộ **5–6 ảnh Keyframe** đã tạo xong (0 credit) và mời kiểm tra từng cảnh:
- Mặt có giống nhau xuyên suốt các cảnh không?
- Phom áo/váy, cổ áo, hàng nút, khe xẻ, **độ nét hoa văn vùng eo–nút 4–5**, túi xách có giữ nguyên 100% không?
- Bố cục, góc máy, ánh sáng đã đúng gu mẫu đã chọn chưa?

**Xử lý chỉnh sửa (miễn phí):**
- Cảnh nào chưa đạt → trình bày ngắn gọn bằng **tiếng Việt** điểm sẽ sửa, chờ người dùng xác nhận rồi chỉ tạo lại đúng ảnh Keyframe của cảnh đó (0 credit) cho tới khi tất cả đều đạt.
- **Chỉ chuyển sang Bước 3 khi người dùng duyệt toàn bộ ảnh Keyframe VÀ xác nhận chi phí credit video.**

---

## Bước 3: Tạo Video Từng Cảnh Trên Google Flow (`First Frame → Video`)

Chạy `flow_generate` (`type: "video"`, `model: "Omni 1.2 Flash"`, `aspect_ratio: "9:16"`, `download: false`, `on_screen_text: false`):

1. **Chế độ bắt buộc:** Gắn ảnh Keyframe đã duyệt của từng cảnh vào `first_frame` (không dùng R2V rời rạc để tránh lệch trang phục).
2. **Thời lượng chuẩn:** `duration: 4` hoặc `5` giây/cảnh (không kéo 10–15s vì AI dễ trôi nét mặt và biến dạng váy ở nửa sau).
3. **Quy tắc chuyển động & cảm xúc:**
   - Mỗi cảnh chỉ gồm **1 chuyển động máy đơn giản** (`gentle handheld breathing`, `slow dolly-back`, `static tripod with subtle push-in`, `slow tilt-down`) + **1 cặp vi cử chỉ (Ánh mắt + Tay)**:
     - *Ánh mắt:* nhìn lệch khỏi máy rồi quay sang mỉm cười / nháy mắt nhẹ / nhìn qua vai.
     - *Tay:* vuốt tóc vén sau tai / chạm nhẹ cạp váy hoặc cổ áo / cầm túi hai tay / tựa hờ khung cửa hoặc lan can / đẩy kính râm.
   - Luôn dùng nhịp chậm rãi (`slowly, gently, softly, gracefully`).
   - Không bắt nhân vật xoay 180° từ trước ra sau trong cùng 1 clip (hãy dùng Keyframe góc nghiêng/lưng riêng).
4. **Câu khóa bắt buộc ở cuối mọi prompt video:**
   > `Strictly preserve the exact face, hairstyle, garment cut, colors, floral/fabric pattern, exact buttons, and everything held or worn on her hands, wrists, and arms (handbag, jewelry, props) from the first frame. Never alter the outfit, never swap hands, never move, drop, or transform any item on her hands or arms. Natural subtle movement only, realistic skin texture and opaque fabric physics, no outfit morphing, no face drift, no talking, lips closed or natural silent smile, no on-screen text, no subtitles.`
5. Theo dõi tiến độ bằng `flow_wait`. Nếu cảnh nào lỗi tay hoặc trôi mặt, chỉ chạy lại đúng cảnh đó (báo credit trước khi chạy lại).

---

## Kinh nghiệm thực chiến & xử lý lỗi nhanh trên Flow

- **Tuyệt đối không chỉnh sửa trang phục so với bản gốc (bắt buộc ở cả ảnh & video):** Giữ nguyên 100% phom dáng, họa tiết, màu sắc, cổ áo, tay áo và **đúng số lượng, vị trí, kiểu nút áo** như ảnh gốc — tuyệt đối không tự ý chế lại hoa văn, đổi tông màu, hay thêm/bớt nút áo (`Strictly keep the exact garment design, pattern, colors, and exact number/placement/style of buttons from the original reference; never alter the outfit, never recolor, never change prints, and never add or remove buttons`).
- **Tỷ lệ khung khi tạo ảnh (`type: "image"`):** Nếu `flow_status` báo composer ảnh đã ở `crop_9_16`, không truyền `aspect_ratio: "9:16"` (tránh lỗi `Flow has no "9:16" option`). Chỉ bắt buộc truyền `aspect_ratio: "9:16"` khi `type: "video"`.
- **Khóa chiều cao, bố cục & khoảng trống khi đổi màu/đổi góc:** Khi dựng ảnh Màu 2 hoặc góc nghiêng/quay lưng trên cùng bối cảnh, luôn truyền `reference_images: ["asset:<Ảnh_Màu_1_đã_duyệt>", "<ảnh_gốc_màu_2>"]` kèm tham số **`outfit`** (để đổi riêng trang phục nhưng giữ nguyên 100% chiều cao tự nhiên, khoảng cách máy và bố cục background). Luôn ghi rõ nhân vật đứng ở khoảng trống thoáng, không bị chậu cây/vật tiền cảnh che chân.
- **Giữ nét họa tiết áo ở góc toàn thân nghiêng/lưng:** Khung hình toàn thân cho nhân vật chiếm **~80% chiều cao khung** (đủ đầu đến giày nhưng không quá xa) và gắn kèm ảnh gốc cận áo để họa tiết sắc nét.
- **Khóa thực tế cho đồ trắng & túi xách khi quay video:**
  - Đồ sáng màu/quần trắng bắt buộc thêm: `thick opaque lined white fabric, completely solid and non-sheer in every frame (never translucent or see-through)`.
  - Túi xách/phụ kiện cầm tay bắt buộc khóa cố định 1 bên tay: `keeping the handbag strictly hooked on her left/right forearm in every single frame, never switching hands`, hạn chế đánh tay mạnh khi bước đi.
- **Xử lý lỗi `prominent people` (0 credit bị trừ):** Nếu ảnh trung cận nhìn thẳng mặt bị Flow chặn dù đã rút gọn prompt chữ, tạo lại Keyframe **lùi ra trung cảnh (từ đùi lên) và quay mặt nghiêng nhẹ 3/4 nhìn lệch khỏi ống kính**.
- **Đặt tên rõ trước khi quay:** Nhắc người dùng đặt tên theo số cảnh (`C1-...`, `C4-...`) sau khi duyệt Master Look rồi chạy `flow_assets` để khóa đúng ảnh không bị trùng tên.
- **Xoá watermark trên bản 1080p upscaled (video) & ảnh tĩnh 2K:**
  - **Ảnh tĩnh 2K từ Flow:** Luôn dùng `scripts/dewatermark_images.py` (đảo phép trộn alpha theo hệ số `k` riêng từng ảnh) để giữ nguyên vân nền & hoa văn tay áo, không dùng blur/delogo gây vệt mờ chữ nhật.
  - **Video 1080p upscaled:** Clip tạo từ Keyframe Nano Banana thường có **dấu sao kép** ở góc dưới phải (`1080x1920`: vùng `x=835..995, y=1675..1850`). Luôn xem `kiem-watermark.png`; nếu còn vệt sao kép thì chạy `ffmpeg delogo` mở rộng hoặc che gọn bằng thẻ logo shop ở bước dựng.
- **Xử lý lỗi `flow-mcp` cũ giữ cổng `8787` sau khi cập nhật:** Nếu đã cập nhật `flow-mcp` (bản mới hỗ trợ giao diện tháng 12, docked agent panel, Nano Banana 3) mà vẫn gặp lỗi selector cũ (`getByRole('radio', { name: '9:16' })`), kiểm tra `lsof -nP -iTCP:8787 -sTCP:LISTEN` để tắt tiến trình `flow-mcp` cũ đang chiếm cổng `8787` rồi reload MCP server.

---

## Bước 4: Nghiệm Thu & Hậu Kỳ (Tùy Chọn)

Sau khi các clip video hoàn tất trên Flow:
1. Mời người dùng xem trực tiếp trên Flow (không tự tải về nếu chưa yêu cầu).
2. Khi người dùng muốn tải về và ghép thành 1 video hoàn chỉnh (14–18 giây):
   - Tải các clip đã duyệt bằng `flow_download` (`download_quality: "upscaled"` nếu muốn 1080p miễn phí).
   - **Cách ghép nhanh bằng `flow_assemble`:**
     - Cắt lấy **1.5–2.5 giây đẹp nhất** của mỗi clip (`trims`: bỏ 0.3–0.5s đầu và đoạn cuối nếu bị trôi).
     - Tắt tiếng gốc (`clip_volume: 0`), lồng nhạc nền (`music`, `loudness: -14`).
     - Bật `remove_watermark: true` nếu cần xóa dấu sao góc dưới phải (nhắc người dùng dấu ẩn SynthID vẫn còn và nên gắn nhãn AI nếu nền tảng yêu cầu).
     - Thêm `end_card` (logo/tên shop trên nền tối 1.5–2s) nếu người dùng muốn giống phong cách LAVIEM.
   - **Hoặc** bàn giao bộ clip đã tải sang skill `video-thoi-trang-gu-01` để dựng draft CapCut có chữ tạp chí, nhịp beat drop và khung kết 2 màu.
