# Prompt tạo 3 ảnh thời trang để ghép collage

Bộ prompt này tạo 3 ảnh riêng biệt (toàn thân, cận ngồi chống cằm, quay lưng) cùng một nhân vật, trang phục và bối cảnh, rồi ghép thành 1 ảnh collage.
Chỉ cần thay các mục trong ngoặc vuông `[...]` ở phần "Bảng thay thế", sau đó dán khối dùng chung vào đầu mỗi prompt.

## 1. Ảnh tham khảo cần chuẩn bị

| # | Ảnh | Để làm gì | Bắt buộc |
|---|---|---|---|
| A | Mặt người mẫu (cận, rõ, không che) | Khoá khuôn mặt giống nhau ở cả 3 ảnh | Có |
| B | Trang phục mặt trước (nền trơn hoặc mặc trên người) | Khoá kiểu, màu, chất vải | Có |
| C | Trang phục mặt sau (lưng áo, dây cổ, túi sau quần) | Ảnh 3 quay lưng, thiếu ảnh này AI sẽ tự bịa | Có |
| D | Phụ kiện chính (túi, giày) | Giữ đúng kiểu phụ kiện | Nên có |
| E | Bối cảnh | Giữ tông và không gian chung | Nên có |

Đính kèm theo từng ảnh cần gen:

- Ảnh 1 (toàn thân): A + B + D + E0 + ảnh mẫu làm tham chiếu dáng (ghi rõ "chỉ lấy dáng và biểu cảm, không lấy mặt, không lấy trang phục"). Gen ảnh này trước.
- Ảnh 2 (cận, ngồi): ảnh 1 đã gen (làm chuẩn mặt và tóc) + B + E2.
- Ảnh 3 (quay lưng): ảnh 1 đã gen + C + D + E3.

E0, E2, E3 là ảnh bối cảnh tạo ở mục 2b, thay cho ảnh bối cảnh E có sẵn.

Nếu chưa có ảnh C, gen ảnh 1 và 2 trước, rồi dùng chúng làm tham chiếu cho ảnh 3 và kiểm tra kỹ dây cổ, túi quần ở mặt sau.

## 2. Bảng thay thế

Điền vào cột "Giá trị của bạn", cột "Giá trị mẫu" là ví dụ từ ảnh gốc.

| Biến | Giá trị mẫu | Giá trị của bạn |
|---|---|---|
| `[Tuổi/ngoại hình]` | Cô gái châu Á khoảng 22 tuổi, mặt trái xoan, da trắng hồng mịn, mắt to hai mí, lông mày thanh, môi đỏ hồng nhẹ, trang điểm trong trẻo kiểu Hàn | |
| `[Tóc]` | Tóc đen dài buộc đuôi ngựa cao, mái thưa bay hai bên mặt, đuôi tóc xoăn sóng lọn lớn | |
| `[Trang sức]` | Bông tai ngọc trai nhỏ, dây chuyền mảnh, lắc tay bạc mảnh | |
| `[Áo]` | Crop top cổ yếm màu nâu be mocha, dây cổ mảnh, ngực vuông, thân áo xếp nếp chéo, gấu áo nhọn lệch hình tam giác, chất suede mềm mờ | |
| `[Quần]` | Quần ống rộng suông dài chấm đất màu nâu be mocha, cạp cao, hai ly nổi phía trước, túi chéo hai bên, chất suede mềm mờ | |
| `[Giày]` | Dép đế bánh mì màu trắng | |
| `[Túi]` | Túi đeo vai nhỏ màu trắng kem, da bóng, khóa kéo bạc | |
| `[Bối cảnh]` | Góc sân vườn kiểu châu Âu lãng mạn, tường trắng kem phủ hoa hồng hồng phấn và hoa trắng leo, bàn ghế sắt uốn trắng, chậu hoa, đèn tường cổ, nền đá lát | |
| `[Ánh sáng]` | Nắng chiều ấm, mềm, xuyên qua tán hoa | |
| `[Tông màu]` | Hồng phấn, trắng kem, nâu be | |
| `[Chi tiết mặt sau]` | Lưng áo hở, dây cổ yếm thắt nơ buông nhẹ, thân sau áo ôm eo, túi hộp may nổi phía sau quần | |
| `[Đạo cụ bối cảnh ảnh 1]` | Bàn sắt trắng, bình hoa, bảng đen viết phấn "Good Things Take Time", đèn tường cổ | |

## 2b. Tạo bối cảnh (làm trước khi gen người)

Gen một bối cảnh rộng, sau đó tạo thêm 2 góc từ chính nó để cả 3 ảnh cùng một khu vườn.

### Bước 1: Ảnh bối cảnh rộng (E0)

```
Ảnh chụp bối cảnh không có người: [Bối cảnh], có đủ [Đạo cụ bối cảnh ảnh 1].
[Ánh sáng], bóng đổ nhẹ, hướng sáng từ bên trái.
Tông màu [Tông màu].
Tỉ lệ 16:9 ngang, máy ngang tầm ngực, ống kính 28mm, độ nét cao, ảnh chụp chân thực.
Không có người, không có chữ ngoài đạo cụ bối cảnh, không logo.
```

### Bước 2: Hai góc phụ (đính kèm E0 làm tham chiếu)

Góc cận ghế ngồi (E2, dùng cho ảnh 2):

```
Giữ nguyên đúng khu vườn trong ảnh tham khảo, chỉ đổi góc máy: cận cảnh ghế sắt và bàn, nền hoa xoá phông mạnh.
Không có người. Cùng ánh sáng, cùng tông màu.
Tỉ lệ 9:16 dọc, máy ngang tầm mắt, ống kính 85mm.
```

Góc tường hoa phía sau (E3, dùng cho ảnh 3):

```
Giữ nguyên đúng khu vườn trong ảnh tham khảo, chỉ đổi góc máy: nhìn về phía tường hoa và chậu hoa, nền xoá phông nhẹ.
Không có người. Cùng ánh sáng, cùng tông màu.
Tỉ lệ 9:16 dọc, máy ngang tầm vai, ống kính 50mm.
```

### Bước 3: Dùng làm ảnh tham chiếu E

- Ảnh 1 (toàn thân): E0.
- Ảnh 2 (ngồi chống cằm): E2.
- Ảnh 3 (quay lưng): E3.

Nếu một góc phụ lệch chi tiết so với E0 (khác loại hoa, khác kiểu ghế), gen lại góc đó, đừng sửa bằng prompt người.

## 3. Khối dùng chung (dán vào đầu cả 3 prompt)

```
Nhân vật: [Tuổi/ngoại hình]. [Tóc]. [Trang sức].
Trang phục: [Áo]. [Quần]. [Giày]. [Túi].
Bối cảnh: [Bối cảnh]. [Ánh sáng]. Tông màu [Tông màu].
Phong cách: ảnh chụp thời trang chân thực, da có kết cấu thật, ánh sáng điện ảnh dịu, màu film ấm nhẹ, độ nét cao.
Giữ đúng khuôn mặt, kiểu tóc, trang phục và phụ kiện như ảnh tham khảo.
```

## 4. Prompt từng ảnh

### Ảnh 1: Toàn thân, nhìn nghiêng

```
[Khối dùng chung]
Tỉ lệ 9:16 dọc, khung toàn thân từ đầu đến chân, máy ngang tầm ngực, ống kính 50mm.
Chiều cao nhân vật chiếm khoảng 90% chiều cao bức hình: đỉnh đầu cách mép trên khoảng 4% khung, mũi giày cách mép dưới khoảng 6% khung, nhân vật lấp đầy khung dọc, không để thừa nhiều nền phía trên và phía dưới.
Dáng đứng tạo kiểu như người mẫu tạp chí, KHÔNG đứng thẳng đối xứng.
Cô đứng ở giữa khung, thân xoay 3/4 sang phải, trọng lượng dồn lên chân sau, chân trước thả lỏng hơi bước ra, hông lệch nhẹ tạo đường cong chữ S ở eo, ống quần rộng đổ thành nếp mềm.
Đầu nghiêng nhẹ về phía vai trái, cằm hạ một chút.
Vai bên đầu nghiêng hạ thấp xuống, vai còn lại nâng nhẹ, hai vai KHÔNG ngang bằng.
Tay phải đưa lên nhẹ nhàng vuốt lọn tóc mai bên tai, khuỷu tay cong, các ngón tay thả lỏng, không che mặt.
Tay trái cầm quai túi, cổ tay mềm, các ngón tay thả lỏng tự nhiên.
Ánh mắt dịu dàng, mơ màng, liếc ra xa bên trái ngoài khung, không nhìn thẳng ống kính.
Môi son hồng đỏ bóng, khoé môi hơi nhếch như đang mỉm cười nhẹ, má ửng hồng, biểu cảm duyên dáng và có hồn.
Thấy rõ toàn bộ giày và gấu quần trên nền bối cảnh.
Bên trái khung có [Đạo cụ bối cảnh ảnh 1].
Phía sau là bối cảnh xoá phông nhẹ.
```

### Ảnh 2: Cận trung, ngồi chống cằm

```
[Khối dùng chung]
Tỉ lệ 9:16 dọc, khung từ đầu đến hông (medium close-up), máy ngang tầm mắt, ống kính 85mm, xoá phông mạnh.
Cô ngồi trên ghế, người hơi nghiêng, hai tay đan lại chống dưới cằm, má áp nhẹ lên tay, khuỷu tay tựa lên gối.
Đầu nghiêng nhẹ, mắt nhìn lệch ống kính, khoé môi cười mỉm duyên dáng.
Thấy rõ trang sức, dây cổ áo và nếp quần ở phần đùi.
Túi đặt cạnh bên phải khung.
Nền là bối cảnh mờ ảo, nắng chiều viền sáng nhẹ lên tóc và vai.
```

### Ảnh 3: Quay lưng, nhìn nghiêng ra sau

```
[Khối dùng chung]
Tỉ lệ 9:16 dọc, khung từ đầu đến đùi, máy ngang tầm vai, ống kính 50mm.
Cô đứng quay lưng về phía máy, thân hơi nghiêng, đầu quay ngoái lại nhìn qua vai, thấy nửa mặt bên và sống mũi, môi cười nhẹ.
Tóc buông dài xuống lưng.
Chi tiết mặt sau: [Chi tiết mặt sau].
Túi đeo trên vai phải.
Phía sau là bối cảnh xoá phông nhẹ.
```

## 5. Negative prompt (nếu tool hỗ trợ)

```
Không đổi màu và kiểu trang phục giữa các ảnh, không thêm logo hay chữ ngoài đạo cụ bối cảnh, không biến dạng bàn tay (đủ 5 ngón), không dư chân tay, không da nhựa, không quá mịn như búp bê, không nền trơn.
```

## 6. Ghép collage

- Bố cục: ảnh 1 chiếm cột trái cao, ảnh 2 và 3 xếp chồng ở cột phải, viền trắng ngăn cách khoảng 6px.
- Kích thước tham khảo: cột trái 413 x 1308 (khoảng 1:3), cột phải 310 x 600 (ảnh 2) và 310 x 690 (ảnh 3).
- Gen cả 3 tỉ lệ 9:16 rồi crop theo ô.
- Ảnh 1 nên chừa khoảng trống hai bên vì ô trái hẹp và cao.
- Nếu cần ghép bằng script, có thể dùng ImageMagick hoặc Pillow, canvas 736 x 1308, nền trắng.
