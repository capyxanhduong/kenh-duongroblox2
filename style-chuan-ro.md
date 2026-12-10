# Style Chuẩn Ngách Rô — Tài Liệu Đọc Đầu Phiên (Gọn cho Claude Pro)

> **Mục đích:** Thay thế việc đọc ~15 tệp và `nhat-ky-nhanh.md` (~91 KB) mỗi khi mở phiên mới. Đọc tệp này + `tu-dien-chu-so-huu.md` + kịch bản là đủ bắt tay vào dựng ngay.

## 1. Luật bất di bất dịch & Phân công AI
- **Độc lập & Bản quyền:** Trang phục, bối cảnh Việt riêng; **không** dùng tên/logo/tài sản thật của Roblox; tài sản ngoài chỉ dùng CC0 hoặc CC BY (ghi `CREDITS.txt`).
- **Giọng đọc:** **Đã bỏ VoiceStudio** (chốt 2026-12-08). Giọng do chủ sở hữu gửi file vào; lấy mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`, `min_silence_duration_ms=200`), lọc từ nằm trên khoảng lặng cuối file. Tốc độ mục tiêu `~290–305 từ/phút`.
- **Phân công AI (Claude làm sếp):** Claude dựng thế giới, camera, ánh sáng, look-dev, soi lỗi, kịch bản; Gemini đối chiếu/phân tích ảnh mẫu; DeepSeek code thuần các hàm/script dễ đặc tả. **Bỏ Telegram.**
- **Tài nguyên máy:** Dừng nếu ổ C `< 15 GB` (cần trống `>= 40 GB` trước khi quay). Tối đa **2 tiến trình Blender** song song (máy 16 GB RAM).

## 2. Thông số Render & Hậu kỳ (Đã chốt EEVEE)
- **Engine:** **Chỉ dùng EEVEE** (đã bỏ Cycles).
  - **Blockout / Nháp chuyển động:** `360x640`, `8 mẫu`, `12–15 fps` (gắn mã cảnh + giây ở góc trên).
  - **QA / Ảnh tĩnh:** `540x960`, `16 mẫu` (hoặc `540p <= 25 MB` gửi điện thoại).
  - **Final:** `1080x1920` (dọc `9:16`), `32 mẫu` (hoặc `16 mẫu` khi tối ưu gộp lưới `toi_uu.py`), `24 fps`, dài `~2–2,5 phút`.
- **Màu & View Transform:** Dùng `Standard (exposure -0.25)` cho cảnh cần giữ màu vàng/lửa/dung nham rực (tránh `AgX` làm vàng thành be cam, lửa thành hồng nhạt). Nếu dùng `AgX`, giữ `emission <= 1.25–1.7`.
- **Âm thanh:** Chuẩn hoá `loudnorm` mục tiêu `-15 LUFS`, đỉnh `<= -1 dBTP`. Giọng nổi rõ trên SFX (~25 dB lúc có lời), giữ nguyên khoảng lặng kịch bản.

## 3. Công thức Kịch bản, Hook & Nhịp 9 Chỉ số (Chuẩn 10 Video Rô)
- **Mở đầu & Hook (0–3s):** Câu đầu `"Ở [nơi] này..."` nói trọn luật lạ, nhưng **nhân vật chính và biến cố/xung đột phải xuất hiện ngay trong 3–5 giây đầu**. **Cấm** mở đầu bằng bài giảng luật thị trấn dài `> 8–10 giây` toàn người lạ vô danh.
- **Nhân vật xuyên suốt:** Neo ngay từ đầu vào **2–3 nhân vật chính có tên và tạo hình cố định**; không thay 7–8 nhân vật quần chúng vô danh qua mỗi câu thoại.
- **Cấm minh họa cơ học từng chữ:** Không biến câu thoại thành bảng chữ/slide phẳng hay dán nhãn chữ lên ngực áo nhân vật; phải kể bằng hành động và đạo cụ thật (quầy thu ngân, sổ ghi chép, màn hình POS, tờ rơi cầm tay).
- **Diễn biến & Cú lật:** Gài ít nhất `2` chi tiết từ trước giây `60` (chi tiết lặp lại để giải mã); cú lật lớn nằm giây `87–147` và giải thích lại chính cái luật; kết bằng 1 hình ảnh nhỏ, lặng hoặc cú pull-back toàn cảnh.
- **9 chỉ số mục tiêu (`chuan-nhip-camera.md`):**
  - Cắt/phút: `35–45` (mẫu mới: `37,8`) | Cảnh trung vị: `1,5–1,6 s`
  - Gần đứng yên: `15–25%` | Chuyển động mạnh: `35–50%` cảnh thường (`< 10%` cảnh cảm xúc) | Mạnh liên tiếp: `<= 6`
  - Đẩy/kéo: `<= 9–11%/s` (đẩy `12–15%/s` nếu muốn bỏ hẳn cảm giác tĩnh) | Nghiêng: `<= 1°/s` (không quá `5°`) | Dịch khung: `<= 8%/s` (đầu phim `<= 10%`)

## 4. Camera, Cụm Bối cảnh Sống & Chuẩn 3 Lớp (`prompt/goc-may.md`)
- **Phân tầng Tỷ lệ Khung (Sửa lỗi người quá nhỏ):**
  - Toàn cảnh / đi đường: cả người `20–40%` chiều cao khung (`TRAN = 0.16, 0.40`).
  - **Trung cảnh / Đối thoại / Phản ứng (chủ đạo):** nhân vật chiếm **`55–75%`** chiều cao khung (từ thắt lưng/đùi trở lên).
  - **Cận đặc tả (Insert):** vật thể/tay/mắt chiếm **`60–85%`** khung.
  - Vùng an toàn Shorts: né chữ và điểm nhìn chính khỏi `10% trên`, `22% dưới`, `15% cột phải`.
- **Luật 3 nhịp đổi cỡ cảnh, 8 góc máy Rô & Định mức sau v4:** Không đi `2` cảnh cùng cỡ liên tiếp; xoay vòng *Toàn -> Trung/OTS -> Cận Insert/Biểu cảm*. Phải đạt đủ định mức tối thiểu (`lia/lướt >= 4`, `tracking >= 4`, `cẩu >= 2`, `góc lạ >= 8`, `rung >= 3`, `vật động >= 60%`, `đổi tông >= 3`, `cú lặp >= 3`) trong `prompt/goc-may.md`.
- **Cụm Bối cảnh Sống (chống 37 sân khấu trống):** Mỗi tập dựng **2–3 cụm không gian hoàn chỉnh** (phố có vỉa hè, cột đèn, xe, cây, người đi lại; trong nhà có kệ, đèn ấm, đồng hồ, tranh, đúng vật liệu sàn — cấm để sàn kho là cỏ xanh). Quay nhiều góc trong cùng cụm không gian đó.
- **Chuẩn 3 Lớp Chuyển động / Cảnh:** Mọi cảnh `~1,5 s` trong Storyboard bắt buộc có đủ 3 lớp: `[1. Máy có easing + tiền cảnh] + [2. Diễn xuất toàn thân + mặt 2D] + [3. Nền/đạo cụ chuyển động]`.
- **Typography / Phụ đề:** Font sans-serif đậm màu `#FFFFFF`, viền đen dày + bóng đổ; từ khóa nhấn màu `#FF3B1F`; hiển thị cụm `1–3` từ tại `68–72%` chiều cao khung (nằm trên vùng an toàn `22%` đáy).

## 5. Nhân vật, Mặt 2D & Chuyển động (`prompt/nhan-vat.md`)
- **Tỷ lệ & Vật liệu:** Khối nhựa sạch, bevel nhỏ (`0,07–0,1`), chi tiết bằng hình học; **cấm PBR tả thực** (`prompt/vat-lieu-texture.md`, `prompt/the-gioi.md`). `TYLE` mặc định: nhân vật chính `x0.77` (`~9,72` đơn vị), nhà `x(1.35, 1.35, 1.5)`, sạp `x1.4`. Trẻ con thấp hơn người lớn, cửa cao hơn đầu người (`do_ty_le.py`).
- **Xương & Diễn xuất toàn thân:** Xương không dấu (`goc, than, dau, tay_tren.L/R, tay_duoi.L/R, dui.L/R, cang.L/R`). **Cấm** giữ trục `than` thẳng đứng `0°` chỉ xoay 1 cánh tay; bắt buộc dùng 5 tư thế đời thường (gập người ghi chép, giật lùi rụt vai, xoay người chỉ trỏ, idle OTS, ngồi xổm). Dáng chạy `chay_that`: `bay=1.4`, `chung_sau=0.85` (`TOC 20`, `NHIP 3.4 bước/s`).
- **Mặt 2D Vector Rô & Phụ kiện:** Dùng hệ mặt 2D nét đen dày, mắt trắng to có con ngươi đen (8 trạng thái rõ rệt gồm mồ hôi, nước mắt, gân giận, mặt tái xanh, má hồng) thay trực tiếp qua `mat_duong`; phụ kiện gắn xương ở tư thế nghỉ (`deo()`); ẩn cả con (`children_recursive`) khi ẩn nhân vật.

## 6. Quy trình 4 Cổng & Checklist Soát Lỗi Trước Render
1. **Cổng 1 — Kịch bản & Storyboard 3 lớp:** Đếm từ bằng lệnh; kiểm tra hook `0–3s` có nhân vật chính, không thuyết minh suông, mỗi cảnh đủ 3 lớp chuyển động.
2. **Cổng 2 — Blockout (Khối thô) + Test 15–20s:** Quay thưa cả đường máy (`THU=4`) kiểm tra xuyên tường, đâm người/cây, chân chạm đất, tỷ lệ khung `55–75%` cảnh phản ứng và không gian có tiền cảnh.
3. **Cổng 3 — Ảnh tĩnh ghép toàn phim (có mã cảnh):** Soi đủ 5 lỗi: khung 1 màu/tối mờ, vật che mặt, vật lơ lửng, vật không gắn parent, sai vật liệu sàn/tường.
4. **Cổng 4 — Render Final & Tự chấm:** Xuất `540p <= 25 MB` + tự chấm độc lập (`tu-cham-diem-video.md`).

## 7. Soát trước khi gửi chủ sở hữu (gộp từ nhật ký)
- Chạy kiểm va chạm mọi khung của cảnh vừa sửa; mặt, tay, chữ đo che khuất bằng bắn tia.
- Mức tối thiểu đa dạng cảnh quay và mạch xuyên suốt: `prompt/goc-may.md` mục 5 và 7.
- Hình phải đúng `kinh-nghiem/tham-chieu-hinh.md` (khối nhựa sạch, không PBR; vật liệu thủ tục kiểu vữa, vân của bản Look-dev cũ đã bị thay).
