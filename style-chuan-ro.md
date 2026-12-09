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

## 3. Công thức Kịch bản & Nhịp 9 Chỉ số (Chuẩn Rô Tới Chơi)
- **Mở đầu (0–3s):** Câu đầu `"Ở [nơi] này..."` nói trọn luật lạ; vật của luật phải xuất hiện trên khung hình trong `3s` đầu.
- **Diễn biến & Cú lật:** Gài ít nhất `2` chi tiết từ trước giây `60`; cú lật lớn nằm giây `87–147` và giải thích lại chính cái luật; kết bằng 1 hình ảnh nhỏ, lặng.
- **9 chỉ số mục tiêu (`chuan-nhip-camera.md`):**
  - Cắt/phút: `35–45` (mẫu mới: `37,8`) | Cảnh trung vị: `1,5–1,6 s`
  - Gần đứng yên: `15–25%` | Chuyển động mạnh: `35–50%` cảnh thường (`< 10%` cảnh cảm xúc) | Mạnh liên tiếp: `<= 6`
  - Đẩy/kéo: `<= 9–11%/s` (đẩy `12–15%/s` nếu muốn bỏ hẳn cảm giác tĩnh) | Nghiêng: `<= 1°/s` (không quá `5°`) | Dịch khung: `<= 8%/s` (đầu phim `<= 10%`)

## 4. Camera, Tỷ lệ Khung & Bối cảnh
- **Trần khung & Vùng an toàn Shorts:** Đầu `<= 16%` chiều cao khung, cả người `<= 40%` (`TRAN=0.16, 0.40`). Né chữ và vật chính khỏi vùng UI: `10% trên`, `22% dưới`, `15% cột phải`.
- **Khoá máy & Tracking (`khoa_may.py`):** Chi tiết 6 kiểu xem `prompt/goc-may.md` (gồm Tracking A lệch `0,00%` và Tracking B lệch tối đa `1,87% / 5,78%`). Không dùng mẹo xoay/vặn zoom đầu phim; một đạo cụ không quay liền quá `2` cảnh.
- **Bối cảnh:** Mỗi tập dùng bối cảnh ngoài trời riêng (làng quê thoáng, đường rộng `>= 14`, cong ngẫu nhiên, không ô bàn cờ, không lặp phố tập trước). Đặt hàm vùng cấm `chua(x, y)` quanh mọi vị trí đặt máy.
- **Typography / Phụ đề:** `[Chờ đo từ mẫu — bổ sung sau khi chạy prompt phân tích]` (đã biết từ mẫu: phụ đề trắng viền đen, từ nhấn đỏ, ở `~68%` chiều cao; đạo cụ có chữ/số đọc được).

## 5. Nhân vật & Chuyển động (`prompt/nhan-vat.md`)
- **Tỷ lệ & Vật liệu:** Khối có bevel nhỏ, PBR CC0 (`Poly Haven`, `1K` cho nền). `TYLE` mặc định: nhân vật chính `x0.77` (`~9,72` đơn vị), nhà `x(1.35, 1.35, 1.5)`, sạp `x1.4`. Trẻ con thấp hơn người lớn, cửa cao hơn đầu người (`do_ty_le.py`).
- **Xương & Dáng chạy:** Xương không dấu (`goc, than, dau, tay_tren.L/R, tay_duoi.L/R, dui.L/R, cang.L/R`). Dáng chạy `chay_that`: `bay=1.4`, `chung_sau=0.85` (nhanh: `TOC 20`, `NHIP 3.4 bước/s`).
- **Mặt & Phụ kiện:** Đổi biểu cảm bằng thay ảnh vật liệu `mat_duong`; phụ kiện gắn xương ở tư thế nghỉ (`deo()`); ẩn cả con (`children_recursive`) khi ẩn nhân vật.

## 6. Quy trình 4 Cổng & Checklist Soát Lỗi Trước Render
1. **Cổng 1 — Đề xuất & Kịch bản:** Đếm từ bằng lệnh trước khi báo độ dài; chốt ý tưởng mở đầu/bối cảnh bằng chữ hoặc sơ đồ trước khi dựng.
2. **Cổng 2 — Blockout (Khối thô) + Test 15–20s:** Quay thưa cả đường máy (`THU=4`) để kiểm tra xuyên tường, đâm người/cây, chân chạm đất.
3. **Cổng 3 — Ảnh tĩnh ghép toàn phim (có mã cảnh):** Soi đủ 4 lỗi: khung 1 màu, vật che mặt, vật lơ lửng, vật không gắn parent. Chỉ sửa và render lại đúng mã cảnh lỗi.
4. **Cổng 4 — Render Final & Tự chấm:** Xuất `540p <= 25 MB` + tự chấm độc lập (`tu-cham-diem-video.md`, mục 3D là gợi ý linh hoạt theo mắt chủ sở hữu).
