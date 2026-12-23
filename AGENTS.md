# Quy tắc bắt buộc khi tạo ảnh và video thời trang

1. **Không tự ý thay đổi trang phục của người mẫu:**
   - **Tuyệt đối không mô tả trang phục bằng chữ trong prompt gửi AI** (không viết màu áo/quần, chất liệu vải, họa tiết, số lượng nút, kiểu cổ/tay/túi áo). Chỉ khóa tham chiếu trực tiếp ảnh gốc để AI giữ nguyên bản 100%, tránh AI tự vẽ lại gây lệch màu, thiếu nút hoặc biến dạng.
   - Giữ nguyên 100% phom dáng, màu sắc, họa tiết, cổ áo, tay áo, độ dài, chất liệu và đúng số lượng/vị trí/kiểu nút áo so với ảnh gốc hoặc khung hình đầu tiên.
   - Không tự ý thêm/bớt chi tiết, không đổi tông màu, không làm quần/váy sáng màu bị xuyên thấu.
   - Chỉ thay đổi trang phục khi người dùng yêu cầu rõ ràng (và phải dựa trên ảnh trang phục gốc người dùng cung cấp).

2. **Không tự ý thay đổi mọi thứ trên tay / cổ tay / cánh tay:**
   - Mọi vật người mẫu đang cầm, đeo hoặc khoác trên tay (túi xách, vòng tay, đồng hồ, nhẫn, đạo cụ...) phải giữ nguyên 100% kiểu dáng, màu sắc và **cố định đúng bên tay/vị trí ban đầu** trong suốt toàn bộ video.
   - Tuyệt đối không để túi xách hay đạo cụ tự nhảy từ tay này sang tay khác, biến mất, biến dạng hoặc tự sinh thêm vật lạ trên tay.
   - Trong prompt video, luôn viết câu khóa rõ vị trí vật trên tay và tránh mô tả động tác vung/đánh tay mạnh dễ làm AI đổi tay cầm đồ.

3. **Ưu tiên `image-generator` (Nano Banana) cho ảnh tĩnh để tạo nhanh hơn:**
   - Khi tạo hoặc chỉnh sửa ảnh tĩnh không bắt buộc phải nằm sẵn trong project Google Flow (ảnh bìa Shopee, ảnh sản phẩm, ảnh lookbook tĩnh, test ý tưởng, ảnh tạo trước rồi mới chọn ảnh đẹp upload lên Flow sau), ưu tiên dùng subagent `image-generator` (có thể chạy song song nhiều ảnh, không phải xếp hàng chờ trên Chrome của `flow-mcp`).
   - Chỉ dùng `flow-mcp` tạo ảnh khi người dùng yêu cầu rõ làm trực tiếp trên Flow hoặc cần dùng ngay asset/character sẵn trong project Flow để quay video.
