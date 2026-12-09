# Prompt và thông số NHÂN VẬT (Đã điền số thật từ V02–V09)

> **Luật bắt buộc:** Nhân vật khối kiểu Roblox nhưng **trang phục, tên gọi và tạo hình riêng theo kịch bản**; không dùng tên, logo hoặc Starter Rig/catalog thật của Roblox.

## 1. Tỷ lệ khối, Kích thước & Hệ thống Xương
- **Tỷ lệ trong thế giới (`TYLE`):** Nhân vật chính (`Dương`/`Bo`) và bạn đặt hệ số `x0.77` (cao khoảng `~9,72` đơn vị); nhà `x(1.35, 1.35, 1.5)`; sạp hàng `x1.4`. Trẻ con phải thấp hơn người lớn, cửa phải cao hơn đầu người — kiểm tra lại bằng `do_ty_le.py` sau mỗi lần đổi cỡ.
- **Lưu ý hàm `nv()`:** Khi đổi cỡ nhân vật, phải **nhân với cỡ gốc của rig** (`0,6–0,68`), tránh ghi đè làm em nhỏ cao bằng người lớn.
- **Bevel & Độ mập:** Các khối thân/tay/chân có bevel nhỏ (`0,07–0,1` cho khối chính) để bắt đèn viền tốt; có thể làm khối mập nhẹ (`x1.2 / 1.16 / 1.07`) cho phong cách đáng yêu gần với mẫu *Rô Tới Chơi* / *Gneef*.
- **Hệ xương chuẩn (tên không dấu, sai tên sẽ không có tác dụng mà không báo lỗi):**
  `goc`, `than`, `dau`, `tay_tren.L`, `tay_tren.R`, `tay_duoi.L`, `tay_duoi.R`, `dui.L`, `dui.R`, `cang.L`, `cang.R`
  *(Quy ước dấu: `dui` dương = đưa ra trước; `cang` âm = gập gối; `than` / `dau` âm = cúi về trước).*

## 2. Bộ Tư thế & Chuyển động (`Animation`)
- **Dáng chạy chuẩn (`tools/ba-lo-2/dang_chay.py: chay_that`):**
  - 8 mốc (đùi, gối) nội suy Catmull-Rom. Chân chịu lực gập thêm `(+24, -50) * chung_sau`.
  - Độ cao hông tính tự động theo đỉnh thấp nhất của lưới `chan_*` để chân chạm đất thật, cộng cung bay `bay` ở nửa sau bước.
  - Thông số đang dùng: `bay = 1.4`, `chung_sau = 0.85`; chạy nhanh thêm `manh = 1.08`, `nghieng = 8` (`TOC 20`, `NHIP 3.4` bước/s).
- **Bộ tư thế & Chuyển động phụ đời thường:**
  `[Chờ đo từ mẫu — bổ sung góc xương & easing cho: đứng nói chuyện (idle), đi bộ, quay đầu, giật mình, chỉ tay, ngồi]`

## 3. Khuôn mặt, Biểu cảm & Phụ kiện
- **Khuôn mặt (`mat_duong`):**
  - Dùng bảng texture PNG nền trong suốt độ phân giải cao (ví dụ `3744x2547` hoặc `1024px+` sắc nét), thay trực tiếp ảnh vật liệu `mat_duong` (không chỉ đặt `sk["bieu_cam"]` vì không đổi mặt).
  - Bộ biểu cảm tách rõ theo ngữ cảnh: `vui`, `buồn`, `lo`, `ngạc nhiên`, `khắc khổ` (mày cau, nếp nhăn nhẹ, mắt buồn), `hoảng`, `giận`. **Tránh dùng mặt `talk` mặc định cho cảnh hoảng sợ hoặc giận dữ.**
- **Phụ kiện & Tóc:**
  - Mọi phụ kiện (mũ, ba lô, vòng, khăn) dựng theo **tư thế nghỉ** rồi gắn cứng vào xương (`deo()`), đặt làm con (parent) của xương để không bay lơ lửng khi tạo dáng.
  - Khi đội mũ bắt buộc ẩn phần tóc nổi bị xuyên qua mũ.
  - Khi ẩn nhân vật (`hide_render`), phải ẩn đệ quy toàn bộ vật con (`children_recursive`) để tránh mũ/ba lô bay lơ lửng.
- **Đặc trưng riêng của kênh (Bo Tóc Đỏ):** Đám mây cảm xúc trên đầu nhân vật (mây mưa khi lo, mặt trời khi vui), đặt màu mây theo nấc (chỉ ghi thuộc tính khi giá trị đổi để không làm chậm render).
