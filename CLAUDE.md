# Dương Roblox – Repo chuẩn (tối ưu Claude Pro)

Repo **độc lập**. Ngôn ngữ làm việc với chủ sở hữu: **tiếng Việt**.
**Mục đích:** kho quy trình và thông số đã kiểm chứng để làm video hoạt hình 3D khối kiểu Roblox, tiếng Việt, dọc `9:16` (~2–2,5 phút).

## Chuẩn Dương và thế giới (tự nạp)
@chuan-duong.md

## Bắt đầu mỗi phiên (chỉ đọc 3 thứ)
1. `chuan-duong.md` (đã tự nạp ở trên).
2. `prompt/giao-an-phim-ngan-duong.md`: **Single Source of Truth**. Tầng 1 khoá cứng (chất liệu, khung `9:16`, phụ đề, xuất file, kiểm lỗi), Tầng 2 linh hoạt theo sắc thái; riêng **nhịp cắt, cỡ cảnh, chuyển động máy, độ sáng** theo chuẩn đo từ 5 video Rô (giáo án mục 1B và 8).
3. **Bảng Đạo Diễn 8 cột của tập đang làm** (mẫu: `prompt/bang-canh-mau.md`).

## Tra cứu khi cần (KHÔNG tự đọc đầu phiên)
`style-chuan-ro.md` (thông số EEVEE, camera, xương) · `khoi-dong-video-moi.md` · `quy-trinh/quy-trinh-chuan.md` (4 cổng) · `prompt/vat-lieu-texture.md` · `prompt/the-gioi.md` · `prompt/nhan-vat.md` · `prompt/goc-may.md` · `chuan-nhip-camera.md` · `tu-dien-chu-so-huu.md` · `kinh-nghiem/*` (`tham-chieu-hinh.md`, `keyframe-net.md` + tờ ghép trong `kinh-nghiem/anh-mau-ro/keyframe-net/`, `ty-le-ro.md`) · `thu-vien/nhan-vat/README.md` (cảnh có người) · `kinh-nghiem/02_bang-110-shot-...` và `tu-duy-dao-dien.md` (`reference-only`, chỉ mở khi chủ sở hữu chỉ định).
Module dùng ngay: `tools/blender/anh_sang_ro.py` (6 preset ánh sáng + Compositor chung), `vat_lieu_ro.py` (vật liệu môi trường), `goc_pho_ro.py` (`goi_nguoi`, `goi_duong`, đồ cảnh), `duong_tuy_bien.py` (trang phục, tóc, phụ kiện), `ve_trang_phuc.py` (vẽ trang phục 2D bằng Pillow), `check_intersect.py` + `check_safe_frame.py` (kiểm lỗi). Module của quy trình Multi-Cam (chốt 2026-12-17): `chinh_rig_ro.py` (tỷ lệ đầu +10% / chân -8%), `actions_ro.py` (thư viện hành động R6 + đổi mặt giữa shot), `bien_hieu.py` (biển hiệu/LED/đồng hồ chữ Việt), `render_cutlist.py` (động cơ quay đa góc đọc `.blend` + `cutlist.json`).

## Nhịp dựng: Multi-Cam Cutlist (chốt 2026-12-17)
1. Mỗi Hồi dựng trọn **1 bối cảnh `.blend`** chứa sẵn các camera `Cam_S01..Cam_Sxx` trong collection `Cameras`.
2. Chủ sở hữu có thể mở `.blend` trong Blender GUI (`Shift + ~` bay W/A/S/D, `Ctrl + Alt + Numpad 0`, `Ctrl + S`) để chỉnh góc máy trực quan. `render_cutlist.py` **luôn ưu tiên khung gốc của `Cam_Sxx` trong `.blend`**, rồi tự cộng chuyển động tương đối (`push_in/pan/tilt/orbit/shake`). Script dựng lại Hồi không được ghi đè góc máy đã chỉnh tay.
3. Xuất **một tấm lưới ảnh đại diện theo Hồi** (`540x960`, có mã cảnh) để Gemini + chủ sở hữu duyệt **một lần**; sửa **tối đa 1 lượt lỗi chí mạng** (chỉ theo mã cảnh, gom theo Hồi) rồi xuất Final. Không render ảnh thử ngoài lưới.

## Phân vai
- **Gemini + chủ sở hữu = Đạo diễn và Biên kịch:** chốt kịch bản thoại, cấu trúc hồi, lập Bảng Đạo Diễn 8 cột, soi duyệt ảnh lưới / video `540p` (`<= 25 MB`).
- **Claude Code = Tổ dựng 3D, Look-dev, Animation, VFX:** dựng theo Bảng 8 cột, tuân thủ Tầng 1. **Không tự sửa kịch bản, không thêm bớt thoại; giữ chuẩn nhịp và cỡ cảnh ở giáo án, không đếm chỉ tiêu góc lạ hay cú lia.**
- DeepSeek: chỉ chạy script cố định (`faster-whisper`, FFmpeg, `bang_anh.py`).
- Soi duyệt: Gemini soi lưới/540p kết hợp `check_intersect.py` và `check_safe_frame.py`; không dùng subagent tự chấm.

## Luật riêng
- **Engine:** chỉ EEVEE. **use_dof = False.** Cảnh có người: nhân vật phải sống, mọi người đều dùng rig Dương (nhân bản), không dựng người bằng khối tay.
- **Nhân vật (chốt 2026-12-16):** **CẤM** đưa dàn nhân vật làm sẵn của Tập 1 (Đội Ghi Nhớ Đường: áo công nhân/phản quang, cà vạt đỏ, khăn quàng đỏ, polo vàng, dép xỏ ngón) sang tập khác; `goc_pho_ro.goi_phu` đã khoá. Mọi người (Dương và nhân vật phụ) dựng bằng **`goc_pho_ro.goi_nguoi`** (hoặc `goi_duong`) trên khung rig chunky + nhựa mịn + 24 mặt 2D, và **dựng mới hoàn toàn trang phục, kiểu tóc, giày kín, màu sắc cho từng vai** của từng tập (tham số `duong_tuy_bien.ap_dung`). Mỗi người một bộ, không nhân bản y hệt. Dương chỉ giữ nhận diện nam trẻ tóc đỏ. Dàn Tập 2 nằm ở `tap2_chung.TRANG_PHUC`.
- **Giọng đọc:** chủ sở hữu gửi file; mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`).
- **Cổng duyệt Dàn nhân vật trước khi dựng Hồi 1 (chốt 2026-12-16):** sau khi chốt kịch bản và Bảng Đạo Diễn 8 cột, BẮT BUỘC dựng đủ dàn nhân vật theo kịch bản và xuất 1 ảnh Dàn nhân vật `bang-dan-nhan-vat-<tap>.jpg` cho chủ sở hữu + Gemini duyệt; duyệt xong mới được dựng Hồi 1. CẤM tự đẻ thêm nhân vật ngoài danh sách.
- **Bản quyền:** học phong cách hình, nhịp, cấu trúc kể; trang phục và bối cảnh Việt riêng; không dùng tên/logo/tài sản thật của Roblox; asset ngoài chỉ CC0/CC BY (ghi `CREDITS.txt`); không chép nhân vật/bố cục/tên riêng của video mẫu.
- **Tài nguyên PC:** dừng nếu ổ C `< 15 GB` (cần `>= 40 GB` trước khi quay); tối đa 2 tiến trình Blender; gửi bản `540p <= 25 MB` khi chủ sở hữu dùng điện thoại.

## Bảo mật
Không lưu mật khẩu, API key, token, proxy, đăng nhập AdsPower (chỉ mã profile `Pxx`). Giữ ẩn danh trong video/mô tả/tên file/metadata. Nghiên cứu chạy ngoài profile trình duyệt kênh. Gắn nhãn AI theo nền tảng; kiểm bản quyền hình/nhạc/giọng/kịch bản trước khi đăng; không nhân bản giọng người thật khác khi chưa có phép.

## Đầu ra
Video render, khung PNG, giọng đọc ở `C:\Projects\kenh-duongroblox2-out\<ten-video>\` (ngoài repo, không commit).

## Ghi nhớ bền
1. Sau mỗi góp ý/duyệt của chủ sở hữu hoặc lỗi cần tránh lặp lại: ghi 1 dòng vào `kinh-nghiem/nhat-ky-nhanh.md` (đuôi `| chưa`).
2. Trước `git commit` hoặc `/compact`: gộp mọi dòng `| chưa` vào file chuẩn rồi đổi thành `| có: <file>`.
3. Xong mỗi tập: giữ `nhat-ky-nhanh.md` tối đa 20 dòng mới nhất.
