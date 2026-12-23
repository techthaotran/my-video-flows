---
name: shopee-anh-bia-ghep-doi
description: Ghép hai ảnh người mẫu cùng dáng, hai màu áo khác nhau (từ ảnh nguồn 3:4 hoặc 1:1) thành một ảnh bìa Shopee 1:1 liền mạch không vạch giữa, không cắt tay người mẫu, căn thẳng hàng mắt–vai–gấu áo hai bên, gắn logo viên nang `tn THẢO NGỌC` giữa mép trên (trích trực tiếp từ `assets/logo-thao-ngoc.jpg`), tuỳ chọn không chữ đáy hoặc có chữ tag. Dùng khi người dùng nói "ghép 2 hình", "ảnh ghép", "ảnh bìa 2 màu", "chọn 2 hình đẹp nhất để ghép thành ảnh bìa".
---

# Ảnh bìa ghép đôi 2 màu (1:1 — Độc lập hoàn toàn)

Mục tiêu: một ảnh bìa 1:1 cho thấy cùng một mẫu áo ở hai màu, đặt cạnh nhau liền mạch để khách so màu ngay trong ô tìm kiếm Shopee (`188px` trên điện thoại).

## Đầu vào
- Hai ảnh người mẫu **cùng dáng, cùng khung hình** (nguồn `3:4` như `1200×1600`/`1792×2400` hoặc `1:1`, đã xoá watermark).
- Thứ tự màu trái/phải (VD: Hồng Phấn trái – Xanh Cốm phải). Nếu người dùng chưa nói và không có quy ước từ bộ cũ thì hỏi hoặc chọn màu chủ lực bên trái.
- Chữ tag ở đáy: **mặc định không chèn chữ đáy (`lines: []`, chỉ logo viên nang giữa mép trên cho gọn sang)** trừ khi người dùng cung cấp nguyên văn dòng chữ tag; không tự bịa thông số chất liệu, size, giá.

## Chọn 2 ảnh đẹp nhất
1. Xem hết các ảnh của hai màu.
2. Chọn cặp **cùng dáng & cùng bối cảnh**: cùng góc máy trung cảnh (trên đầu gối/đùi), cùng hướng mặt, cùng tay đặt gọn sát người (VD: cặp Hero cầm quạt trước eo `H1 + X1`).
3. Ưu tiên dáng **gọn, tay sát người** để cắt dải `1:2` không bị cắt khuỷu tay hay đạo cụ.
4. Mặt rõ, cười tự nhiên, nền tương phản cao giúp cả 2 màu áo nổi bật ở ô `188px`.

## Quy chuẩn bắt buộc
- Xuất **1:1 (`1200×1200` mặc định, hoặc `2048×2048` qua `"size"`)**, JPG quality 92 progressive (`< 600 KB` ở `1200×1200`), subsampling 4:4:4.
- **Hai nửa liền sát nhau:** không vạch trắng, không khoảng hở, không đường kẻ giữa.
- **Căn thẳng hàng 2 bên:** nếu đầu/vai một bên hơi nhỏ hoặc thấp hơn bên kia (chênh ~5–12%), dùng `left_zoom` / `right_zoom` và `left_y` / `right_y` trong config để căn mắt, vai và gấu áo thẳng hàng như ảnh chụp đôi thực thụ.
- **Tuyệt đối không cắt đứt khuỷu tay hay phụ kiện**; không vá nền bằng ảnh lật hay làm mờ.
- **Logo viên nang trắng giữa mép trên:** trích trực tiếp dấu tròn `tn` + chữ `THẢO NGỌC` từ `assets/logo-thao-ngoc.jpg` (đúng 100% font thương hiệu, không phụ thuộc font rời), đặt giữa mép trên né hoàn toàn góc nhãn Shopee Mall/Yêu thích và Voucher.
- Khi có `lines`: chữ tag không nền, căn giữa ở đáy, trắng + bóng đổ mềm, dòng nhấn (`*`) màu vàng `#FFB822` to nhất, tự tối nhẹ dải đáy để chữ rõ trên quần sáng. Font tiếng Việt: Avenir Next Condensed Demi Bold.

## Cách chạy (`scripts/ghep_doi.py` — chạy độc lập, không cần `shopee_thumb`)
1. Viết file config JSON theo docstring đầu [scripts/ghep_doi.py](./scripts/ghep_doi.py) (`left`, `right`, `out`, `outdir`, tuỳ chọn `size`, `lines`, `logo`, `left_xc`/`right_xc`, `left_zoom`/`right_zoom`, `left_y`/`right_y`).
2. Chạy bằng venv có Pillow + numpy (chỉ cần `onnxruntime`/`u2net` khi bật `auto_center: true` — mặc định hỗ trợ căn trực tiếp theo tọa độ hoặc auto-center):
   ```bash
   /Users/ggj/.venvs/video-gu/bin/python3 .claude/skills/shopee-anh-bia-ghep-doi/scripts/ghep_doi.py cfg.json
   ```
3. Mở xem ảnh kết quả ở độ phân giải cao **và** kiểm tra bản thu nhỏ `188×188` (`--check188`) để xác nhận: không cắt tay/quạt, đầu–mắt–vai–gấu áo 2 bên thẳng hàng, đường nối tự nhiên, logo rõ nét trên điện thoại.
4. Tên file chuẩn khi lưu vào bộ đăng Shopee: `01-bia-ghep-doi-<mau1>-<mau2>.jpg` (hoặc `bia-shopee-<sp>-<mau1>-<mau2>.jpg`).
