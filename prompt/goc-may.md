# Prompt và thông số GÓC MÁY, CAMERA (Đã điền số thật từ V02–V09)

> Tham chiếu chuẩn từ `chuan-nhip-camera.md` và `tools/ba-lo-2/khoa_may.py`.

## 1. Thông số Ống kính, Khoảng cách & Tỷ lệ Khung

* **Tiêu cự mặc định:** `40–45 mm` (những cảnh Tracking hoặc chạy cùng dùng `45 mm`; cảnh lượn sang bên dùng `35 mm`; đứng yên lia theo tự đổi `28–100 mm`). Không thả tự do tiêu cự khi giải máy từ ảnh vì dễ gây chui tường hoặc tiêu cự âm.

* **Tiêu cự phân tầng theo cỡ cảnh (Toàn / Trung / Cận / Đặc tả):** `[Chờ đo từ mẫu — bổ sung tiêu cự và khoảng cách từng cỡ cảnh từ 5 video Rô]`

* **Khoảng cách tối thiểu:** Với nhân vật cao \~10–12 đơn vị và lens `40 mm`, đặt máy cách nhân vật `>= 14` đơn vị để tránh tràn khung.

* **Trần khung (Framing Cap):** Đầu `<= 16%` chiều cao khung; cả người `<= 40%` (`TRAN = 0.16, 0.40`). Giữ riêng danh sách `CHUA` cho các cảnh đại cận tay/chân có chủ đích.

* **Vùng an toàn Shorts (trên điện thoại):** Tránh đặt nhân vật chính hoặc chữ ở `10% trên`, `22% dưới`, `15% cột phải`.

## 2. Sáu (6) Kiểu Khoá Máy & Tracking (`khoa_may.py`)

1. **Đứng yên lia theo:** Máy cố định 1 điểm, xoay theo nhân vật (trộn `35%` chuyển động đầu), lens tự động `28–100 mm`. *Dùng khi:* người đi qua, dắt xe.

2. **Chạy cùng:** Máy chạy song song, offset `(3, -17, 3)` (lệch ngang `3` thay vì `6` để không đâm vào người/cây ven đường), `45 mm`, nhún `55%`. *Dùng khi:* đi đường, đuổi theo.

3. **Khoá đầu (gấp/cao trào):** Bám sát đầu (trễ `0.03 s`), `45 mm`, nhún `100%`. *Dùng khi:* chạy gấp, cao trào trong mưa.

4. **Dẫn trước lượn sang bên:** Đặt trước mặt nhân vật, xoay `181° → 207°`, `35 mm`, nhún `45%`. *Dùng khi:* cần thấy rõ mặt khi nhân vật đang chạy.

5. **Tracking A (Khoá cứng tâm đầu):** Vị trí máy = điểm đầu làm mượt `±0.35 s` + `(3, -17, 1.6)`, `45 mm`; hướng máy nhắm **đúng điểm đầu** (độ lệch tâm `0,00% / 0,00%`).

6. **Tracking B (Bám mượt):** Vị trí máy tương tự Tracking A; hướng máy nhắm **điểm đầu làm mượt `±0.18 s`** (độ lệch tối đa `1,87%` ngang / `5,78%` dọc).

*Nguyên tắc vật lý nhún máy:* Chỉ nhún theo chuyển động thật (chạy, nảy); đi bộ hoặc đạp xe nhún rất nhẹ hoặc không nhún; tuyệt đối không dùng hiệu ứng xoay/vặn zoom đầu phim.

## 3. Chuẩn Nhịp & Ngân sách Chuyển động (`chuan-nhip-camera.md`)

* **Cắt/phút:** `35–45` (mẫu mới: `37,8`) | **Cảnh trung vị:** `1,5–1,6 s`

* **Cảnh gần đứng yên:** `15–25%` | **Cảnh mạnh:** `35–50%` cảnh thường (`< 10%` cảnh cảm xúc) | **Mạnh liên tiếp:** `<= 6`

* **Đẩy/kéo:** `<= 9–11%/s` (đẩy `12–15%/s` nếu muốn bỏ hẳn cảm giác tĩnh) | **Nghiêng:** `<= 1°/s` (cấm quá `5°`) | **Lia:** `<= 8%/s` (đầu phim `<= 10%`)

* **Đường cong tăng giảm tốc (Easing) của mẫu:** `[Chờ đo từ mẫu — bổ sung easing curve & thông số motion blur khi lia]`

## 4. Quy tắc Chống Lỗi Bố Cục (Bắt buộc kiểm trước Render)

* **Vùng cấm đặt vật (`chua(x, y)`):** Khai báo vùng cấm quanh mọi tọa độ máy và đường đi máy để nhà/cây rải ngẫu nhiên không chắn ống kính.

* **Đổi tốc độ = Soi lại đường máy:** Khi tăng tốc chạy (ví dụ `TOC 20`), phải quay thử thưa cả đường máy (`THU=4`) để chắc chắn máy không đâm xuyên người nền hoặc tán cây.

* **Soi cả điểm đầu–giữa–cuối:** Đổi tọa độ máy (`p, t`) phải đổi đủ cả điểm cuối (`p1, t1`) để nhân vật không trôi khỏi khung `9:16`.

* **Vật khổng lồ & Đạo cụ:** Toàn cảnh vật lớn phải đặt máy phía `+y` (phía đầu). Một đạo cụ không quay liền quá `2` cảnh; luôn xen cảnh tổng và người.