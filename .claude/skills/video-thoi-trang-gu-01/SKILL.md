---
name: video-thoi-trang-gu-01
description: Dựng reel thời trang 9:16 "có gu" khoảng 18 giây trong CapCut từ các clip người mẫu có sẵn - xoá watermark, hook cắt nhanh, nhạc bung đúng lúc người mẫu bước ra, làm chậm mượt 0,75x, chữ mô tả kiểu tạp chí, logo shop, khung kết hai màu khung vòm kèm CTA, rồi nén file xuất. Dùng khi người dùng nói "dựng reel gu 01", "làm video như video A009", "video thời trang có gu", "ghép clip thành video bán hàng có chữ, logo, CTA", "video cho áo này giống mẫu trước", hoặc muốn chỉnh clip áo (Flow, Gemini, quay thật) thành video TikTok/Reels trong CapCut, kể cả khi họ không nhắc tên skill.
---

# Video thời trang gu 01

Công thức này rút từ video `A009-reel-fashion-beat` mà người dùng đã duyệt và xuất.
Đầu ra là một draft CapCut còn sửa được (chữ, cảnh, nhạc), không phải file mp4 đóng cứng.

## Cần có

- Clip dọc 9:16 của người mẫu, tốt nhất mỗi màu áo vài kiểu: toàn thân đi tới, nửa người, cận mặt, thấy rõ thân áo.
- Một bài nhạc, logo shop, tên màu áo.
- macOS, `ffmpeg`, CapCut, và một draft CapCut làm khung (`template_draft`) có 2 track video (clip + ảnh logo), 1 track chữ, 1 track nhạc.
- Python với thư viện:

```bash
python3 -m venv ~/.venvs/video-gu && ~/.venvs/video-gu/bin/pip install numpy pillow librosa opencv-python-headless
```

Thiếu clip, nhạc hoặc tên màu thì hỏi một lần.
Không bịa chất liệu, giá, size: chỉ viết điều nhìn thấy trên áo hoặc người dùng nói.

## Quy trình

Gọi `PY=~/.venvs/video-gu/bin/python` và `S=.claude/skills/video-thoi-trang-gu-01/scripts`.

1. **Xem clip.** Tách bảng khung hình (`ffmpeg -vf "fps=2,scale=180:320,tile=8x4"`) và xem bằng Read trước khi chọn cảnh.
2. **Xoá watermark** nếu clip có dấu mờ đứng yên (dấu sao Gemini ở góc dưới phải):
   `$PY $S/dewatermark.py <thư_mục_sạch> clip1.mp4 clip2.mp4`, rồi xem `kiem-watermark.png`.
   Nếu clip Flow upscaled `1080×1920` vẫn còn lõi sao ở giữa sau `dewatermark.py`, dùng `ffmpeg -vf "delogo=x=852:y=1698:w=96:h=96"` (hoặc `x=568:y=1132:w=64:h=64` với clip `720×1280`), giữ nguyên color tags gốc.
   Chỉ làm với clip của chính người dùng, không xoá watermark của người khác.
   Dấu ẩn SynthID vẫn còn, nhắc người dùng gắn nhãn AI nếu nền tảng yêu cầu.
3. **Dò nhịp:** `$PY $S/beats.py <nhạc> <assets_dir>/beats.json`.
   Chọn `drop_time` trong các gợi ý, là chỗ nhạc bung.
4. **Viết config** bằng cách chép `references/config.example.json` rồi sửa. Đường dẫn tương đối tính từ thư mục chứa config.
5. **Sửa đè trên cùng 1 version draft:** Khi chỉnh sửa lại draft đã dựng (đổi clip, đổi chữ, đổi nhạc), **giữ nguyên `name` và `assets_dir` hiện tại** để ghi đè trực tiếp, **không tạo thêm version mới** (`-v2`, `-v3`) hay thư mục assets dư thừa. Nhắc người dùng đóng project đó trong CapCut trước khi chạy lại `build.py`.
6. **Dựng:** `$PY $S/build.py config.json`.
   Script tự làm chậm, chỉnh màu, dựng khung kết, logo, chữ, nhạc và báo lỗi nếu cảnh lẹm qua điểm cắt trong clip.
7. **Soát** `kiem-khung.jpg`, rồi mở draft trong CapCut và xem vài mốc.
   Draft chưa hiện trong danh sách thì khởi động lại CapCut.
8. **Xuất:** người dùng bấm Export (1080P, 24fps) vào thư mục sản phẩm. Điều khiển giao diện để xuất hay thất bại.
9. **Nén** khi được yêu cầu: `$S/compress.sh <video.mp4>`, thường giảm còn khoảng một nửa.

## Cấu trúc video (27 nhịp,)

| Nhịp  | Phần  | Hình                                                                 | Chữ                                    |
| ----- | ----- | -------------------------------------------------------------------- | -------------------------------------- |
| 0-4   | Hook  | 2 cảnh cận, cắt thẳng: mặt rồi thân vải                              | Tên sản phẩm + câu hỏi gợi tò mò       |
| 4-13  | Màu 1 | Nhạc bung: loé trắng, punch zoom, người mẫu bước ra. 3 cảnh x 3 nhịp | Mỗi cảnh một ý: chất vải, phom, màu    |
| 13-22 | Màu 2 | 3 cảnh: toàn thân, cận chi tiết, nhìn nghiêng                        | Màu, chi tiết, cách phối               |
| 22-27 | Kết   | Nền kem, 2 khung vòm đặt cạnh nhau                                   | Logo, tên màu, nút CTA, dòng hướng dẫn |

Chỉ một màu áo thì 2 khung vòm dùng hai dáng khác nhau, nhãn ghi theo dáng.

## Quy tắc gu (mỗi quy tắc đến từ một lần người dùng chê)

- **Tốc độ:** người mẫu 0,75x, nội suy khung hình sẵn trong file nên trên CapCut vẫn là 1x. Mỗi cảnh khoảng 2s. Bản 1x với cảnh 0,7-1,4s bị chê "nhanh".
- **Không tự ý cắt video:** Giữ nguyên trọn vẹn thời lượng các clip người mẫu đã cung cấp, **tuyệt đối không tự ý cắt ngắn hay xén bớt clip** để ép nhịp. Chỉ cắt clip (ví dụ bỏ đoạn lỗi tay/lỗi hình hoặc rút ngắn) khi người dùng yêu cầu rõ ràng.
- **Nhịp:** cắt đúng nhịp, chỉ một cú punch zoom lúc nhạc bung. Zoom giật mỗi nhịp gây mệt.
- **Chuyển cảnh:** hook cắt thẳng, từ lúc nhạc bung dùng "Nhòe sáng" 0,5s. Đặt nó giữa hai cảnh hook sẽ loé trắng che mất áo.
- **Không có đoạn người mẫu chào hoặc vẫy tay** ở cuối, người dùng không thích.
- **Thoáng:** mỗi tầng một việc. Khung kết xếp logo, ảnh, tên màu, nút, dòng phụ từ trên xuống, không đè nhau. Bản logo đè ảnh và nút che tên màu bị chê "chật chội".
- **Chữ (chuẩn đồng nhất theo `ao-ba-ba-gam-hoa-nhi-1215-mau9-v4`):**
  - Tiêu đề Hook & tiêu đề các cảnh: `STIXTwoText-Italic.ttf` (trắng `#FFFFFF`; Hook cỡ `14`, tiêu đề cảnh cỡ `20` — hạ xuống `18` nếu dài hơn 15 ký tự).
  - Dòng phụ Hook: `STIXTwoMath.otf` cỡ `12`, màu kem `#FFE8D1` (tự ngắt xuống 2 dòng nếu dài quá ~22 ký tự để không tràn mép).
  - Dòng phụ các cảnh: `Georgia.ttf` in hoa cỡ `9`, màu kem `#FFE8D1`, ngắn hơn khoảng 25 ký tự. Font đủ dấu tiếng Việt.
  - **Viền (Border) & Bóng đổ (Shadow) bắt buộc** cho toàn bộ tiêu đề + dòng phụ (trừ chữ trên khung kết): viền màu nâu rượu vang `#573131` (`width: 0.055`, `alpha: 1.0`) + bóng đổ `#14090c` (`alpha: 0.55`, `distance: 4.0`, `smoothing: 0.6`, `angle: -45`), ghi đồng bộ cả trong `content.styles[0]` lẫn thuộc tính top-level (`border_width`, `border_color`, `border_alpha`, `has_shadow`) để CapCut hiển thị rõ trên mọi nền sáng.
- **Logo:** trắng nhỏ góc trên phải khi chạy cảnh (đáy màn hình bị caption che), đậm giữa mép trên ở khung kết.
- **Cận thân áo:** zoom khoảng 1,9 và `y` khoảng 0,7 (dương là đẩy hình lên). Soát để không còn cằm hay môi ở mép trên.
- **Màu:** giữ đúng màu áo thật (đặt `grade: false` nếu clip đã chuẩn màu). Khi màu áo trong clip lệch so với ảnh gốc, **không kéo hue/HSV thủ công** (dễ làm lệch tông sang cam/đỏ); hãy tạo lại clip trên Flow từ ảnh gốc kèm khóa giữ nguyên sắc độ/độ sáng (`zero desaturation, zero fading, zero color shift`).
- **Thứ tự màu mạch lạc:** Với video 2 màu, chạy hết trọn bộ **Màu 1 (kể cả 2 cảnh Hook)** rồi mới bắt đầu xuất hiện **Màu 2** — không xen Màu 2 vào giữa phần Hook.
- **Logo che góc watermark (khi clip có vệt làm mờ góc dưới phải):** Nếu người dùng muốn che gọn vùng xóa watermark góc dưới phải (`x=835..995, y=1675..1850`), bỏ logo góc trên phải và thay `logo-corner.png` bằng thẻ logo bo góc của shop đặt đè chính xác lên góc dưới phải (`cx=915, cy=1762`).

## Config

- `beats`: `[nhịp_đầu, nhịp_cuối]`, các cảnh nối liền nhau từ 0 tới đầu khung kết.
- `in`: giây bắt đầu lấy trong clip nguồn. Độ dài lấy tự tính theo nhịp và `speed`.
- `zoom`: `[đầu, cuối]`, đổi nhẹ để cảnh có chuyển động. `y`: dịch dọc, giữ `|y|` nhỏ hơn `zoom - 1` để không hở viền đen.
- `grade`: mặc định `true`. Đặt `false` khi clip đã được chỉnh màu sẵn, để giữ đúng màu áo.
- `scrim`: độ đậm dải tối đỡ chữ, mặc định `1.0`. Dải này làm sẫm thân áo ở cảnh cận, người dùng cần đúng màu áo thì đặt `0`.
- `transitions`: tuỳ chọn, mỗi chỗ cắt một mục `{"id": effect_id, "duration": giây}` hoặc `null`. Dùng khi người dùng muốn thấy chuyển cảnh rõ hơn mặc định. Chỉ dùng được hiệu ứng đã có trong một draft trên máy.
- `end_card.style`: `arch` (mặc định, hai khung vòm đặt cạnh nhau) hoặc `stack` (hai tấm ảnh in nghiêng trượt vào lần lượt, tên màu nằm trên ảnh). Người dùng chê khung chia đôi thì dùng `stack`.
- `hook.size`: cỡ chữ tiêu đề mở đầu, mặc định 17. Tiêu đề dài hơn khoảng 14 ký tự thì hạ xuống để giữ một dòng.
- `drop_beat`: nhịp mà nhạc bung, thường là 4.
- `step`: số pulse dò được cho một nhịp dựng, `beats.py` gợi ý.

## Khi báo kết quả

Nói rõ tên draft, độ dài, đoạn nhạc, và điều chưa kiểm được (agent không nghe được nhạc).
Nhắc một lần: nhạc có bản quyền có thể bị TikTok hoặc Reels tắt tiếng.
Câu mô tả công dụng ("tôn eo", "tôn da") để người dùng duyệt trước khi đăng.
