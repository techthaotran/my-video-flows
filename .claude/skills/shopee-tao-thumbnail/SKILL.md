---
name: shopee-tao-thumbnail
description: Tạo bộ ảnh thumbnail đăng Shopee (3:4 hoặc 1:1) từ ảnh người mẫu có sẵn bằng cách lập shot list theo vai trò chốt đơn, tạo dáng mới, đổi background và phối phụ kiện đồng bộ từ thư viện `assets/` qua `image-generator` (hoặc dự phòng Google Flow `Nano Banana 2.1`), kèm hậu kiểm màu/tỷ lệ, xoá watermark đa ảnh, nén chuẩn `1200×1600` và đánh số thứ tự đăng Shopee. TUYỆT ĐỐI KHÔNG mô tả trang phục bằng chữ trong prompt AI — chỉ khóa tham chiếu ảnh gốc để giữ nguyên 100% màu sắc, chất liệu, hoa văn, phom dáng, cổ áo, tay áo, túi áo và đúng số lượng/vị trí nút áo không bị biến dạng. Dùng khi người dùng gửi ảnh mẫu và yêu cầu tạo thumbnail Shopee, đổi dáng chụp, đổi bối cảnh/background, phối phụ kiện hoặc hậu kỳ (xoá watermark, nén, đánh số thứ tự đăng Shopee).
---


# Tạo Thumbnail Shopee (Tạo Dáng · Đổi Background · Phối Phụ Kiện · Hậu Kỳ)

Skill dùng để biến ảnh mẫu người dùng gửi thành bộ ảnh thumbnail thời trang đăng Shopee (`3:4` mặc định hoặc `1:1`) bằng cách **tạo dáng tự nhiên hơn, đổi background sang trọng, phối phụ kiện đồng bộ và hậu kỳ sạch chuẩn đăng Shopee** — trong khi giữ nguyên tuyệt đối trang phục gốc.

---

## 1. Quy tắc bất di bất dịch (BẮT BUỘC TUÂN THỦ)

### A. TUYỆT ĐỐI KHÔNG mô tả trang phục trong prompt AI

- **CẤM** viết bất kỳ mô tả nào về quần áo của người mẫu trong prompt gửi AI: không gọi tên màu áo/màu quần, không tả chất liệu vải (lụa, gấm, voan...), không tả họa tiết/hoa văn, không tả số lượng hay kiểu nút, không tả kiểu cổ/tay áo/túi áo/độ dài tà áo.
- **Lý do:** Khi có chữ mô tả trang phục, AI sẽ tự vẽ lại trang phục theo văn bản thay vì sao chép nguyên bản từ ảnh mẫu -> gây lệch màu, thiếu/thừa nút áo, mất túi, đổi vân vải hoặc biến dạng phom.
- **Cách làm đúng:** Chỉ dùng lệnh **khóa tham chiếu ảnh gốc** — yêu cầu AI giữ nguyên 100% người mẫu và toàn bộ trang phục từ Ảnh Tham Chiếu 1 mà không chỉnh sửa, không đổi màu, không thêm/bớt chi tiết hay làm biến dạng.
- **Rà soát trước khi gửi prompt:** Đọc lại toàn bộ prompt vừa viết và **xóa sạch** mọi từ ngữ vô tình mô tả quần áo trước khi tạo ảnh.


### B. Bảo toàn toàn vẹn trang phục, phụ kiện & tỷ lệ kiến trúc

- Giữ nguyên 100%: **màu sắc gốc, vân vải/họa tiết, phom dáng, cổ áo, tay áo, đường xẻ tà, túi áo, quần đi kèm và đúng số lượng + vị trí toàn bộ nút áo**.
- Không để ánh sáng bối cảnh tối/vàng làm xỉn hoặc ám màu trang phục; giữ quần/váy sáng màu hoàn toàn không xuyên thấu.
- **Không để tay hay phụ kiện che chi tiết ăn tiền:** Quạt xếp, túi xách đặt thấp ngang hông/đùi hoặc lệch bên để không che hàng nút và túi áo ở ảnh chính.
- **Dây chuyền / vòng cổ:** Nếu ảnh mẫu gốc **đã đeo sẵn dây chuyền**, mặc định **giữ nguyên 100% vòng cổ gốc** (`keep her exact original necklace unchanged — do not replace with pearls`). Chỉ thêm dây chuyền mảnh thả mềm cao hẳn trên xương quai xanh (phía trên viền cổ, không chạm nút đầu) khi cổ ảnh gốc để trống hoặc người dùng yêu cầu.
- **Vóc dáng, dáng chụp & làn da tự nhiên:** Khóa rõ vóc dáng mảnh mai Á Đông (`petite, very slender ~1.62m, 45kg, narrow shoulders, slim arms, visibly cinched waist`) cùng **form chiết eo ôm sát** từ ảnh gốc; ưu tiên ống kính **50mm lùi xa (15–18% headroom)**; dáng **editorial tự nhiên (nghiêng 25–30° chữ S, bước nhẹ nửa bước, chạm hoa/vén tóc, ánh mắt nhìn lệch off-camera)** thay vì đứng thẳng cứng nhìn trực diện camera; làn da có sắc ấm & chuyển khối sáng-tối tự nhiên hòa hợp ánh sáng nền (tuyệt đối không trắng bệt lóa sáng).
- **Khóa kết cấu áo dễ sai:** Với áo không có dải nẹp nổi, khóa rõ `flat seamless continuous front construction — ZERO vertical placket strip, ZERO raised seam line`. Với áo tay dài, khóa rõ `exact full wrist-length sleeves reaching all the way to her wrists — strictly DO NOT shorten sleeves`.
- **Tỷ lệ người – kiến trúc (ảnh toàn thân):** Khi đứng trước cửa gỗ/hiên nhà, **đỉnh đầu phải nằm rõ dưới xà ngang khung cửa**, có khoảng thoáng tự nhiên với mái hiên.
- **Đồng bộ phụ kiện cả bộ:** Khi làm nhiều ảnh hoặc nhiều màu cùng sản phẩm, giữ đồng bộ mẫu túi xách, giày dép (`assets/giay/`) và phong cách trang sức giữa các ảnh.


### C. Công cụ tạo ảnh & giới hạn kỹ thuật

- **Mặc định (`image-generator` / Nano Banana):** Theo `AGENTS.md`, ưu tiên gọi song song `image-generator` để tạo nhanh.
- **Giới hạn `maxItems: 3`:** Cả `image-generator` và `flow_generate` đều nhận tối đa **3 ảnh tham chiếu/lượt**.
  - Chọn 3 ảnh quan trọng nhất: Ảnh mẫu gốc (Ref 1) + Background (Ref 2) + Phụ kiện chính như túi/quạt/dây chuyền (Ref 3).
  - Nếu cần thêm giày/trang sức đã rõ kiểu dáng, ưu tiên **mô tả chi tiết phụ kiện đó ngay ở Lượt 1** (tuyệt đối chỉ mô tả phụ kiện, KHÔNG mô tả quần áo) để tránh phải chạy thêm Lượt 2 dễ làm trôi chi tiết tay áo/form eo.
- **Dự phòng Google Flow (`flow-mcp`, `model: "Nano Banana 2.1"`, 0 credit ảnh):**
  - Khi `image-generator` báo hết quota (`HTTP 429`), dừng retry, báo thời gian reset và hỏi người dùng có muốn chuyển sang Google Flow `Nano Banana 2.1` không.
  - Trước khi chạy trên Flow: gọi `flow_status` kiểm tra **đúng URL project** đang mở trong cửa sổ Chrome của `flow-mcp` và đảm bảo không vướng hàng đợi project khác.
  - **Tránh `CHARACTER LOCK` khi sửa lỗi trang phục:** Không truyền `asset:` đang bị lỗi kết cấu áo (nẹp nổi, ngắn tay...) làm Ref 1 vì `flow-mcp` tự gắn `CHARACTER LOCK` ép AI sao chép lại lỗi; hãy tạo lại trực tiếp từ ảnh mẫu gốc.
  - Giữ prompt gọn **~150–170 từ** (prompt quá dài dễ khiến nút Start generation bị disabled).
  - Chạy `download_quality: "original"` trước để kiểm tra QC nhanh; sau khi duyệt mới gọi `flow_download(quality="upscaled")` lấy bản 2K miễn phí.

---


## 2. Cấu trúc Shot List chuẩn bán hàng Shopee

Khi tạo bộ nhiều ảnh cho 1 hoặc nhiều màu (thường 2–5 ảnh/màu), mỗi ảnh phục vụ **1 vai trò chốt đơn riêng**:

| Vai trò                        | Khung hình (`3:4`) & Dáng chụp                                                      | Bối cảnh & Ánh sáng                                                                                             | Phụ kiện gợi ý                                                                 |
| :----------------------------- | :---------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------- |
| **1. Ảnh Bìa Hero**            | Trung cảnh 3/4 (trên đầu gối), đứng tự nhiên cầm quạt mở ngang hông dưới.           | Hành lang nhà gỗ cổ (`nha-co-xua-1.jpg`) nền trầm bật màu áo; điểm hoa mùa vụ tinh tế (bokeh).                  | Quạt xếp (`assets/quat/`) hợp tông + trang sức ngọc trai.                      |
| **2. Ảnh Chuẩn Màu Ban Ngày**  | Trung cảnh 3/4, chạm nhẹ miệng túi / nâng nhẹ mép tà khoe độ rũ vải.                | Hiên sáng / tre xanh (`hien-vuon-tre-trang-2.jpg`) ánh sáng ban ngày trung tính — chứng minh 100% màu vải thật. | Không cầm túi/quạt; chỉ đeo dây chuyền mảnh hoặc để trống.                     |
| **3. Ảnh Toàn Thân**           | Toàn thân từ đầu đến giày, đứng xoay vai nhẹ (tỷ lệ ~1m62, đầu nằm dưới khung cửa). | Cửa gỗ Indochine (`indochine-cua-go-2.jpg`) hoặc sân hiên mái ngói (`hanh-lang-ngoai-troi-2.jpg`).              | Túi xách (`assets/phu-kien/` hoặc ảnh khách gửi) + giày thật (`assets/giay/`). |
| **4. Ảnh Cận Nút / Editorial** | Đứng nghiêng 3/4 giơ quạt bên má, vuốt tóc chạm hoa, hoặc ngồi ghế gỗ quý phái.     | Nhà gỗ cổ (`nha-co-xua-3.jpg`) hoặc ghế Indochine (`indochine-ghe-go-3.jpg`).                                   | Quạt xếp hoặc túi đặt trên bàn trà; lộ trọn 100% hàng nút & 2 túi.             |

---

## 3. Quy trình thực hiện (5 bước)

### Bước 1: Nhận ảnh mẫu & chốt thông số tối thiểu

3. Nhận ảnh mẫu (và ảnh phụ kiện riêng nếu người dùng đính kèm).
4. Chốt nhanh những phần chưa nêu rõ: tỷ lệ (`3:4` mặc định hay `1:1`), số ảnh/màu, concept nền (quanh năm hay mùa vụ/Tết), phụ kiện ưu tiên.

### Bước 2: Chọn tài nguyên tham chiếu từ `assets/`

Tra danh mục tại [references/thu-vien-assets.md](./references/thu-vien-assets.md) và [assets/dang-chup/README.md](../../../assets/dang-chup/README.md). Chạy `ls assets/...` nếu cần kiểm tra ảnh mới thêm.

- Với các dáng cơ bản (đứng cầm quạt, cầm túi, nâng tà, ngồi ghế...), **ưu tiên mô tả tư thế bằng chữ** thay vì nạp ảnh dáng mặc đồ khác vào reference để tránh AI bị nhiễm chi tiết trang phục từ ảnh dáng mẫu.

### Bước 3: Viết prompt chuẩn & tạo ảnh

Dùng đúng khung prompt ở **Mục 4**. Nếu tạo từ 2 ảnh trở lên mà người dùng chưa chốt dáng, đưa bảng phương án ngắn gọn trước khi chạy.

- **Cổng duyệt nhanh cho bộ lớn (`>= 4 ảnh`, đặc biệt trên Google Flow):** Tạo trước **1 ảnh Hero xem trước cho mỗi màu (tối đa 2 ảnh)** để người dùng duyệt gu dáng, làn da, vóc dáng, không khí (quanh năm/Tết) và chi tiết áo trước khi chạy hàng loạt các góc còn lại.

### Bước 4: Hậu kiểm bắt buộc (Self-QC) & xử lý lỗi

Mở xem từng ảnh ở độ phân giải cao (`read_file`) đối chiếu ảnh mẫu gốc theo **7 tiêu chí**:

1. **Màu sắc trang phục (nhìn mắt + đo RGB):** Đúng tông gốc; đặc biệt với nền tối (`nha-co-xua-3.jpg`), đo nhanh RGB trung bình vùng thân trước áo so với ảnh gốc. Nếu dáng/nút/nền đã đẹp 10/10 mà vải bị xỉn/tối hơn gốc (`R-G` giảm rõ rệt), **cân chỉnh màu riêng vùng vải áo theo RGB gốc bằng mask mềm** (tránh nút áo, da, phụ kiện) thay vì bắt AI vẽ lại toàn ảnh.
2. **Nút áo & chi tiết nhỏ:** Đếm đủ số nút, đúng vị trí hàng nút, túi áo, đường xẻ tà, cổ áo, tay áo.
3. **Phom dáng, chất liệu & quần:** Đúng vân vải, độ rũ, đúng màu quần, không xuyên thấu.
4. **Tỷ lệ người – kiến trúc:** Ảnh toàn thân không bị quá cao/đầu vượt khung cửa, chân không kéo dài bất thường.
5. **Khuôn mặt & bàn tay:** Giống mẫu gốc, dáng tay mềm mại, đủ 5 ngón tay.
6. **Phụ kiện khớp mẫu:** Đúng hoa văn/hình dáng túi/quạt/giày tham chiếu; dây chuyền mảnh nằm trên viền cổ không chạm nút đầu; không che chi tiết chính.
7. **Vùng an toàn Shopee:** Chừa 10–15% khoảng thoáng trên đầu và thoáng các góc nhãn Shopee; không chữ/logo rác.

### Bước 5: Hậu kỳ đăng Shopee & giao ảnh trực quan

1. **Giao duyệt bằng Artifact Carousel:** Khi giao từ 2 ảnh trở lên, copy ảnh vào thư mục artifact của cuộc trò chuyện và tạo 1 artifact markdown dùng `carousel` nhóm theo từng màu để người dùng lướt duyệt ngay.
2. **Xoá watermark & nén chuẩn Shopee bằng script:** Khi ảnh xuất từ Google Flow dính dấu sao góc phải dưới hoặc cần nén đăng Shopee, chạy [scripts/hau_ky_shopee.py](./scripts/hau_ky_shopee.py):
   ```bash
   /Users/ggj/.venvs/video-gu/bin/python3 .claude/skills/shopee-tao-thumbnail/scripts/hau_ky_shopee.py \
     <thư_mục_ảnh> --check <ảnh_so_sánh.png>
   ```
   Script dùng **đảo alpha đa ảnh** (`median` toàn bộ ảnh + `k_global = percentile(k_vals, 75)`) để xoá sạch 100% dấu sao giữ nguyên vân gạch/gỗ gốc, rồi nén chuẩn Shopee 3:4 **`1200×1600`** (progressive JPG quality 88, ~300–420 KB/ảnh). Luôn đọc ảnh `--check` để xác nhận sạch hoàn toàn.
3. **Đánh số thứ tự đăng Shopee (`01` → `09/10`):** Khi người dùng yêu cầu xếp thứ tự và gom vào thư mục sản phẩm (`output/<ma-sp>/anh-moi/`), sắp theo tâm lý chốt đơn:
   - `01`: Ảnh bìa ghép đôi 1:1 (dùng skill `shopee-anh-bia-ghep-doi`)
   - `02–03`: Ảnh Hero của từng màu (hút mắt ngay 2 cú quẹt đầu)
   - `04–05`: Ảnh Ban ngày chuẩn màu của từng màu _(gợi ý dùng làm ảnh phân loại màu để tránh hoàn hàng)_
   - `06–07`: Ảnh Toàn thân lên dáng của từng màu
   - `08–09`: Ảnh Góc phụ / Editorial lộ trọn hàng nút (đủ 9/9 ô gallery Shopee)
   - `10+`: Ảnh dự phòng / mô tả sản phẩm / Feed / Facebook (nhắc người dùng chèn Bảng Size vào ô 8 hoặc 9 nếu có).

---

## 4. Khung Prompt Chuẩn (Ngắn gọn ~150–170 từ, KHÔNG mô tả trang phục)

> **Rà soát bắt buộc:** Xoá sạch mọi từ mô tả màu áo/quần, vải, họa tiết, số nút, kiểu cổ/tay trước khi gửi!

```text
Natural candid DSLR editorial lookbook photograph, <3:4 hoặc 1:1> vertical <wider 3/4 shot (knees-up) / full-length head-to-toe shot / 3/4 seated portrait>, 50mm f/2.8 lens stepped back for balanced architectural breathing room and 15-18% headroom. Keep the exact same woman (identical face, hairstyle), [nếu ảnh gốc có dây chuyền: her exact original delicate necklace unchanged (do not replace with pearls)], and 100% of her complete outfit from reference 1 completely unchanged — do not alter, recolor, redesign, add, remove, or deform any part of her clothing, fabric, pattern, neckline, sleeves, front details, hem, bottoms, or front fasteners. Emphasize a very slender, petite, slim Vietnamese fashion model figure (~1.62m, 45kg: narrow shoulders, slim arms, visibly cinched waist) preserving the exact tightly tailored, waist-hugging fitted silhouette from reference 1. [Nếu áo nẹp chìm / tay dài: khóa rõ ZERO vertical placket strip / full wrist-length sleeves.] Place her in <mô tả bối cảnh từ reference 2 + chi tiết mùa vụ/Tết nếu có>. [Nếu toàn thân trước cửa: realistic scale with the top of her head clearly below the wooden door lintel.] Refined aristocratic editorial pose (body angled 25-30 degrees in a subtle S-curve, natural gaze off-camera toward the light/blossoms rather than staring directly at the lens, fitted waist and front unobstructed). [Nếu dùng reference 3 là phụ kiện: <mô tả vị trí cầm/đặt đúng phụ kiện từ reference 3>.] Clean natural daylight keeps original garment color true-to-life with organic warm skin tone and realistic soft shading blending seamlessly with the environment. No text, no logos, no watermarks.
```
