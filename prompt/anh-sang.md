# Prompt và thông số ÁNH SÁNG (Chuẩn 10 Video Rô + V02–V09)

> Cập nhật theo quyết định ngày `2026-12-08`: **chỉ dùng EEVEE**. Với cảnh cần giữ màu vàng, lửa, dung nham rực rỡ, ưu tiên View Transform `Standard (exposure -0.25)` thay cho `AgX` (vì `AgX` làm vàng thành be cam và lửa thành hồng nhạt).

## 1. Thiết lập Engine & Hậu kỳ mặc định (EEVEE)
- **Mẫu (Samples):** Blockout `8 mẫu` (`360x640`) | QA ảnh tĩnh `16 mẫu` (`540x960`) | Final `32 mẫu` (`1080x1920`, hoặc `16 mẫu` khi gộp lưới bằng `toi_uu.py`).
- **Shadow Pool:** Đặt `shadow_pool_size = 1024`. Mọi đèn phụ/đèn trang trí số lượng lớn (đèn đường, đèn lồng, còi) bắt buộc đặt `l.use_shadow = False` để tránh lỗi `"Shadow buffer full"`.
- **Phát sáng (Emissive):**
  - Ô cửa sổ ban đêm: `emission = 0.55` (tránh để cao gây cháy trắng).
  - Dung nham / lửa trong `AgX`: tối đa `1.25–1.7` (đặt `5.0` sẽ bị trắng hồng). Dùng màu cam đỏ bão hoà `(255, 86, 6)` để không trùng gạch vàng.
  - Vàng trong `AgX`: RGB `(255, 178, 0)`, `emission = 0.12`.
- **Nguyên tắc ánh sáng kể chuyện:** Tuyệt đối **không** để cảnh nội thất hoặc kho lưu trữ tối mờ, phẳng lỳ hoặc nhiễu hạt (noise). Mọi cảnh đều phải có ít nhất 1 **nguồn sáng chủ đạo có hướng** (nắng, đèn bàn, cửa sổ, đèn màn hình, đèn pin) + **Rim light** tách viền vai/tóc nhân vật khỏi tường.

## 2. Bảng 5 Mood Ánh sáng & Mã Hex Chuẩn 10 Video Rô

### A. Ban ngày ngoài trời (Quảng trường / Làng quê / Phố)
- **Bảng màu Hex chuẩn mẫu:**
  - Bầu trời chuyển sắc: `#166AD4` (đỉnh) → `#63BFFF` (chân trời), mây trắng `#FFFFFF`.
  - Thảm cỏ & tán cây: `#3AA619` (cỏ nắng), `#237812` (cỏ râm).
  - Gạch đường / Quảng trường: `#D9A76A` / `#E8C170` (gạch ấm), `#525B66` (đường nhựa).
- **Cấu trúc 3 đèn:** Đèn chính (Key `SUN`, cường độ `3.5–4.5`) nắng ấm + Đèn phụ (Fill) xanh trời nhẹ + Đèn viền (Rim `S3`) tách mép tóc và vai, bóng mềm.
- **Trời / Sương:** trời chuyển sắc bằng màu (không dùng HDRI ảnh chụp), kèm sương xa nhẹ đặt **theo từng cảnh** (tránh bật sương dày ở cảnh trên cao làm bạc ảnh).

### B. Trong nhà ấm áp (Bếp / Phòng trọ / Tiệm gốm / Quán ăn)
- **Bảng màu Hex chuẩn mẫu:** Tường gỗ/vách ấm `#A86832` → `#D9934C`; ánh đèn vàng ấm `#FFBC5C`; nền sàn gỗ `#7A4720`.
- **Cấu trúc đèn:** Đèn trần/đèn bàn `POINT`/`SPOT` màu vàng ấm (`2800K–3200K`, `80–150W`) hắt vòng sáng rõ xuống mặt bàn/đạo cụ + ánh sáng phụ từ ô cửa sổ để giữ độ khối, không để góc phòng bị đen kịt hay noise.

### C. Trong nhà sạch / Văn phòng / Phòng lưu trữ / Phòng thí nghiệm
- **Bảng màu Hex chuẩn mẫu:** Tường sáng `#E6ECF2`; ánh sáng trắng xanh `#D9F2FF` (`4500–5500K`).
- **Chiếu sáng:** Đèn trần `AREA` phủ đều sạch sẽ; tại cảnh cận nhân vật soi bản đồ/màn hình (như `C28`), đặt thêm đèn `AREA` nhỏ (`25–45W`, xanh lơ `#8AD8FF`) hắt từ mặt bàn/màn hình lên mặt nhân vật để tạo kịch tính. **Lưu ý vật liệu:** Kho lưu trữ/văn phòng phải dùng sàn gỗ/gạch/thảm, cấm để sàn xanh lá giống cỏ ngoài trời.

### D. Ban đêm / Mưa / Sương mù / Cao trào Laser & Đèn pin
- **Bảng màu Hex chuẩn mẫu:** Trời đêm `#0A2458`; ô cửa sổ sáng `#FFD23F` (`emission 0.55`); gạch quảng trường hắt đèn `#D9410B`; tia laser / báo động `#FF2A1F`; sương mù rạng sáng `#5B738A`.
- **World & Ánh sáng môi trường:** `World >= 1.25`, màu xanh đêm RGB `(52, 72, 132)`. Đèn trăng/nắng phụ `2.0`.
- **Đèn nhân vật & Đạo cụ:**
  - Đặt đèn ấm `700W` cạnh nhân vật ở điểm nhấn (hoặc `110W` trước mặt + đèn viền xanh cho cảnh bão; giảm còn `28W` cho cảnh cận để không cháy mặt).
  - Cảnh truy lùng/cống ngầm dùng **tương phản xanh–đỏ gắt** (tia quét `SPOT` đỏ `#FF2A1F` hắt xuống tường gạch tối + đèn lồng vàng cam `#FFA726`).
  - Cảnh sương mù rạng sáng dùng `SPOT` tia đèn pin trắng góc hẹp (`spot_size = 28°–38°`) quét xuyên màn sương.
- **Mưa & Vũng nước:** Hạt mưa `alpha = 0.24`, bán kính `0.012`; vũng nước xanh sáng `alpha = 0.55`.

### E. Hồi tưởng (Flashback) & Cô đơn (Loneliness)
- **Hồi tưởng (Flashback):** Phủ tông vàng hổ phách `#D4882A` (`saturation` ấm nhẹ) hoặc ảnh chụp lại nhuộm nâu (`anh_xua.png`); kết hợp đổi tạo hình nhân vật trẻ hơn để phân biệt ngay trong `0,5 s`.
- **Cô đơn / Hụt hẫng:** Hạ bão hòa toàn khung (`saturation 0.25–0.40`) sang xanh xám lạnh `#6E859E`; đặt tương phản với ánh đèn vàng ấm hắt ra từ khe cửa hoặc bờ hồ lạnh lẽo.

## 3. Lỗi đã gặp và cách sửa
- **Khung đêm tối đen hoặc kho lưu trữ bị nhiễu hạt xám:** Tăng `World` lên `>= 1.25`, thêm đèn `AREA` nội thất + đèn ấm cạnh nhân vật.
- **Mảng trắng loá trên đá / kính lồng đục:** Giảm độ bóng bề mặt (`roughness = 0.72` cho đá), ẩn lồng kính ở cảnh đặc tả cận.
- **Cháy sáng hành lang / ô cửa:** Hạ cường độ đèn trong nhà và giữ cửa sổ `emission <= 0.55`.

## 4. Bài học dựng thật (gộp từ nhật ký 2026-12-10)
- Người đối diện máy phải được **nắng chiếu từ phía máy**; để nắng sau lưng thì mặt ngả xanh, xỉn.
- Mái che trên đầu nhân vật chặn nắng làm cả cảnh xỉn: bỏ mái, thay bằng vách hoặc dải cờ phía sau.
- Cảnh cận mặt cần thấy mặt 2D rõ: trời chuyển sắc, đèn viền, chỉnh bão hoà theo từng cảnh.
- Trong nhà không rải hạt bụi hay lá bay.
