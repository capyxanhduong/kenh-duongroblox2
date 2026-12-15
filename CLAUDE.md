# Dương Roblox – Repo chuẩn (tối ưu Claude Pro)

Repo này **độc lập**. Ngôn ngữ làm việc với chủ sở hữu: **tiếng Việt**.
**Mục đích:** kho quy trình và thông số thật đã kiểm chứng để làm video hoạt hình 3D khối kiểu Roblox, tiếng Việt, dọc `9:16` (~2–2,5 phút).

## Chuẩn Dương và thế giới (tự nạp, đứng trên mọi ví dụ khác)
@chuan-duong.md

## Nguồn chuẩn duy nhất khi dựng cảnh (chốt 2026-12-15)
**Đọc `prompt/giao-an-phim-ngan-duong.md` trước khi dựng bất kỳ cảnh nào.** Đây là Single Source of Truth cho cả kênh: Tầng 1 khoá cứng (chất liệu, Dương, khung `9:16`, phụ đề, xuất file, kiểm lỗi) và Tầng 2 linh hoạt (số shot, độ dài shot, nhịp cắt, góc máy, đường đi camera, tông màu, ánh sáng).
- **Tầng 2 không có định mức.** Không tự đếm hay ép chỉ tiêu (số cú lia, số góc lạ, số shot, giây mỗi shot). Mọi số đo trong `chuan-nhip-camera.md`, `prompt/goc-may.md` và `kinh-nghiem/*` chỉ là tham khảo.
- **Bảng Đạo Diễn 8 cột:** mẫu ở `prompt/bang-canh-mau.md`, mỗi tập lập trước khi dựng.
- **Tệp tra cứu, KHÔNG tự đọc:** `kinh-nghiem/02_bang-110-shot-xuyen-suot-24fps-ke-ve-ban-do.md` và `kinh-nghiem/tu-duy-dao-dien.md` là `reference-only` (phần dựng cần dùng của tu-duy đã gộp vào mục 3 và mục 9 của giáo án). Chỉ mở khi chủ sở hữu chỉ định hoặc cần xem ví dụ nối cảnh cụ thể. Tên riêng trong tệp mẫu (Rô, Hội Dẫn Đường...) chỉ để học cấu trúc, sản phẩm dùng Dương và kịch bản của kênh mình.

## Phân vai (chốt 2026-12-15)
- **Gemini + chủ sở hữu = Đạo diễn và Biên kịch:** chốt kịch bản thoại, sắc thái tập, cấu trúc hồi, trật tự hiện hình, lập Bảng Đạo Diễn 8 cột.
- **Claude Code = Tổ dựng 3D, Look-dev, Animation, VFX:** dựng theo từng cụm 1–3 shot được giao, tuân thủ Tầng 1 khoá cứng và Bảng 8 cột. **Không tự bịa hay sửa kịch bản, không thêm bớt thoại, không ép định mức góc máy.**

## BẮT BUỘC trước khi dựng bất kỳ hình nào (chủ sở hữu chốt 2026-12-10)
0. Đọc `prompt/giao-an-phim-ngan-duong.md` (nguồn chuẩn duy nhất, xem trên).
1. Đọc `kinh-nghiem/tham-chieu-hinh.md`.
2. Đọc `kinh-nghiem/keyframe-net.md`, **mở xem tờ ghép đúng việc** trong `kinh-nghiem/anh-mau-ro/keyframe-net/` (đọc ảnh thật, không chỉ đọc mô tả).
3. Đọc `prompt/the-gioi.md`, `prompt/vat-lieu-texture.md` và mục 0 của `prompt/nhan-vat.md` (Dương tóc đỏ, dùng rig có sẵn).
4. Trước khi gửi ảnh cho chủ sở hữu, đặt cạnh ảnh mẫu và tự soát theo mục 5 của `tham-chieu-hinh.md`.
5. **Cảnh có người:** đọc `thu-vien/nhan-vat/README.md` và mở xem ảnh trong `thu-vien/nhan-vat/anh/`. Dùng đúng dàn nhân vật, 24 mặt, 20 cảm xúc ở đó; nhân vật phải **sống** (chớp mắt, nói, thở, mặt và dáng đổi cùng nhau). Không dựng người bằng khối tay.
Cấm: ảnh chụp PBR tả thực, câu đối. **Được dùng** (chủ sở hữu chốt 2026-12-15, khi kịch bản hợp): đá, gỗ, gạch vẽ hoa văn, đèn lồng, đèn treo, phố cổ.

## Bắt đầu mỗi phiên (tiết kiệm token)
Đọc theo đúng thứ tự các tệp gọn sau trước khi làm việc hoặc hỏi chủ sở hữu:
1. `style-chuan-ro.md` (toàn bộ thông số EEVEE, màu sắc, camera, xương, quy trình 4 cổng).
2. `kinh-nghiem/tham-chieu-hinh.md` (chuẩn đối chiếu hình ảnh với mẫu Rô).
3. `thu-vien/nhan-vat/README.md` (và các file JSON mô tả nhân vật nếu có).
4. `tu-dien-chu-so-huu.md` (cách nói tắt của chủ sở hữu và hành động tương ứng).
5. `khoi-dong-video-moi.md` (những việc đã biết không được hỏi lại, những việc cần hỏi).
6. `quy-trinh/quy-trinh-chuan.md` (quy trình 4 cổng chi tiết).
Chỉ mở thêm `prompt/*`, `chuan-nhip-camera.md`, hoặc `kinh-nghiem/*` khi cần tra thông số sâu cho bước đang làm (riêng `kinh-nghiem/02_bang-110-shot-...` chỉ mở khi chủ sở hữu chỉ định).

## Quy tắc hệ thống & Bảo mật
- Không lưu mật khẩu, API key, token, proxy, đăng nhập AdsPower; chỉ ghi mã profile (`Pxx`).
- Giữ ẩn danh: không để thông tin cá nhân lộ trong video, mô tả, tên file, metadata.
- Nghiên cứu (`yt-dlp`, xem video, tra cứu) chạy ngoài profile trình duyệt kênh, không cookie, không đăng nhập.
- Gắn nhãn AI theo yêu cầu nền tảng; kiểm tra bản quyền hình/nhạc/giọng/kịch bản trước khi đăng.
- Không nhân bản giọng người thật khác khi chưa có phép.

## Luật riêng & Phân công AI (đã chốt)
- **Engine:** **Chỉ dùng EEVEE** (đã bỏ Cycles).
- **Giọng đọc:** **Đã bỏ VoiceStudio**. Giọng do chủ sở hữu gửi file vào; lấy mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`).
- **Phân công AI (2× Claude Pro luân phiên):**
  - **Gemini Pro (cùng chủ sở hữu, Đạo diễn và Biên kịch):** Phân tích mẫu Rô, chốt kịch bản và Bảng Đạo Diễn 8 cột, soi duyệt ảnh lưới / video `540p` (`<= 25 MB`).
  - **Claude Code (2× Claude Pro luân phiên, Tổ dựng):** Đảm nhiệm Look-dev, dựng thế giới `goc_pho_ro`, dựng & sửa cảnh `tools/blender/`, diễn xuất, VFX theo bảng 8 cột; khi gần chạm giới hạn thì đổi tài khoản và mở phiên mới gọn theo từng cụm nhỏ (1–3 cảnh).
  - **DeepSeek:** Chỉ chạy script cố định (`faster-whisper`, FFmpeg, `bang_anh.py`), không dùng debug Blender.
- **Bản quyền phong cách:** Học phong cách hình, nhịp, cấu trúc kể của kênh mẫu; trang phục và bối cảnh Việt riêng; **không** dùng tên/logo/tài sản thật của Roblox; asset ngoài chỉ dùng CC0 hoặc CC BY (ghi `CREDITS.txt`).
- **Ngoại lệ Shorts:** Video dọc `9:16` dài ~2–2,5 phút.
- **Tài nguyên PC:** Dừng nếu ổ C `< 15 GB` (cần `>= 40 GB` trước khi quay); tối đa 2 tiến trình Blender song song; gửi bản `540p <= 25 MB` khi chủ sở hữu dùng điện thoại.
- **Soi duyệt & Kiểm tra:** Gemini Pro soi ảnh lưới / video `540p` kết hợp 2 script kiểm tra tự động (`check_intersect.py`, `check_safe_frame.py`). Không dùng subagent tự chấm 3 vòng.

## Thư mục đầu ra (tách khỏi repo cũ)
- Mọi video render, khung PNG và giọng đọc của repo này để riêng trong `C:\Projects\kenh-duongroblox2-out\<ten-video>\` (không dùng `C:\Projects\kenh-botocdo-out\` của repo cũ). Thư mục này nằm ngoài repo, không commit.

## Ghi nhớ bền
1. Tự động ghi ngay 1 dòng vào `kinh-nghiem/nhat-ky-nhanh.md` (đuôi `| chưa`) ngay sau mỗi góp ý/duyệt của chủ sở hữu hoặc lỗi hệ thống cần tránh lặp lại (không ghi lỗi cài đặt/cú pháp vặt, không hỏi lại).
2. Trước khi `git commit` hoặc `/compact`, bắt buộc gộp mọi dòng `| chưa` vào file chuẩn (`style-chuan-ro.md`, `prompt/*`, `kinh-nghiem/tham-chieu-hinh.md`) rồi đổi thành `| có: <file>`.
3. Xong mỗi tập video, dọn `kinh-nghiem/nhat-ky-nhanh.md` chỉ giữ tối đa 20 dòng mới nhất (các bài học dài hạn đã gộp có thể tóm 1 dòng vào `kinh-nghiem/README.md`).
