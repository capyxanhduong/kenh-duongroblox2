# Prompt và thông số GÓC MÁY, CAMERA (Chuẩn 10 Video Rô + V02–V09 + Gộp sau v4)

> Tham chiếu chuẩn từ `chuan-nhip-camera.md` và `tools/ba-lo-2/khoa_may.py` (hoặc module tracking tự dựng theo thông số dưới đây). Tệp này gộp cả **chỉ tiêu định lượng sau v4** lẫn **ngôn ngữ điện ảnh của 10 video Rô**.

## 1. Thông số Ống kính, Khoảng cách & Phân tầng Tỷ lệ Khung

* **Tiêu cự mặc định & phân tầng theo cỡ cảnh:**

  * **Toàn cảnh / Thiết lập (`Wide / Establishing`):** `28–35 mm`, đầu `<= 16%`, cả người `20–40%` chiều cao khung (`TRAN = 0.16, 0.40`). Chỉ dùng cho cảnh mở không gian, đi đường dài hoặc cú Pull-back kết.

  * **Trung cảnh / Đối thoại / Phản ứng (`Medium / OTS / Tracking`):** `40–45 mm` (`45 mm` cho Tracking/chạy cùng; `35 mm` cho lượn sang bên; đứng yên lia theo tự đổi `28–100 mm`). Nhân vật chiếm **`55–75%`** chiều cao khung (lấy từ thắt lưng/đùi trở lên — cho phép đưa vào danh sách `CHUA` có chủ đích để thấy rõ mặt và tay).

  * **Cận đặc tả (`Insert / ECU`):** `50–85 mm`, vật thể/tay/mắt/màn hình chiếm **`60–85%`** khung hình.

* **Khoảng cách tối thiểu:** Với nhân vật cao `~10–12` đơn vị và lens `40 mm`, đặt máy cách nhân vật `>= 14` đơn vị ở cảnh toàn; khi vào Trung cảnh `55–75%` thì tiến sát hoặc tăng tiêu cự `45–55 mm` nhưng giữ nhân vật không cắt vào mặt gần (clipping).

* **Vùng an toàn Shorts (trên điện thoại):** Tránh đặt mặt nhân vật, chữ đạo cụ hoặc điểm nhìn chính ở `10% trên`, `22% dưới`, `15% cột phải`.

## 2. Sáu (6) Kiểu Khoá Máy & Tracking (`khoa_may.py`)

1. **Đứng yên lia theo:** Máy cố định 1 điểm, xoay theo nhân vật (trộn `35%` chuyển động đầu), lens tự động `28–100 mm`. *Dùng khi:* người đi qua, dắt xe.

2. **Chạy cùng:** Máy chạy song song, offset `(3, -17, 3)` (lệch ngang `3` thay vì `6` để không đâm vào người/cây ven đường), `45 mm`, nhún `55%`. *Dùng khi:* đi đường, đuổi theo.

3. **Khoá đầu (gấp/cao trào):** Bám sát đầu (trễ `0.03 s`), `45 mm`, nhún `100%`. *Dùng khi:* chạy gấp, cao trào trong mưa.

4. **Dẫn trước lượn sang bên:** Đặt trước mặt nhân vật, xoay `181° → 207°`, `35 mm`, nhún `45%`. *Dùng khi:* cần thấy rõ mặt khi nhân vật đang chạy.

5. **Tracking A (Khoá cứng tâm đầu):** Vị trí máy = điểm đầu làm mượt `±0.35 s` + `(3, -17, 1.6)`, `45 mm`; hướng máy nhắm **đúng điểm đầu** (độ lệch tâm `0,00% / 0,00%`).

6. **Tracking B (Bám mượt):** Vị trí máy tương tự Tracking A; hướng máy nhắm **điểm đầu làm mượt `±0.18 s`** (độ lệch tối đa `1,87%` ngang / `5,78%` dọc).

*Nguyên tắc vật lý nhún máy:* Chỉ nhún theo chuyển động thật (chạy, nảy); đi bộ hoặc đạp xe nhún rất nhẹ hoặc không nhún; tuyệt đối không dùng hiệu ứng xoay/vặn zoom đầu phim.

## 3. Chuẩn Nhịp, Easing & Ngân sách Chuyển động (`chuan-nhip-camera.md`)

* **Cắt/phút:** `35–45` (mẫu mới: `37,8`) | **Cảnh trung vị:** `1,5–1,6 s`

* **Cảnh gần đứng yên:** `15–25%` | **Cảnh mạnh:** `35–50%` cảnh thường (`< 10%` cảnh cảm xúc) | **Mạnh liên tiếp:** `<= 6`

* **Đẩy/kéo:** `<= 9–11%/s` (đẩy `12–15%/s` nếu muốn bỏ hẳn cảm giác tĩnh) | **Nghiêng:** `<= 1°/s` (cấm quá `5°`) | **Lia:** `<= 8%/s` (đầu phim `<= 10%`)

* **Đường cong tăng giảm tốc (Easing) & Motion Blur:** Mọi keyframe máy lia, cẩu, đẩy dùng **`BEZIER`** (ease-in/ease-out mượt, tránh `LINEAR` trơ). Khi lia nhanh (`> 8%/s`) bật motion blur nhẹ `0.15–0.25` (tắt ở cảnh cận mặt/đọc chữ để không nhòe).

## 4. Quy tắc Chống Lỗi Bố Cục & Cụm Bối cảnh Sống

* **Cụm Bối cảnh Sống:** Dựng **2–3 cụm không gian hoàn chỉnh** xuyên suốt tập (phố có vỉa hè, cột đèn, xe, cây, người đi lại; nội thất có kệ, đèn ấm, đồng hồ, đúng vật liệu sàn — cấm để sàn kho màu cỏ xanh) rồi quay nhiều góc trong đó; **cấm** dựng 37 sân khấu trống chỉ có 1 bức tường.

* **Vùng cấm đặt vật (`chua(x, y)`):** Khai báo vùng cấm quanh mọi tọa độ máy và đường đi máy để nhà/cây rải ngẫu nhiên không chắn ống kính.

* **Đổi tốc độ = Soi lại đường máy:** Khi tăng tốc chạy (`TOC 20`), phải quay thử thưa cả đường máy (`THU=4`) để chắc chắn máy không đâm xuyên người nền hoặc tán cây.

* **Soi cả điểm đầu–giữa–cuối:** Đổi tọa độ máy (`p, t`) phải đổi đủ cả điểm cuối (`p1, t1`) để nhân vật không trôi khỏi khung `9:16`.

* **Vật khổng lồ & Đạo cụ:** Toàn cảnh vật lớn phải đặt máy phía `+y` (phía đầu). Một đạo cụ không quay liền quá `2` cảnh; luôn xen cảnh tổng và người.

## 5. Đa dạng cảnh quay: Yêu cầu bắt buộc & Định mức sau v4

Nhận xét của chủ sở hữu sau khi xem `blockout v4`: cảnh của Rô đa dạng và luôn cho người xem thấy điều hay. Nhịp cắt một con số (`~39 cắt/phút` của `v4`) không đủ; cái làm người xem cuốn là sự đổi kiểu cảnh liên tục và mật độ chuyển động trong từng cảnh.

Mỗi video phải có đủ các loại sau, và mỗi loại xuất hiện nhiều lần:

* **Lia và lướt:** Lia ngang nhanh giữa hai cảnh cùng hướng hành động (cắt theo động tác); lướt thấp sát mặt đất theo người hoặc xe.

* **Bám theo (tracking):** Máy đi cùng nhân vật đang đi, đạp, chạy; khung giữ nguyên tỉ lệ người.

* **Cẩu và thả:** Cảnh cẩu lên hoặc hạ xuống trong một cảnh, từ tổng thể tới cận vật.

* **Góc lạ:** Thấp sát đất nhìn lên, cao nhìn xuống, qua vai (`OTS`), nhìn từ trong vật ra ngoài (`POV` / khung lồng khung), nghiêng nhẹ khi căng thẳng.

* **Rung cầm tay nhẹ:** Chỉ ở cảnh có cảm xúc mạnh hoặc chạy; không rung cảnh tĩnh.

* **Đồ vật chuyển động:** Cửa mở, cỏ và cây lay, cờ bay, bánh xe quay, tiền và bụi rơi, nước gợn. Mỗi cảnh tổng thể cần ít nhất một vật chuyển động không phải người.

* **Người hành động có tầng:** Đổi trọng tâm, quay đầu, vung tay theo nhịp đi, không đứng thẳng cả cảnh (chi tiết trong `prompt/nhan-vat.md`).

* **Đổi tông theo nhịp cảm xúc:** Ấm khi nhớ lại, lạnh khi mất, đổi đột ngột tại mốc gài (chi tiết bảng Hex trong `prompt/anh-sang.md`).

* **Cú lặp làm dấu hiệu:** Một cú máy lặp đúng ở ba mốc để người xem nhận ra *"lại chuyện đó"*.

**Mức tối thiểu cho mỗi video (tính trên tổng cảnh):**

* Lia hoặc lướt `>= 4` cảnh

* Tracking `>= 4` cảnh

* Cẩu `>= 2` cảnh

* Góc lạ (thấp, cao, qua vai, POV) `>= 8` cảnh

* Rung nhẹ `>= 3` cảnh

* Cảnh tổng có vật chuyển động `>= 60%`

* Đổi tông `>= 3` lần

* Cú lặp `>= 3` lần

**Cách đo và làm trong code (v5):** `blender -b -P tools/blender/dung.py -- --ra <thư mục> --da-dang` đo các mức tối thiểu ở trên (mỗi cảnh gắn thẻ `loai` trong `tools/blender/may.py`: `lia`, `luot`, `bam`, `cau`, `goc`, `lap`; `rung` tự tính từ độ rung). Cú lia nhanh dùng tham số `lia={"vao": (độ, giây)}` hoặc `{"ra": ...}` và phải **ghép cặp theo hướng hành động** (cảnh trước lia ra, cảnh sau lia vào cùng hướng). Chuyển động nền nằm ở `tools/blender/dong.py` (cây và lá dừa lay, cờ, quạt, cửa trụ sở và kính tủ mở, lá bay và bụi bám theo máy). Ánh sáng đổi đột ngột dùng cú chớp rồi lắng: spec `("chop", "tên_tông", k)` ngoài trời và `DEN_CANH` cho đèn trong nhà. Nhân vật sống hơn: `lac` (đổi trọng tâm), vai xoay ngược hông, đầu liếc, tay vung lớn khi đi, đứng yên vẫn thở và đổi chân.

**Kết quả v5:** lia hoặc lướt 12 cảnh, bám theo 6, cẩu 7, góc lạ ≥ 8, rung 10, cú lặp 5, đổi tông đột ngột 5, cảnh tổng có vật chuyển động 100% (lá bay bám theo máy chiếm phần lớn; số cây, cờ, quạt thật trong khung ở vài cảnh tổng là 0, cần thêm vật động cố định trong thế giới ở C30, C32, C37 trước khi coi là đủ).

*Lưu ý về nguồn:* Ghi chú phân tích `9APWinwJ_3c` (mục 2 *"gần như không xoay, không rung, không lia nhanh"*) là số đo của riêng một video đó và không bắt được các cú lia rất ngắn. Nhận xét của chủ sở hữu (Rô có lia, lướt, nhiều góc lạ, đồ vật động) được ưu tiên hơn ghi chú đó cho việc thiết kế cảnh.

## 6. Ngôn ngữ Điện ảnh Kiểu Rô (Khoá chất lượng ngoài con số)

* **Luật 3 nhịp đổi cỡ cảnh:** Tuyệt đối **không đi 2 cảnh cùng cỡ** liên tiếp nhau. Xoay vòng liên tục: *Toàn/Thiết lập (`20–40%`) → Trung/OTS (`55–75%`) → Cận Insert/Biểu cảm (`60–85%`)*.

* **8 góc máy ăn tiền bắt buộc dùng đúng chỗ:**

  1. **Insert Shot (`60–85%`):** Cắt cận tay/vật/màn hình khi có manh mối, số liệu — *cấm* dựng slide chữ 2D phẳng.

  2. **OTS (Qua vai sát):** Bắt buộc khi 2 người đối thoại (thay cho đứng ngang đối diện phẳng).

  3. **Frame-within-frame (Khung lồng khung):** Quay qua ô cửa sổ, khe cửa gỗ vừa hé, hàng rào, hoặc từ đáy hố cống nhìn lên.

  4. **Low-angle + Dutch (`3°–7°`):** Khi nhân vật quyền lực áp đảo hoặc bị dồn vào góc.

  5. **High-angle / Bird's-eye:** Soi bàn bản đồ/bàn làm việc hoặc khi nhân vật bị cô lập.

  6. **Cutaway (Mặt cắt xuyên tường):** Nhìn xuyên 2 không gian liền kề trước khi cắt cận vào bàn.

  7. **POV đổi trực tiếp trên khung:** Đổi màu vật/sương mù đúng khoảnh khắc nhân vật nhận ra sự thật.

  8. **Pull-back kết thúc:** Kéo máy lùi từ 1–2 người ra toàn cảnh lớn để khép video.

* **Chuẩn 3 Lớp / Cảnh (`~1,5 s`) & Tiền cảnh:** Mọi cảnh Trung/Cận ưu tiên có tiền cảnh nhẹ (mép bàn, vai, khung cửa, cột đèn) và đủ 3 lớp: `[1. Máy có easing + tiền cảnh] + [2. Diễn xuất toàn thân + mặt 2D] + [3. Nền/đạo cụ chuyển động]`.

## 7. Bài học dựng thật (gộp từ nhật ký, video "con đường làng", 2026-12-09/10)

* **Mạch xuyên suốt** để các cảnh không rời rạc (chủ sở hữu chê bản chỉ đẩy/kéo cùng độ cao là "không có hồn"): chọn một cử chỉ truyền từ người này sang người khác (tay chỉ), một màu mang nghĩa (vàng = người còn nhớ), và ít nhất một cặp cảnh lặp bố cục nhưng đổi tông (ấm rồi lạnh).
* **Mỗi cảnh một ngôn ngữ máy khác cảnh trước**, và người luôn đang làm gì đó (ngoái, che nắng, ngồi xổm, bê đồ, vẫy, khoá tủ), đạo cụ đổi trạng thái (chữ hiện dần, tiền rơi, nhà tan).
* **Cảnh đối thoại, phản ứng, chỉ trỏ:** người 55–75% chiều cao khung.
* **Tính khung:** cảm biến dọc 36 mm thì chiều cao khung tại khoảng cách d là `d*36/tiêu cự` (người 1,72 m chiếm 40% khung ở 35 mm, cách 4,18 m).
* **Lia nhanh không có mờ chuyển động** khi đặt máy theo từng khung không keyframe (EEVEE không có vận tốc): nếu lia trông giật thì đổi cách làm.
* **Soát che khuất bằng đo, không nhìn một ảnh giữa cảnh:** bắn tia từ máy tới mặt, tay, chữ ở mọi khung của cảnh; lỗi người chắn đạo cụ và tay che chữ chỉ lộ ở cuối cảnh. Người của cảnh sau không được vào sớm trước khi cắt.
* **Vật động ở cảnh toàn** phải là vật gắn trong thế giới (cây, cờ, quạt, cửa, cỏ); không dựa vào vụn lá bay gắn theo máy (chủ sở hữu bắt bỏ).
