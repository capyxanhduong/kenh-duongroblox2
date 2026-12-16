# Quy trình chuẩn 4 Cổng làm video 3D khối kiểu Roblox (EEVEE)

## 0. Chuẩn bị máy & Phân công AI
- Ổ C trống `>= 40 GB` trước khi quay (dừng nếu `< 15 GB`). Tối đa **2 tiến trình Blender** song song.
- **Phân công (chốt 2026-12-15):** Gemini + chủ sở hữu là Đạo diễn và Biên kịch (kịch bản, Bảng Đạo Diễn 8 cột, soi duyệt). Claude là Tổ dựng 3D/Animation/VFX theo Bảng 8 cột, tuân thủ Tầng 1 trong `prompt/giao-an-phim-ngan-duong.md`; không tự sửa kịch bản. DeepSeek chỉ chạy script cố định.

## Cổng 1: Đề tài, Kịch bản & Giọng
1. Gemini + chủ sở hữu chốt kịch bản (Claude chỉ đếm từ bằng lệnh để báo độ dài khi được hỏi; mục tiêu ~2–2,5 phút).
2. Chủ sở hữu gửi file giọng; lấy mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`, `min_silence_duration_ms=200`).
3. Gemini + chủ sở hữu lập Bảng Đạo Diễn 8 cột (`prompt/bang-canh-mau.md`). Không có định mức góc máy, nhịp cắt hay độ dài shot; xem `prompt/giao-an-phim-ngan-duong.md`.
4. **Chốt hướng mở đầu & bối cảnh với chủ sở hữu bằng chữ hoặc sơ đồ trước khi dựng.**
5. **Cổng duyệt Dàn nhân vật trước khi dựng Hồi 1 (chốt 2026-12-16):** sau khi chốt kịch bản và Bảng Đạo Diễn 8 cột, BẮT BUỘC dựng đủ dàn nhân vật theo kịch bản và xuất 1 ảnh Dàn nhân vật `bang-dan-nhan-vat-<tap>.jpg` cho chủ sở hữu + Gemini duyệt; duyệt xong mới được dựng Hồi 1. CẤM tự đẻ thêm nhân vật ngoài danh sách.

## Cổng 2: Blockout (Khối thô) & Test Chuyển động 15–20s
1. Dựng nhân vật, trang phục riêng và bối cảnh mới (làng quê thoáng, đặt `chua(x, y)` quanh chỗ quay).
2. Quay bản **Blockout** (`360x640`, `8 mẫu`, `12–15 fps`) và quay thử thưa đường máy (`THU=4`) cho đoạn đổi tốc độ.
3. Kiểm tra: chân chạm đất thật, không đâm xuyên tường/cây/người nền (`check_intersect.py`), mặt và chữ nằm trong vùng an toàn (`check_safe_frame.py`). Dương cao 1,75 m theo `chuan-duong.md`.

## Cổng 3: Ảnh tĩnh ghép toàn phim (có mã cảnh)
1. Render ảnh tĩnh đầu–giữa–cuối từng cảnh ở cấp QA (`540x960`, `16 mẫu`), ghép thành bảng ảnh có mã cảnh.
2. Soi đủ 4 lỗi: khung một màu, vật che mặt, vật lơ lửng, vật không gắn parent.
3. Gửi chủ sở hữu duyệt; chủ sở hữu chỉ lỗi bằng **mã cảnh** → chỉ sửa và render lại đúng các cảnh đó.

## Cổng 4: Render Final EEVEE, Ghép âm & Tự chấm
1. Render Final `1080x1920`, `32 mẫu` (hoặc `16 mẫu` khi tối ưu gộp lưới `toi_uu.py`), `24 fps`.
2. Ghép hình + giọng + SFX/nhạc, chuẩn hoá `loudnorm` `-15 LUFS`, đỉnh `<= -1 dBTP`.
3. Gemini Pro soi ảnh lưới / video `540p` (`bang_anh.py` hoặc `--still`), kết hợp kết quả `check_intersect.py` và `check_safe_frame.py`. Không dùng subagent tự chấm.
4. Xuất bản `540p <= 25 MB` gửi chủ sở hữu duyệt trước khi đăng.
