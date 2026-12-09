# Prompt và thông số ÁNH SÁNG (Đã điền số thật từ V02–V09)

> Cập nhật theo quyết định ngày `2026-12-08`: **chỉ dùng EEVEE**. Với cảnh cần giữ màu vàng, lửa, dung nham rực rỡ, ưu tiên View Transform `Standard (exposure -0.25)` thay cho `AgX` (vì `AgX` làm vàng thành be cam và lửa thành hồng nhạt).

## 1. Thiết lập Engine & Hậu kỳ mặc định (EEVEE)
- **Mẫu (Samples):** Blockout `8 mẫu` (`360x640`) | QA ảnh tĩnh `16 mẫu` (`540x960`) | Final `32 mẫu` (`1080x1920`, hoặc `16 mẫu` khi gộp lưới bằng `toi_uu.py`).
- **Shadow Pool:** Đặt `shadow_pool_size = 1024`. Mọi đèn phụ/đèn trang trí số lượng lớn (đèn đường, đèn lồng, còi) bắt buộc đặt `l.use_shadow = False` để tránh lỗi `"Shadow buffer full"`.
- **Phát sáng (Emissive):**
  - Ô cửa sổ ban đêm: `emission = 0.55` (tránh để cao gây cháy trắng).
  - Dung nham / lửa trong `AgX`: tối đa `1.25–1.7` (đặt `5.0` sẽ bị trắng hồng). Dùng màu cam đỏ bão hoà `(255, 86, 6)` để không trùng gạch vàng.
  - Vàng trong `AgX`: RGB `(255, 178, 0)`, `emission = 0.12`.

## 2. Cấu hình theo từng loại cảnh

### A. Cảnh Ban ngày ngoài trời (Làng quê / Đường phố)
- **Cấu trúc 3 đèn:** Đèn chính (Key) nắng ấm + Đèn phụ (Fill) xanh nhẹ + Đèn viền (Rim `S3`) tách mép tóc và vai, bóng mềm.
- **HDRI / Bầu trời:** HDRI nhẹ từ `Poly Haven` (CC0) hoặc trời chuyển màu, kèm sương xa nhẹ đặt **theo từng cảnh** (tránh bật sương dày ở cảnh trên cao làm bạc ảnh).
- **Bảng màu Hex chuẩn mẫu:** `[Chờ đo từ mẫu — bổ sung mã Hex trời/đất/cỏ từ 5 video Rô]`

### B. Cảnh Ban đêm / Mưa / Kịch tính
- **World & Ánh sáng môi trường:** `World >= 1.25`, màu xanh đêm RGB `(52, 72, 132)`. Đèn trăng/nắng phụ `2.0`.
- **Đèn nhân vật:** Đặt thêm đèn ấm `700W` cạnh nhân vật ở điểm nhấn (hoặc `110W` trước mặt + đèn viền xanh cho cảnh bão; giảm còn `28W` cho cảnh cận để không cháy mặt).
- **Mưa & Vũng nước:**
  - Hạt mưa: `alpha = 0.24`, bán kính `0.012` (kiểm tra ở cỡ cận để không che mặt).
  - Vũng nước: xanh sáng `alpha = 0.55` (tránh màu tối kim loại biến thành lỗ đen).
- **Bảng màu Hex chuẩn mẫu:** `[Chờ đo từ mẫu — bổ sung mã Hex đêm/cao trào đỏ từ mẫu Rô]`

### C. Cảnh Trong nhà / Buồng kín / Hồi tưởng
- **Trong nhà:** Đèn rọi `SPOT` + đèn ấm nhẹ; ẩn các bộ sưu tập bối cảnh ngoài (`O_DAU`) nếu có cửa sổ khoét thật để tránh lọt khung cảnh ở xa.
- **Hồi tưởng (Flashback):** Dùng tông vàng ngả ấm hoặc ảnh chụp lại nhuộm nâu (`anh_xua.png`).
- **Thông số đèn & Hex chi tiết:** `[Chờ đo từ mẫu — bổ sung công suất & Hex cho cảnh trong nhà và hồi tưởng]`

## 3. Lỗi đã gặp và cách sửa
- **Khung đêm tối đen không thấy hành động:** Tăng `World` từ `0.8` lên `>= 1.25` và thêm đèn ấm cạnh nhân vật.
- **Mảng trắng loá trên đá / kính lồng đục:** Giảm độ bóng bề mặt (`roughness = 0.72` cho đá), ẩn lồng kính ở cảnh đặc tả cận.
- **Cháy sáng hành lang / ô cửa:** Hạ cường độ đèn trong nhà và giữ cửa sổ `emission <= 0.55`.
