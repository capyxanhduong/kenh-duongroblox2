# Quy trình chuẩn 4 Cổng làm video 3D khối kiểu Roblox (EEVEE)

## 0. Chuẩn bị máy & Phân công AI
- Ổ C trống `>= 40 GB` trước khi quay (dừng nếu `< 15 GB`). Tối đa **2 tiến trình Blender** song song.
- **Phân công:** Claude làm sếp (thế giới, camera, ánh sáng, look-dev, soi lỗi, kịch bản); Gemini đối chiếu/phân tích ảnh mẫu; DeepSeek viết hàm/script thuần theo đặc tả.

## Cổng 1: Đề tài, Kịch bản & Giọng
1. Phân tích xu hướng mẫu mới nếu cần, viết kịch bản (đếm từ bằng lệnh trước khi báo độ dài; mục tiêu ~2–2,5 phút).
2. Chủ sở hữu gửi file giọng; lấy mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`, `min_silence_duration_ms=200`).
3. Lập bảng cảnh theo từng câu thoại (`prompt/bang-canh-mau.md`), đối chiếu số đo camera tham khảo (`chuan-nhip-camera.md`, không phải định mức).
4. **Chốt hướng mở đầu & bối cảnh với chủ sở hữu bằng chữ hoặc sơ đồ trước khi dựng.**

## Cổng 2: Blockout (Khối thô) & Test Chuyển động 15–20s
1. Dựng nhân vật, trang phục riêng và bối cảnh mới (làng quê thoáng, đặt `chua(x, y)` quanh chỗ quay).
2. Quay bản **Blockout** (`360x640`, `8 mẫu`, `12–15 fps`) và quay thử thưa đường máy (`THU=4`) cho đoạn đổi tốc độ.
3. Kiểm tra bằng mắt: chân chạm đất thật, không đâm xuyên tường/cây/người nền, đúng `TRAN=0.16, 0.40`.

## Cổng 3: Ảnh tĩnh ghép toàn phim (có mã cảnh)
1. Render ảnh tĩnh đầu–giữa–cuối từng cảnh ở cấp QA (`540x960`, `16 mẫu`), ghép thành bảng ảnh có mã cảnh.
2. Soi đủ 4 lỗi: khung một màu, vật che mặt, vật lơ lửng, vật không gắn parent.
3. Gửi chủ sở hữu duyệt; chủ sở hữu chỉ lỗi bằng **mã cảnh** → chỉ sửa và render lại đúng các cảnh đó.

## Cổng 4: Render Final EEVEE, Ghép âm & Tự chấm
1. Render Final `1080x1920`, `32 mẫu` (hoặc `16 mẫu` khi tối ưu gộp lưới `toi_uu.py`), `24 fps`.
2. Ghép hình + giọng + SFX/nhạc, chuẩn hoá `loudnorm` `-15 LUFS`, đỉnh `<= -1 dBTP`.
3. Subagent độc lập tự chấm theo `tu-cham-diem-video.md` (tối đa 3 vòng; mục 3D linh hoạt theo mắt chủ sở hữu).
4. Xuất bản `540p <= 25 MB` gửi chủ sở hữu duyệt trước khi đăng.
