---
name: shopee-anh-bia-ghep-doi
description: Ghép hai ảnh người mẫu cùng dáng, hai màu áo khác nhau, thành một ảnh bìa Shopee 1:1 (ảnh ghép đôi trái/phải) - hai nửa liền nhau không vạch giữa, không cắt tay người mẫu, logo viên nang giữa mép trên, chữ tag không nền ở dưới. Dùng khi người dùng nói "ghép 2 hình", "ảnh ghép", "ảnh bìa 2 màu", "vàng + đỏ cam", "chọn 2 hình đẹp nhất để ghép".
---

# Ảnh bìa ghép đôi 2 màu (1:1)

Mục tiêu: một ảnh bìa cho thấy cùng một mẫu áo ở hai màu, đặt cạnh nhau để khách so màu ngay trong ô tìm kiếm.
Mỗi màu một ảnh riêng (thẻ trắng hoặc `plain`) thuộc skill `shopee-anh-bia-thoi-trang`, không thuộc skill này.

## Đầu vào
- Hai ảnh người mẫu **cùng dáng, cùng khung hình**, mỗi ảnh một màu áo (ảnh vuông, nên là bản đã xoá watermark).
- Thứ tự màu do người dùng nói ("vàng đứng trước đỏ" = vàng bên trái). Chưa nói thì hỏi.
- Dòng chữ tag: lấy nguyên văn từ người dùng hoặc ảnh tham khảo, không tự bịa thông số chất liệu, size, giá.

## Chọn 2 ảnh
1. Xem hết các ảnh của hai màu (lưới thu nhỏ).
2. Chọn cặp **cùng dáng**: cùng hướng đầu, cùng tay đặt đâu (chống hông, chạm cằm, nắm gấu áo...). Cặp lệch dáng nhìn như hai người khác nhau.
3. Ưu tiên dáng **gọn, tay sát người**: tay giang rộng (chống hông khuỷu ra ngoài, chào) không lọt dải 600px mà không cắt tay.
4. Mặt rõ, cười hoặc nhìn thẳng, áo thấy rõ hoa văn và eo.

## Quy chuẩn bắt buộc
- Ảnh vuông **2048x2048 (2K)** mặc định (đổi bằng `"size"` trong config), mỗi nửa là dải 1:2 (1024x2048) cắt từ **toàn bộ chiều cao** ảnh nguồn, canh theo mask người. Nguồn phải cao >= 2048px, nhỏ hơn thì script cảnh báo (ảnh bị phóng to nên mềm).
- **Hai nửa liền sát nhau: không vạch trắng, không khoảng hở, không đường kẻ giữa.**
- **Tuyệt đối không cắt đứt tay người mẫu.** Script đo mask người, tay chạm mép dải (< 10px) thì báo lỗi và không ghi file: chọn cặp ảnh khác dáng gọn hơn.
- **Không bù phần thiếu bằng ảnh lật hay làm mờ** (đã thử: chân bị nhoè, đỉnh đầu bị lật ngược). Ảnh nguồn không đủ cao/rộng thì đổi ảnh, không vá.
- Logo: viên nang trắng giữa mép trên (y 10-114 trên lưới 1200, tự co theo size): dấu tròn "tn" + tên shop. Không chạm vùng nhãn Shopee 01 và 03.
- Chữ tag không nền, căn giữa ở dưới, trắng + bóng đổ mềm, dòng nhấn (`*`) màu vàng `#FFB822` to nhất. Phía dưới ảnh được tối nhẹ để chữ đọc được trên quần sáng.
- Font: Avenir Next Condensed Demi Bold (đủ dấu tiếng Việt), tên shop Avenir Next Bold. Không dùng font thiếu glyph (xem skill `shopee-anh-bia-thoi-trang`).
- Xuất JPG quality 92, subsampling 4:4:4.

## Cách chạy
1. Cần model tách người (`u2net_human_seg.onnx`) và `onnxruntime`, `opencv-python-headless`, `numpy`, `pillow` trong môi trường Python (dùng venv riêng, không cài vào Python hệ thống).
2. Viết config JSON theo docstring đầu `scripts/ghep_doi.py` (`left`, `right`, `lines`, `brand`, `outdir`).
3. Chạy: `python3 -I <thư mục skill>/scripts/ghep_doi.py cfg.json`.
4. Xem ảnh cuối: kiểm tra giữa ảnh không có vệt sáng, tay hai bên còn nguyên, chữ không đè mặt, bàn tay nắm gấu áo không chạm dòng chữ đầu (nếu chạm thì đổi cặp ảnh hoặc đổi dáng).
5. Thu ảnh về 188px để kiểm tra chữ còn đọc được, rồi gửi bằng SendUserFile. Tên file dạng `bia-shopee-<sp>-<mau1>-<mau2>.jpg`.

## Giới hạn đã biết
- Chỉ ra 1:1. Khung 3:4 (hai dải 600x1600) cần ảnh nguồn dọc, ảnh vuông phải cắt hẹp và mất khuỷu tay.
- Phần chân bị cắt ở đùi theo ảnh nguồn; chữ nằm đè lên phần quần.
- Nền hai nửa hơi khác độ sáng thì vẫn ghép thẳng, không làm mờ đường nối (làm mờ sẽ ghost tay).
