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

## 5. Đa dạng cảnh quay: yêu cầu của chủ sở hữu (bắt buộc, sau v4)

Nhận xét của chủ sở hữu sau khi xem blockout v4: cảnh của Rô **đa dạng** và **luôn cho người xem thấy điều hay**. Nhịp cắt một con số (khoảng 39 cắt/phút của v4) **không đủ**; cái làm người xem cuốn là sự đổi kiểu cảnh liên tục. v4 đơn giản vì: máy chủ yếu đứng hoặc đẩy nhẹ, người đứng giữa khung ngang tầm mắt, đồ vật gần như đứng yên, ánh sáng và màu gần như một tông.

Mỗi video phải có đủ các loại sau, và mỗi loại xuất hiện nhiều lần (không chỉ một lần làm mẫu):
- **Lia và lướt:** lia ngang nhanh giữa hai cảnh cùng hướng hành động (cắt theo động tác); lướt thấp sát mặt đất theo người hoặc xe.
- **Bám theo (tracking):** máy đi cùng nhân vật đang đi, đạp, chạy; khung giữ nguyên tỉ lệ người.
- **Cẩu và thả:** cảnh cẩu lên hoặc hạ xuống trong một cảnh, từ tổng thể tới cận vật.
- **Góc lạ:** thấp sát đất nhìn lên, cao nhìn xuống, qua vai, nhìn từ trong vật ra ngoài (POV), nghiêng nhẹ khi căng thẳng.
- **Rung cầm tay nhẹ:** chỉ ở cảnh có cảm xúc mạnh hoặc chạy; không rung cảnh tĩnh.
- **Đồ vật chuyển động:** cửa mở, cỏ và cây lay, cờ bay, bánh xe quay, tiền và bụi rơi, nước gợn. Mỗi cảnh tổng thể cần ít nhất một vật chuyển động không phải người.
- **Người hành động có tầng:** đổi trọng tâm, quay đầu, vung tay theo nhịp đi, không đứng thẳng cả cảnh.
- **Đổi tông theo nhịp cảm xúc:** ấm khi nhớ lại, lạnh khi mất, đổi đột ngột tại mốc gài.
- **Cú lặp làm dấu hiệu:** một cú máy lặp đúng ở ba mốc để người xem nhận ra "lại chuyện đó".

**Mức tối thiểu cho mỗi video (tính trên tổng cảnh):** lia hoặc lướt ≥ 4 cảnh; tracking ≥ 4 cảnh; cẩu ≥ 2 cảnh; góc lạ (thấp, cao, qua vai, POV) ≥ 8 cảnh; rung nhẹ ≥ 3 cảnh; cảnh tổng có vật chuyển động ≥ 60%; đổi tông ≥ 3 lần; cú lặp ≥ 3 lần.

**Lưu ý về nguồn:** ghi chú phân tích 9APWinwJ_3c (mục 2 "gần như không xoay, không rung, không lia nhanh") là **số đo của một video đó** và không bắt được các cú lia rất ngắn. Nhận xét của chủ sở hữu (Rô có lia, lướt, nhiều góc lạ, đồ vật động) được ưu tiên hơn ghi chú đó cho việc thiết kế cảnh. Cần kiểm lại bằng số đo lia và lướt trên video gốc trước khi dựa vào con số cụ thể.