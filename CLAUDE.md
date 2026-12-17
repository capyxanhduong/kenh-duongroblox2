# Dương Roblox – Repo chuẩn (tối ưu Claude Pro)

Repo **độc lập**. Ngôn ngữ làm việc với chủ sở hữu: **tiếng Việt**.
**Mục đích:** kho quy trình và thông số đã kiểm chứng để làm video hoạt hình 3D khối kiểu Roblox, tiếng Việt, dọc `9:16` (~2–2,5 phút).

## Chuẩn Dương và thế giới (tự nạp)
@chuan-duong.md

## Bắt đầu mỗi phiên (chỉ đọc 3 thứ)
1. `chuan-duong.md` (đã tự nạp ở trên).
2. `prompt/giao-an-phim-ngan-duong.md`: **Single Source of Truth**. Tầng 1 khoá cứng (chất liệu, khung `9:16`, phụ đề, xuất file, kiểm lỗi), Tầng 2 linh hoạt theo sắc thái; riêng **nhịp cắt, cỡ cảnh, chuyển động máy, độ sáng** theo chuẩn đo từ 5 video Rô (giáo án mục 1B và 8).
3. **Kịch bản của tập đang làm** (+ `cutlist_<tap>.json` khi đã có; Bảng Đạo Diễn 8 cột `prompt/bang-canh-mau.md` chỉ khi chủ sở hữu đưa).

## Tra cứu khi cần (KHÔNG tự đọc đầu phiên)
`style-chuan-ro.md` (thông số EEVEE, camera, xương) · `khoi-dong-video-moi.md` · `quy-trinh/quy-trinh-chuan.md` (3 Cổng duyệt, **đọc khi bắt đầu tập mới**) · `prompt/vat-lieu-texture.md` · `prompt/the-gioi.md` · `prompt/nhan-vat.md` · `prompt/goc-may.md` · `chuan-nhip-camera.md` · `tu-dien-chu-so-huu.md` · `kinh-nghiem/*` (`tham-chieu-hinh.md`, `keyframe-net.md` + tờ ghép trong `kinh-nghiem/anh-mau-ro/keyframe-net/`, `ty-le-ro.md`) · `thu-vien/nhan-vat/README.md` (cảnh có người) · `kinh-nghiem/02_bang-110-shot-...` và `tu-duy-dao-dien.md` (`reference-only`, chỉ mở khi chủ sở hữu chỉ định).
## Allowlist 10 module lõi duy nhất được dùng (`tools/blender/`)
`chinh_rig_ro.py` (HE_DAU = 0.92, HE_CHAN = 0.92, chân chạm z = 0) · `actions_ro.py` (18 hành động R6 + đổi mặt giữa shot) · `bien_hieu.py` (biển hiệu/LED/đồng hồ chữ Việt) · `render_cutlist.py` (quay đa góc: đọc `.blend` + `cutlist.json`) · `ve_trang_phuc.py` (trang phục 2D v4, Pillow) · `duong_tuy_bien.py` (tóc, phụ kiện, áp trang phục) · `lookdev_ro.py` (nhựa mịn, da `DA_MOI`) · `anh_sang_ro.py` (6 preset + Compositor) · `goc_pho_ro.py` (`goi_nguoi`, `goi_duong`, đồ cảnh) · `check_intersect.py` + `check_safe_frame.py` (kiểm lỗi).
Được kèm: phụ thuộc nội bộ của chúng (`nen.py`, `dien_xuat.py`, `ve_mat_ro.py`, `dang_duong.py`, `doi_trang_phuc.py`), `vat_lieu_ro.py` (vật liệu môi trường) và script riêng của tập đang làm, viết mới (`tap<N>_*.py`, vd `tap3_chung.py`).
**CẤM đọc, import hay copy logic từ các file lưu trữ cũ:** `tap2_*`, `the_gioi*.py`, `dien.py`, `may.py`, `ghep_hoi*.py`.

## Nhịp dựng: 3 Cổng duyệt thủ công (chốt 2026-12-17, chi tiết `quy-trinh/quy-trinh-chuan.md`)
Chủ sở hữu đưa Kịch bản + file Voice; Claude chạy bán tự động và **DỪNG đúng 3 Cổng**: (1) Tạo hình: ảnh dàn nhân vật + ảnh đạo cụ; (2) Cutlist, bối cảnh, góc máy: bảng text cutlist rồi lưới ảnh theo Hồi (mỗi Hồi một `.blend` có `Cam_S01..Cam_Sxx` trong collection `Cameras`); (3) video `540p`, rồi Final. Chủ sở hữu có thể mở `.blend` trong Blender GUI (`Shift + ~` bay W/A/S/D, `Ctrl + Alt + Numpad 0`, `Ctrl + S`) chỉnh `Cam_Sxx`; `render_cutlist.py` ưu tiên khung gốc đó rồi cộng chuyển động tương đối, script dựng lại Hồi **không bao giờ ghi đè góc máy đã chỉnh tay**. Mỗi Cổng sửa tối đa 1 lượt lỗi chí mạng, theo mã cảnh.

## Phân vai
- **Chủ sở hữu = Đạo diễn và người duyệt 3 Cổng thủ công:** đưa Kịch bản + Voice, duyệt từng Cổng, có thể tự chỉnh `Cam_Sxx` trong Blender GUI. Gemini chỉ là cố vấn tuỳ chọn khi chủ sở hữu muốn, không phải điều kiện để qua Cổng.
- **Claude Code = Tổ sản xuất bán tự động độc lập:** nhận Kịch bản + Voice → tự chạy Whisper lấy mốc từ và tạo `.ass` (`68–72%`), tự lập `cutlist.json` đạt chỉ số Rô, tự dựng nhân vật, đạo cụ, bối cảnh, rồi DỪNG đúng 3 Cổng. **Không tự sửa kịch bản, không thêm bớt thoại.**
- Kiểm lỗi: `check_intersect.py` và `check_safe_frame.py` phải 0 lỗi trước mỗi Cổng; không dùng subagent tự chấm.

## Luật riêng
- **Engine:** chỉ EEVEE. **use_dof = False.** Cảnh có người: nhân vật phải sống, mọi người đều dùng rig Dương (nhân bản), không dựng người bằng khối tay.
- **Nhân vật (chốt 2026-12-16):** **CẤM** đưa dàn nhân vật làm sẵn của Tập 1 (Đội Ghi Nhớ Đường: áo công nhân/phản quang, cà vạt đỏ, khăn quàng đỏ, polo vàng, dép xỏ ngón) sang tập khác; `goc_pho_ro.goi_phu` đã khoá. Mọi người (Dương và nhân vật phụ) dựng bằng **`goc_pho_ro.goi_nguoi`** (hoặc `goi_duong`) trên khung rig chunky + nhựa mịn + 24 mặt 2D, và **dựng mới hoàn toàn trang phục, kiểu tóc, giày kín, màu sắc cho từng vai** của từng tập (tham số `duong_tuy_bien.ap_dung`). Mỗi người một bộ, không nhân bản y hệt. Dương chỉ giữ nhận diện nam trẻ tóc đỏ.
- **Giọng đọc:** chủ sở hữu gửi file; Claude lấy mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`).
- **Cổng 1 (Tạo hình) trước khi dựng bối cảnh:** `bang-dan-nhan-vat-<tap>.jpg` + `bang-dao-cu-<tap>.jpg`; CẤM tự đẻ thêm nhân vật ngoài danh sách kịch bản.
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
