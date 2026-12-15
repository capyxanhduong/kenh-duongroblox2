# Style Chuẩn Ngách Rô — Tài Liệu Đọc Đầu Phiên (Gọn cho Claude Pro)

> **Mục đích:** Thay thế việc đọc ~15 tệp và `nhat-ky-nhanh.md` (~91 KB) mỗi khi mở phiên mới. Đọc tệp này + `tu-dien-chu-so-huu.md` + kịch bản là đủ bắt tay vào dựng ngay.

## 1. Luật bất di bất dịch & Phân công AI
- **Độc lập & Bản quyền:** Trang phục, bối cảnh Việt riêng; **không** dùng tên/logo/tài sản thật của Roblox; tài sản ngoài chỉ dùng CC0 hoặc CC BY (ghi `CREDITS.txt`).
- **Giọng đọc:** **Đã bỏ VoiceStudio** (chốt 2026-12-08). Giọng do chủ sở hữu gửi file vào; lấy mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`, `min_silence_duration_ms=200`), lọc từ nằm trên khoảng lặng cuối file. Tốc độ mục tiêu `~290–305 từ/phút`.
- **Phân công AI (chốt 2026-12-15):** **Gemini + chủ sở hữu = Đạo diễn và Biên kịch** (chốt kịch bản, sắc thái, cấu trúc hồi, lập Bảng Đạo Diễn 8 cột `prompt/bang-canh-mau.md`, soi duyệt ảnh lưới / video `540p`). **Claude = Tổ dựng 3D, Look-dev, Animation, VFX** theo Bảng 8 cột từng cụm 1–3 shot, tuân thủ Tầng 1 khoá cứng; không tự bịa hay sửa kịch bản, không thêm bớt thoại. DeepSeek chỉ chạy script cố định. **Bỏ Telegram.**
- **Nguồn chuẩn duy nhất:** `prompt/giao-an-phim-ngan-duong.md`. Tầng 2 (số shot, độ dài shot, nhịp cắt, góc máy, đường đi camera) **không có định mức**; mọi số đo trong tệp này chỉ là tham khảo.
- **Tài nguyên máy:** Dừng nếu ổ C `< 15 GB` (cần trống `>= 40 GB` trước khi quay). Tối đa **2 tiến trình Blender** song song (máy 16 GB RAM).

## 2. Thông số Render & Hậu kỳ (Đã chốt EEVEE)
- **Engine:** **Chỉ dùng EEVEE** (đã bỏ Cycles).
  - **Blockout / Nháp chuyển động:** `360x640`, `8 mẫu`, `12–15 fps` (gắn mã cảnh + giây ở góc trên).
  - **QA / Ảnh tĩnh:** `540x960`, `16 mẫu` (hoặc `540p <= 25 MB` gửi điện thoại).
  - **Final:** `1080x1920` (dọc `9:16`), `32 mẫu` (hoặc `16 mẫu` khi tối ưu gộp lưới `toi_uu.py`), `24 fps`, dài `~2–2,5 phút`.
- **Màu & View Transform:** Dùng `Standard (exposure -0.25)` cho cảnh cần giữ màu vàng/lửa/dung nham rực (tránh `AgX` làm vàng thành be cam, lửa thành hồng nhạt). Nếu dùng `AgX`, giữ `emission <= 1.25–1.7`.
- **Âm thanh:** Chuẩn hoá `loudnorm` mục tiêu `-15 LUFS`, đỉnh `<= -1 dBTP`. Giọng nổi rõ trên SFX (~25 dB lúc có lời), giữ nguyên khoảng lặng kịch bản.

## 3. Hook & Kịch bản (do Gemini + chủ sở hữu chốt; Claude chỉ đối chiếu khi dựng)
- **Mở đầu & Hook (0–3s):** Câu đầu `"Ở [nơi] này..."` nói trọn luật lạ, nhưng **nhân vật chính và biến cố/xung đột phải xuất hiện ngay trong 3–5 giây đầu**. **Cấm** mở đầu bằng bài giảng luật thị trấn dài `> 8–10 giây` toàn người lạ vô danh.
- **Nhân vật xuyên suốt:** Neo ngay từ đầu vào **2–3 nhân vật chính có tên và tạo hình cố định**; không thay 7–8 nhân vật quần chúng vô danh qua mỗi câu thoại.
- **Cấm minh họa cơ học từng chữ:** Không biến câu thoại thành bảng chữ/slide phẳng hay dán nhãn chữ lên ngực áo nhân vật; phải kể bằng hành động và đạo cụ thật (quầy thu ngân, sổ ghi chép, màn hình POS, tờ rơi cầm tay).
- **Diễn biến & Cú lật:** Gài ít nhất `2` chi tiết từ trước giây `60` (chi tiết lặp lại để giải mã); cú lật lớn nằm giây `87–147` và giải thích lại chính cái luật; kết bằng 1 hình ảnh nhỏ, lặng hoặc cú pull-back toàn cảnh.
- **Nhịp cắt, số shot, độ dài shot, chuyển động máy:** không có định mức; xem `prompt/giao-an-phim-ngan-duong.md` (Tầng 2). Số đo cũ ở `chuan-nhip-camera.md` chỉ để tham khảo.

## 4. Camera, Cụm Bối cảnh Sống & Chuẩn 3 Lớp (`prompt/goc-may.md`)
- **Phân tầng Tỷ lệ Khung (Sửa lỗi người quá nhỏ):**
  - Toàn cảnh / đi đường: cả người `20–40%` chiều cao khung (`TRAN = 0.16, 0.40`).
  - **Trung cảnh / Đối thoại / Phản ứng (chủ đạo):** nhân vật chiếm khoảng **`55–75%`** chiều cao khung (từ thắt lưng/đùi trở lên, tham khảo).
  - **Cận đặc tả (Insert):** vật thể/tay/mắt chiếm **`60–85%`** khung.
  - Vùng an toàn Shorts: né chữ và điểm nhìn chính khỏi `10% trên`, `22% dưới`, `15% cột phải`.
- **Đổi cỡ cảnh & góc máy:** chọn theo tâm lý và thông tin cần cho người xem, ghi trong Bảng Đạo Diễn 8 cột. **Không có định mức** số cú lia, số góc lạ, số lần đổi tông hay độ dài shot (giáo án Tầng 2); `prompt/goc-may.md` chỉ là tra cứu kỹ thuật.
- **Cụm Bối cảnh Sống (chống 37 sân khấu trống):** Mỗi tập dựng **2–3 cụm không gian hoàn chỉnh** (phố có vỉa hè, cột đèn, xe, cây, người đi lại; trong nhà có kệ, đèn ấm, đồng hồ, tranh, đúng vật liệu sàn — cấm để sàn kho là cỏ xanh). Quay nhiều góc trong cùng cụm không gian đó.
- **Ba lớp chuyển động (gợi ý dựng, không ép số giây mỗi cảnh):** `[1. Máy có easing + tiền cảnh] + [2. Diễn xuất toàn thân + mặt 2D] + [3. Nền/đạo cụ chuyển động]`.
- **Typography / Phụ đề:** Font sans-serif đậm màu `#FFFFFF`, viền đen dày + bóng đổ; từ khóa nhấn màu `#FF3B1F`; hiển thị cụm `1–3` từ tại `68–72%` chiều cao khung (nằm trên vùng an toàn `22%` đáy).

## 5. Nhân vật, Mặt 2D & Chuyển động (`prompt/nhan-vat.md`)
- **Tỷ lệ & Vật liệu (chuẩn `chuan-duong.md`):** Dương **cao 1,75 m** (rig gốc `12,62` đơn vị × `0,139`), nhựa mịn **Roughness 0,40**, không bump; khối nhựa sạch, bevel nhỏ (`0,07–0,1`), chi tiết bằng hình học; **cấm PBR tả thực** (`prompt/vat-lieu-texture.md`, `prompt/the-gioi.md`). Nhà, sạp, đồ vật: tỉ lệ với người theo `kinh-nghiem/ty-le-ro.md`. Trẻ con thấp hơn người lớn, cửa cao hơn đầu người.
- **Xương & Diễn xuất toàn thân:** Xương không dấu (`goc, than, dau, tay_tren.L/R, tay_duoi.L/R, dui.L/R, cang.L/R`). **Cấm** giữ trục `than` thẳng đứng `0°` chỉ xoay 1 cánh tay; bắt buộc dùng 5 tư thế đời thường (gập người ghi chép, giật lùi rụt vai, xoay người chỉ trỏ, idle OTS, ngồi xổm). Dáng chạy `chay_that`: `bay=1.4`, `chung_sau=0.85` (`TOC 20`, `NHIP 3.4 bước/s`).
- **Mặt 2D Vector Rô & Phụ kiện:** Dùng hệ mặt 2D nét đen dày, mắt trắng to có con ngươi đen (8 trạng thái rõ rệt gồm mồ hôi, nước mắt, gân giận, mặt tái xanh, má hồng) thay trực tiếp qua `mat_duong`; phụ kiện gắn xương ở tư thế nghỉ (`deo()`); ẩn cả con (`children_recursive`) khi ẩn nhân vật.

## 6. Quy trình 4 Cổng & Checklist Soát Lỗi Trước Render
1. **Cổng 1 — Kịch bản & Bảng Đạo Diễn 8 cột (Gemini + chủ sở hữu):** Đếm từ bằng lệnh; Claude nhận bảng đã chốt để dựng, không tự sửa kịch bản.
2. **Cổng 2 — Blockout (Khối thô) + Test 15–20s:** Quay thưa cả đường máy (`THU=4`) kiểm tra xuyên tường, đâm người/cây, chân chạm đất, tỷ lệ khung `55–75%` cảnh phản ứng và không gian có tiền cảnh.
3. **Cổng 3 — Ảnh tĩnh ghép toàn phim (có mã cảnh):** Soi đủ 5 lỗi: khung 1 màu/tối mờ, vật che mặt, vật lơ lửng, vật không gắn parent, sai vật liệu sàn/tường.
4. **Cổng 4 — Render Final & Soi duyệt:** Xuất `540p <= 25 MB` / ảnh lưới (`bang_anh.py`) cho Gemini Pro soi, kết hợp `check_intersect.py` và `check_safe_frame.py`. Không dùng subagent tự chấm.

## 7. Soát trước khi gửi chủ sở hữu (gộp từ nhật ký)
- Chạy kiểm va chạm mọi khung của cảnh vừa sửa; mặt, tay, chữ đo che khuất bằng bắn tia.
- Đa dạng cảnh quay và mạch xuyên suốt: theo Bảng Đạo Diễn 8 cột và `prompt/giao-an-phim-ngan-duong.md` (không có mức tối thiểu).
- Hình phải đúng `kinh-nghiem/tham-chieu-hinh.md` (khối nhựa sạch, không PBR; vật liệu thủ tục kiểu vữa, vân của bản Look-dev cũ đã bị thay).
