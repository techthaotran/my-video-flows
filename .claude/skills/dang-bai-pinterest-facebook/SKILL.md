---
name: dang-bai-pinterest-facebook
description: Quản lý lịch đăng bài và tự động lên lịch (schedule) đăng Pin Pinterest & bài Fanpage Facebook trực tiếp qua trình duyệt Chrome, gắn link sản phẩm Shopee từ `social/shopee-links.csv`. Bắt buộc có bước lập lịch và Cổng Phê Duyệt (chỉ lên lịch/đăng những bài người dùng đã duyệt rõ ràng). Dùng khi người dùng muốn lên lịch đăng Pinterest, đăng bài Facebook, tạo lịch đăng mạng xã hội cho sản phẩm, hoặc chạy các bài đã duyệt trong `social/lich-dang-bai.md`.
---

# Quản lý lịch & Đăng bài Pinterest + Facebook (Có phê duyệt bắt buộc)

Skill này giúp lập lịch đăng bài bán hàng thời trang (ảnh/video kèm link Shopee) cho **Pinterest** và **Facebook**, theo dõi trực quan qua bảng Markdown (`social/lich-dang-bai.md`) và thực thi lên lịch trực tiếp trên trình duyệt Chrome đang đăng nhập sẵn của người dùng.

> **Quy tắc bắt buộc (KHÔNG NGOẠI LỆ):**
> 1. **KHÔNG tự ý đăng hay lên lịch khi chưa được phê duyệt:** Tuyệt đối không bấm nút `Schedule` / `Publish` / `Đăng` trên Pinterest hoặc Facebook nếu bài đó chưa được người dùng duyệt rõ ràng (`trang_thai = da_duyet`).
> 2. **KHÔNG bịa link Shopee:** Mọi link đích phải lấy chính xác từ `social/shopee-links.csv` (hoặc link người dùng cung cấp trực tiếp trong cuộc trò chuyện). Nếu thiếu mã sản phẩm/link, hỏi người dùng bổ sung.
> 3. **KHÔNG tự vượt đăng nhập / 2FA / CAPTCHA:** Nếu trình duyệt yêu cầu đăng nhập, xác minh 2 bước hoặc CAPTCHA, dừng ngay và nhờ người dùng thao tác trực tiếp trên cửa sổ Chrome, sau đó mới tiếp tục.
> 4. **Luôn test 1 bài đầu tiên khi dùng link `s.shpe.vn` trên Pinterest:** Nếu Pinterest cảnh báo hoặc chặn link rút gọn, dừng ngay và báo người dùng chuyển phương án link đích trước khi chạy các bài còn lại.
> 5. **BẮT BUỘC bật nhãn AI trên cả Pinterest và Facebook (tránh vi phạm chính sách):** Mọi bài ảnh/video thời trang tạo hoặc chỉnh sửa bằng AI đều PHẢI bật nhãn khai báo AI trước khi hoàn tất:
>    - **Pinterest:** Tích chọn ô **`Đánh dấu là đã được sửa đổi bằng AI`** (*Nội dung được tạo hoàn toàn hoặc một phần bằng AI*) — và nếu là người mẫu/giọng nói do AI tạo, tích thêm ô con **`Ghim này có một người hoặc giọng nói được tạo bằng AI`** ngay khi nó mở khoá.
>    - **Facebook:** Bật công tắc **`Thêm nhãn AI`** ngay trong trình tạo bài (nếu Meta Business Suite hiển thị); nếu Meta Business Suite không hiện công tắc này thì ngay khi bài lên sóng (cùng bước vào thả bình luận link Shopee trên `facebook.com/thaongocthoitrang`), mở **Chỉnh sửa bài viết** → bật công tắc **`Thêm nhãn AI`** → bấm **Lưu**.

---

## Hệ thống file dữ liệu chuẩn trong workspace

- **Kho video đăng bài (mặc định):** `output/video/reel/<ma_sp>/` (ví dụ: `output/video/reel/A001/` … `output/video/reel/A009/`).
  - Khi chọn file video trong mỗi thư mục mã SP: **ưu tiên bản reel thành phẩm đã nén (`*-compressed.mp4`) hoặc bản reel hoàn chỉnh (`.mp4` chính)**; tránh chọn nhầm clip thô chưa dựng (`Model_presenting_*`, `Fashion_seller_*`, `video-1-*`) và tránh bản `*-tiktok.mp4` nếu có chữ/CTA riêng của TikTok (trừ khi người dùng chỉ định chọn file đó).
  - Nếu đăng **ảnh** (Pin ảnh / bài ảnh): tìm trong `output/<ma_sp>/` hoặc thư mục người dùng chỉ định.
- **Kênh đích mặc định:**
  - **Chrome Profile đúng:** `Profile 5` — **Tăng Thảo** (`tech.thaotran@gmail.com`). *(Tránh chạy nhầm sang `Profile 6` / tài khoản Pinterest `thotrntng`!)*
  - **Pinterest:** Tài khoản `thaongocfashion` — Board **`Áo bà ba`** (`https://www.pinterest.com/thaongocfashion/%C3%A1o-b%C3%A0-ba/`).
  - **Facebook:** Trang / Bảng điều khiển chuyên nghiệp (`https://www.facebook.com/professional_dashboard/` hoặc Meta Business Suite của trang tương ứng).
- **Kho link Shopee:** `social/shopee-links.csv`
  - Cột: `ma_sp,loai,ten_hien_thi,shopee_url` (`loai` gồm `ao_le` và `bo`).
- **Bảng lịch đăng bài (Markdown table):** `social/lich-dang-bai.md` (chia làm 2 bảng tách biệt **Pinterest** và **Facebook** để dễ đọc trọn nội dung đăng)
  - Bảng Pinterest: `Mã bài | Ngày & Giờ | Mã SP | Loại | File media | Tiêu đề Pin | Nội dung mô tả (Caption) | Link Shopee | Chủ đề (Topics) | Trạng thái | Ghi chú`
  - Bảng Facebook: `Mã bài | Ngày & Giờ | Mã SP | Loại | File media | Nội dung bài đăng (Caption + Hashtag) | Bình luận đầu tiên (First comment) | Trạng thái | Ghi chú`
  - Định dạng `Ngày & Giờ`: `YYYY-MM-DD HH:mm` (giờ Việt Nam, `UTC+7`).
  - Vòng đời `trang_thai`:
    - `nhap` → mới tạo khung
    - `cho_duyet` → đã soạn đầy đủ, chờ người dùng duyệt
    - `da_duyet` → người dùng đã xác nhận cho phép lên lịch
    - `da_len_lich` → đã bấm Schedule thành công trên nền tảng
    - `da_dang` → đã đăng công khai ngay (nếu người dùng yêu cầu đăng ngay thay vì hẹn giờ)
    - `loi` → gặp sự cố khi lên lịch (phải ghi rõ nguyên nhân ở `ghi_chu`)

---

## Bước 0: Thu thập đầu vào & kiểm tra dữ liệu sẵn có

1. Đọc `social/shopee-links.csv` và `social/lich-dang-bai.md` (nếu chưa có thì tạo mới theo đúng header chuẩn).
2. Kiểm tra file video có sẵn trong `output/video/reel/<ma_sp>/` (cho bài video/reel) hoặc ảnh trong `output/<ma_sp>/` (cho bài ảnh), hay thư mục người dùng chỉ định.
3. Nếu thiếu thông tin, hỏi gọn **1 lần duy nhất**:
   - Nền tảng muốn lên lịch: **Pinterest**, **Facebook**, hay **cả hai**?
   - Tên chính xác của **Board Pinterest** và/hoặc **Fanpage Facebook**.
   - Khung giờ & tần suất đăng (ví dụ: 1–2 bài/ngày lúc `09:00` và `20:00`, bắt đầu từ ngày nào).
   - Loại link muốn gắn cho từng sản phẩm: `ao_le`, `bo`, hay đăng riêng cả hai.

---

## Bước 1: Soạn nội dung & tạo lịch nháp (`cho_duyet`)

Với mỗi bài trong lô:
1. **Kiểm tra file media tồn tại** trên máy (`media_path` dùng đường dẫn tương đối gọn từ gốc workspace hoặc đường dẫn tuyệt đối rõ ràng).
   - **Pinterest:** ưu tiên 1 ảnh dọc `2:3` / `3:4` hoặc 1 video dọc `9:16`.
   - **Facebook (QUY TẮC BẮT BUỘC CHO BÀI HÌNH):** Khi đăng bài **hình ảnh** trên Facebook, **chọn nhiều ảnh (các dáng/góc chụp khác nhau) của CÙNG MỘT MÀU ÁO** trong `output/<ma_sp>/` để đăng thành 1 bộ ảnh đồng nhất (không trộn lẫn nhiều màu khác nhau trong cùng 1 bài ảnh, và không đăng lẻ 1 tấm nếu màu đó có nhiều ảnh). Khi upload qua `chrome-devtools/upload_file`, truyền toàn bộ mảng `filePaths` các ảnh cùng màu đó cùng lúc.
2. **Tra cứu đúng `shopee_url`** từ `social/shopee-links.csv` theo `ma_sp` + `loai_link`.
3. **Viết nội dung chuẩn từng nền tảng:**
   - **Pinterest:**
     - `title`: Tối đa **100 ký tự**, viết **thu hút, giàu cảm xúc & đánh trúng lợi ích** (sáng da, hack dáng gọn eo, không bị dừ, ăn ảnh du xuân/đi lễ, tạo tò mò chọn màu), lồng ghép từ khoá tìm kiếm tự nhiên và để mã SP gọn trong ngoặc cuối tiêu đề. Tránh viết khô khan kiểu tên kho hàng.
     - `caption` (Description): **200–500 ký tự**, mô tả chất liệu/phom dáng/dịp mặc + từ khoá phụ + lời kêu gọi bấm link mua trên Shopee, **kèm 5–6 hashtag liên quan ở cuối mô tả** (đa dạng theo từng mẫu, không copy y hệt nhau).
     - `topics_hashtags`: 3–5 chủ đề liên quan (để chọn trong mục *Tagged topics* nếu có).
     - `first_comment`: để trống.
   - **Facebook:**
     - `title`: để trống (hoặc ghi chú ngắn nội bộ).
     - `caption`: Mở đầu bằng **câu hook dừng lướt** (đặt câu hỏi chọn màu, phá định kiến *"ai bảo mặc áo bà ba bị dừ?"*, nhấn điểm ăn tiền như *"mặc cả ngày không nhăn"*, *"sáng bừng khung hình"*), tiếp theo mô tả chất liệu/phom, gợi ý dịp mặc và CTA rõ ràng (*"Link Shopee trong bình luận nha chị em"*). **Không đặt link Shopee trong caption chính.**
     - `first_comment`: **Bắt buộc gắn link Shopee trong bình luận** (bình luận đầu tiên) để tránh giảm reach bài chính (ví dụ: *"Link đặt mua Áo lẻ A001: https://s.shpe.vn/..."* — kèm cả 2 link Áo lẻ & Bộ).
     - `topics_hashtags`: **6–7 hashtag đa dạng cuối caption** (xoay vòng các nhóm hashtag theo chất liệu, dịp mặc, phong cách, Shopee như `#aobabacachtan`, `#aobabaduxuan`, `#aobabadile`, `#chupanhaobaba`, `#thoitrangviet`, `#shopeevn`, `#macdep`, `#thaongocfashion`, mã SP...). Tránh lặp y hệt một bộ hashtag cho mọi bài.
4. **Phân bổ `schedule_time`:**
   - Định dạng `YYYY-MM-DD HH:mm` (giờ VN).
   - **Tần suất mặc định:** **2 bài/ngày** (hình hoặc video), ưu tiên khung **09:00 sáng** (bài 1 lúc `09:00`, bài 2 lúc `09:30` để không trùng phút trên cùng nền tảng).
   - Pinterest Business chỉ cho hẹn lịch trước tối đa **30 ngày** và tối đa **100 Pin** đang chờ lịch.
   - Không xếp trùng giờ nhiều bài trên cùng một nền tảng; khung giờ gợi ý: `09:00`, `12:00`, `19:30`, `20:00`.
5. Lưu toàn bộ lô bài vào `social/lich-dang-bai.md` với `trang_thai = cho_duyet`.

---

## Bước 2: CỔNG PHÊ DUYỆT BẮT BUỘC

Trước khi mở trình duyệt để lên lịch, **bắt buộc** trình bày toàn bộ danh sách bài ở trạng thái `cho_duyet` cho người dùng duyệt:

1. Hiển thị bảng tóm tắt gọn, đầy đủ:
   `Mã bài | Nền tảng | Mã SP | Ảnh/Video (link file + link mở thư mục) | Tiêu đề / Hook | Link Shopee | Board / Page | Giờ lên lịch`
   - **Bắt buộc gắn link bấm được (`file://`)** tới **đúng file ảnh/video** VÀ **thư mục chứa file đó** (ví dụ: `[ao-do-1.jpg](file:///Users/ggj/MyWork/my-video-flows/output/A001/ao-do-1.jpg)` · `[Mở thư mục](file:///Users/ggj/MyWork/my-video-flows/output/A001)`) để người dùng bấm xem trực tiếp trước khi duyệt.
2. Kèm chi tiết `caption` và `first_comment` (nếu có) để người dùng đọc và sửa câu chữ nếu muốn.
3. Hỏi xác nhận rõ ràng:
   - Người dùng có thể **duyệt tất cả**, **duyệt theo mã bài** (ví dụ: `PIN-001` đến `PIN-005`), hoặc **yêu cầu chỉnh sửa** ảnh/caption/giờ đăng.
4. **Dừng lại và chờ phản hồi.**
5. Chỉ sau khi người dùng xác nhận duyệt:
   - Cập nhật `trang_thai = da_duyet` cho **đúng các bài được duyệt** trong `social/lich-dang-bai.md`.
   - Tuyệt đối không đổi trạng thái hay chạy các bài chưa được duyệt.

---

## Bước 3: Thực thi lên lịch qua trình duyệt (chỉ chạy bài `da_duyet`)

**Dùng trực tiếp MCP `chrome-devtools`** (`list_pages`, `take_snapshot`, `upload_file`, `fill`, `click`) từ cấu hình `~/.gemini/config/mcp_config.json` (đã có `--workspace=/Users/ggj/MyWork/my-video-flows` nên upload file ảnh/video trực tiếp được 100%, không bị lỗi quyền như browser subagent).

### 3A. Luồng đăng Pinterest (Tài khoản Cá nhân `thaongocfashion` — KHÔNG chuyển sang Business)
1. Truy cập `https://www.pinterest.com/pin-creation-tool/`.
2. Kiểm tra đã đăng nhập đúng tài khoản **`thaongocfashion`** chưa (tránh nhầm `thotrntng`). Nếu chưa đăng nhập hoặc gặp CAPTCHA → dừng và báo người dùng thao tác.
3. Với mỗi bài `pinterest` có `trang_thai = da_duyet` (đến giờ đăng theo `schedule_time` hoặc người dùng yêu cầu đăng ngay):
   - Upload file từ `media_path` bằng `chrome-devtools/upload_file`.
   - Điền **Tiêu đề** (`title`), **Mô tả** (`caption` đã gồm hashtag), **Liên kết** (`shopee_url`).
   - Chọn đúng **Bảng** (`Áo Bà Ba`).
   - Chọn **Chủ đề được gắn thẻ** (nếu khớp từ khoá trong `topics_hashtags`).
   - **BẮT BUỘC bật nhãn AI:** Tích checkbox **`Đánh dấu là đã được sửa đổi bằng AI`** (và tích luôn ô con **`Ghim này có một người hoặc giọng nói được tạo bằng AI`** nếu ảnh/video có người mẫu AI).
   - Chờ chữ *"Đã lưu thay đổi!"* → bấm **Đăng** (tài khoản Cá nhân không có nút *Đăng sau*, nên việc đúng giờ `09:00` / `09:30` hàng ngày được điều khiển bằng lịch chạy tự động `/schedule` hoặc khi người dùng yêu cầu).
   - Chờ thông báo *"Ghim của bạn đã được đăng!"*, lấy link Pin vừa tạo lưu vào `ghi_chu` và cập nhật `trang_thai = da_dang`.

### 3B. Luồng đăng & thả bình luận link Shopee trên Facebook (Meta Business Suite + Trang `thaongocthoitrang`)
1. Truy cập `https://business.facebook.com/latest/composer?asset_id=1247879875083697` (Fanpage **Thảo Ngọc Fashion**).
2. Kiểm tra đã đăng nhập và chỉ chọn đúng Fanpage **Thảo Ngọc Fashion** (không tích nhầm Instagram). Nếu yêu cầu đăng nhập/2FA/CAPTCHA → dừng và báo người dùng.
3. Với mỗi bài `facebook` có `trang_thai = da_duyet`:
   - Upload ảnh/video từ `media_path` bằng `chrome-devtools/upload_file` *(nếu là bài ảnh gồm nhiều tấm cùng màu áo, truyền toàn bộ mảng `filePaths` của bộ ảnh đó trong 1 lần gọi `upload_file`)*.
   - **Điền nội dung `caption` (kèm `topics_hashtags` cuối bài, KHÔNG đặt link Shopee trong caption):** BẮT BUỘC `click` vào ô văn bản rồi dùng **`type_text`** (tuyệt đối không dùng `fill` vì trình soạn thảo Lexical của Meta Business Suite có thể không lưu text), và **kiểm tra khung *Xem trước trên Bảng feed Facebook*** đã hiện đủ caption + hashtag trước khi bấm Đăng/Lên lịch.
   - **Xử lý bật nhãn AI + đăng & tự động thả bình luận gắn link Shopee:**
     - **Bật nhãn AI:** Nếu Meta Business Suite composer có công tắc **`Thêm nhãn AI`** (trong *Tính năng khác* / *Chi tiết bài viết*), bật ngay trước khi đăng/lên lịch. Nếu composer không có công tắc này, **bắt buộc bật `Thêm nhãn AI`** qua *Chỉnh sửa bài viết → bật `Thêm nhãn AI` → Lưu* trên `https://www.facebook.com/thaongocthoitrang` ngay khi bài lên sóng (cùng lúc thả bình luận link Shopee).
     - **Bài 1 trong ngày (khung `09:00`):** Tắt công tắc *Đặt ngày và giờ* → bấm **Đăng** trực tiếp. Chờ ~15 giây cho bài lên sóng → mở `https://www.facebook.com/thaongocthoitrang` → **bật `Thêm nhãn AI`** (nếu chưa bật được lúc tạo bài) + **kiểm tra ô bình luận đúng chữ `"Bình luận dưới tên Thảo Ngọc Fashion"`** (nếu đang ở nick cá nhân `Trần Tăng Thảo` thì dừng báo người dùng chuyển sang Trang, không bình luận bằng nick cá nhân) → `click` vào ô bình luận của Bài 1, dùng `type_text` nhập 1 dòng gọn chứa cả 2 link Shopee (không dùng `\n` vì `Enter` sẽ gửi sớm) kèm `submitKey: "Enter"` để gửi bình luận ngay lập tức!
     - **Bài 2 trong ngày (khung `09:30`):** Bật *Đặt ngày và giờ* → chọn đúng ngày hôm nay lúc `09:30` → bấm **Lên lịch**. **Ngay sau khi lên lịch thành công, BẮT BUỘC gọi công cụ `schedule` (one-shot timer `DurationSeconds`) hẹn đúng lúc `09:33`** để tự động quay lại `https://www.facebook.com/thaongocthoitrang`, **bật `Thêm nhãn AI`** (nếu chưa bật được lúc lên lịch), kiểm tra đúng vai trò `"Bình luận dưới tên Thảo Ngọc Fashion"`, thả bình luận gắn 2 link Shopee cho Bài 2 và cập nhật `social/lich-dang-bai.md`!

---

## Bước 4: Xác minh bài thật, cập nhật sổ theo dõi & Báo cáo kết quả

1. **Xác minh bài thật sau khi đăng (BẮT BUỘC):**
   - **Pinterest:** Xác nhận *"Ghim của bạn đã được đăng!"* và lưu lại link Pin thật (`https://www.pinterest.com/pin/...`).
   - **Facebook:** Tải lại/kiểm tra trực tiếp trên `https://www.facebook.com/thaongocthoitrang` xác nhận bài đã có **đủ caption + ảnh/video + nhãn AI (`Nội dung AI`) + bình luận gắn 2 link Shopee dưới tên Thảo Ngọc Fashion** (không bị mất caption, thiếu nhãn AI hay sót bình luận).
2. Cập nhật ngay `social/lich-dang-bai.md`:
   - Bài đã đăng + có đủ bình luận link Shopee (với FB): `trang_thai = da_dang`, ghi link bài thật vào `ghi_chu`.
   - Bài đang chờ hẹn giờ `09:30` (đã đặt timer `09:33` thả bình luận): `trang_thai = da_len_lich`, sau khi timer `09:33` thả bình luận xong mới chuyển sang `da_dang`.
   - Bài thất bại: `trang_thai = loi`, ghi rõ lý do lỗi vào `ghi_chu`.
3. Gửi báo cáo ngắn gọn cho người dùng kèm **link bài thật** trên Pinterest và Facebook.
