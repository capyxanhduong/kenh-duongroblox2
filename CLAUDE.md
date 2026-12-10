# Dương Roblox – Repo chuẩn (tối ưu Claude Pro)

Repo này **độc lập**. Ngôn ngữ làm việc với chủ sở hữu: **tiếng Việt**.
**Mục đích:** kho quy trình và thông số thật đã kiểm chứng để làm video hoạt hình 3D khối kiểu Roblox, tiếng Việt, dọc `9:16` (~2–2,5 phút).

## BẮT BUỘC trước khi dựng bất kỳ hình nào (chủ sở hữu chốt 2026-12-10)
1. Đọc `kinh-nghiem/tham-chieu-hinh.md`.
2. **Mở xem 3 ảnh trong `kinh-nghiem/anh-mau-ro/`** (đọc ảnh thật, không chỉ đọc mô tả).
3. Đọc `prompt/the-gioi.md`, `prompt/vat-lieu-texture.md` và mục 0 của `prompt/nhan-vat.md` (Dương tóc đỏ, dùng rig có sẵn).
4. Trước khi gửi ảnh cho chủ sở hữu, đặt cạnh ảnh mẫu và tự soát theo mục 5 của `tham-chieu-hinh.md`.
Cấm: vật liệu PBR tả thực, đèn lồng, câu đối, phong cách phố cổ.

## Bắt đầu mỗi phiên (tiết kiệm token)
Đọc theo đúng thứ tự 4 tệp gọn sau trước khi làm việc hoặc hỏi chủ sở hữu:
1. `style-chuan-ro.md` (toàn bộ thông số EEVEE, màu sắc, camera, xương, quy trình 4 cổng).
2. `tu-dien-chu-so-huu.md` (cách nói tắt của chủ sở hữu và hành động tương ứng).
3. `khoi-dong-video-moi.md` (những việc đã biết không được hỏi lại, những việc cần hỏi).
4. `quy-trinh/quy-trinh-chuan.md` (quy trình 4 cổng chi tiết).
Chỉ mở thêm `prompt/*`, `chuan-nhip-camera.md`, hoặc `kinh-nghiem/*` khi cần tra thông số sâu cho bước đang làm.

## Quy tắc hệ thống & Bảo mật
- Không lưu mật khẩu, API key, token, proxy, đăng nhập AdsPower; chỉ ghi mã profile (`Pxx`).
- Giữ ẩn danh: không để thông tin cá nhân lộ trong video, mô tả, tên file, metadata.
- Nghiên cứu (`yt-dlp`, xem video, tra cứu) chạy ngoài profile trình duyệt kênh, không cookie, không đăng nhập.
- Gắn nhãn AI theo yêu cầu nền tảng; kiểm tra bản quyền hình/nhạc/giọng/kịch bản trước khi đăng.
- Không nhân bản giọng người thật khác khi chưa có phép.

## Luật riêng & Phân công AI (đã chốt)
- **Engine:** **Chỉ dùng EEVEE** (đã bỏ Cycles).
- **Giọng đọc:** **Đã bỏ VoiceStudio**. Giọng do chủ sở hữu gửi file vào; lấy mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`).
- **Phân công AI (Claude làm sếp):** Claude dựng thế giới, camera, ánh sáng, look-dev, soi lỗi, kịch bản; Gemini đối chiếu/phân tích ảnh mẫu; DeepSeek viết mã thuần các hàm/script dễ đặc tả. **Bỏ Telegram.**
- **Bản quyền phong cách:** Học phong cách hình, nhịp, cấu trúc kể của kênh mẫu; trang phục và bối cảnh Việt riêng; **không** dùng tên/logo/tài sản thật của Roblox; asset ngoài chỉ dùng CC0 hoặc CC BY (ghi `CREDITS.txt`).
- **Ngoại lệ Shorts:** Video dọc `9:16` dài ~2–2,5 phút.
- **Tài nguyên PC:** Dừng nếu ổ C `< 15 GB` (cần `>= 40 GB` trước khi quay); tối đa 2 tiến trình Blender song song; gửi bản `540p <= 25 MB` khi chủ sở hữu dùng điện thoại.
- **Tự chấm điểm:** Theo `tu-cham-diem-video.md` (subagent độc lập, tối đa 3 vòng; mục kiểm 3D là gợi ý linh hoạt theo đánh giá của chủ sở hữu).

## Thư mục đầu ra (tách khỏi repo cũ)
- Mọi video render, khung PNG và giọng đọc của repo này để riêng trong `C:\Projects\kenh-duongroblox2-out\<ten-video>\` (không dùng `C:\Projects\kenh-botocdo-out\` của repo cũ). Thư mục này nằm ngoài repo, không commit.

## Ghi nhớ bền (gọn nhưng đủ ý)
- Chỉ ghi **kinh nghiệm làm video** vào `kinh-nghiem/nhat-ky-nhanh.md` (lời chủ sở hữu + cách hiểu `[suy luận]` + số đo/lệnh thật). **Không** ghi lỗi cài đặt/kết nối công cụ hay API vào nhật ký.
- "Gọn" = bỏ chữ thừa và ý lặp, **không** bớt thông tin kỹ thuật.
- Sau mỗi cụm việc hoặc trước khi nén phiên (`/compact`), gộp bài học mới vào `style-chuan-ro.md` / `prompt/*`, commit và push (không push file `.mp4` hay file nặng).
