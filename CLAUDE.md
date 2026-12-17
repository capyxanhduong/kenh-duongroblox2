# Dương Roblox – Repo chuẩn (tối ưu Claude Pro)

Repo **độc lập**. Ngôn ngữ làm việc với chủ sở hữu: **tiếng Việt**.
**Mục đích:** kho quy trình và code đã kiểm chứng để làm video hoạt hình 3D khối kiểu Roblox, tiếng Việt, dọc `9:16` (~2–2,5 phút).

## Chuẩn Dương và thế giới (tự nạp)
@chuan-duong.md

## Bắt đầu mỗi phiên (chỉ đọc 3 thứ)
1. `chuan-duong.md` (đã tự nạp ở trên).
2. `quy-trinh/quy-trinh-chuan.md`: 3 Cổng duyệt, chỉ số nhịp Rô, cổng tự kiểm `kiem_chuan_ro.py` (đọc khi bắt đầu tập mới).
3. **Kịch bản của tập đang làm** (+ `cutlist_<tap>.json` khi đã có).
Ghi nhớ bền: `kinh-nghiem/nhat-ky-nhanh.md`.

## Module lõi đang sống (`tools/blender/`, chạy trong Blender trừ khi ghi khác)
- Nhân vật và diễn xuất: `chinh_rig_ro.py` (HE_DAU = 0.92, HE_CHAN = 0.92, chân chạm z = 0) · `actions_ro.py` (18 hành động R6, đổi mặt giữa shot) · `duong_tuy_bien.py` · `ve_trang_phuc.py` (trang phục 2D v4, Pillow) · `lookdev_ro.py` (nhựa mịn, `DA_MOI`) · `ve_mat_ro.py` · `goc_pho_ro.py` (`goi_nguoi`, `goi_duong`) · phụ thuộc: `nen.py`, `dang_duong.py`, `dien_xuat.py`.
- Bối cảnh, ánh sáng, quay: `anh_sang_ro.py` (6 preset; AgX + `AgX - Punchy` khoá cứng) · `vat_lieu_ro.py` (gạch, đá, gỗ, `kinh_bong`, `nhua_duong`, ống kim loại) · `do_canh_hien_dai.py` (đường, nhà phố, mái hiên, biển treo, cột đèn, đạo cụ vỉa hè) · `bien_hieu.py` (biển/LED chữ Việt) · `render_cutlist.py` (quay đa góc, đọc `.blend` + `cutlist.json`) · `set_tiem_dong_ho.py` (mẫu dựng nhiều máy).
- Kiểm lỗi: `check_intersect.py` + `check_safe_frame.py` (trong Blender) · `kiem_chuan_ro.py` (Python hệ thống: `--anh` đo Lum/Contrast/Saturation, `--cutlist` đo nhịp).
- Ngoài Blender: `tools/phien-am/phien_am.py` (Whisper lấy mốc từ + `.ass`) · `tools/do-nhip/chin_chi_so.py` (9 chỉ số trên video).
- Tập đang làm: `tap3_chung.py`, `tap3_dan_nhan_vat.py`, `tap3_dao_cu.py`, `tap3_set_pho.py`; tập mới viết script riêng `tap<N>_*.py`.
- Tài nguyên giữ lại: `tools/blender/tai-nguyen/{duong,mat_ro,mat_duong.png}`.

**`_archive/` chỉ là kho lưu trữ (`docs/` tài liệu cũ, `legacy/` code và tài nguyên Tập 1–2): CẤM đọc, import hay copy logic từ đó.** Chủ sở hữu chỉ định mới mở.

## Nhịp dựng: 3 Cổng duyệt thủ công (chi tiết `quy-trinh/quy-trinh-chuan.md`)
Chủ sở hữu đưa Kịch bản + Voice; Claude chạy bán tự động và **DỪNG đúng 3 Cổng**: (1) Tạo hình: ảnh dàn nhân vật + đạo cụ; (2) Cutlist, bối cảnh, góc máy: bảng text cutlist rồi lưới ảnh theo Hồi (mỗi Hồi một `.blend` có `Cam_S01..Cam_Sxx` trong collection `Cameras`); (3) video `540p`, rồi Final. Chủ sở hữu có thể chỉnh `Cam_Sxx` trong Blender GUI; script dựng lại **không bao giờ ghi đè góc máy đã chỉnh tay**. Mỗi Cổng sửa tối đa 1 lượt lỗi chí mạng, theo mã cảnh.

## Phân vai
- **Chủ sở hữu = Đạo diễn và người duyệt 3 Cổng.** Gemini chỉ là cố vấn tuỳ chọn.
- **Claude Code = Tổ sản xuất bán tự động:** Kịch bản + Voice → Whisper mốc từ + `.ass` (`68–72%`) → `cutlist.json` đạt chỉ số Rô → dựng người, đạo cụ, bối cảnh → DỪNG đúng 3 Cổng. **Không tự sửa kịch bản, không thêm bớt thoại.**
- **Tự kiểm trước mỗi Cổng:** `check_intersect.py` và `check_safe_frame.py` 0 lỗi + `kiem_chuan_ro.py` PASS. Chưa PASS thì tự sửa, **CẤM gửi chủ sở hữu**. Không dùng subagent tự chấm.

## Luật riêng
- **Engine:** chỉ EEVEE, `use_dof = False`. Cảnh có người: mọi người dùng rig Dương (nhân bản), không dựng người bằng khối tay.
- **Nhân vật:** CẤM đưa dàn nhân vật Tập 1 (Đội Ghi Nhớ Đường) sang tập khác. Mọi người dựng bằng `goc_pho_ro.goi_nguoi` (hoặc `goi_duong`), **dựng mới trang phục, tóc, giày kín, màu cho từng vai** của từng tập. Dương chỉ giữ nhận diện nam trẻ tóc đỏ.
- **Giọng đọc:** chủ sở hữu gửi file; mốc từng từ bằng `faster-whisper large-v3` (`vad_filter=True`).
- **Cổng 1 trước khi dựng bối cảnh:** `bang-dan-nhan-vat-<tap>.jpg` + `bang-dao-cu-<tap>.jpg`; CẤM tự đẻ nhân vật ngoài danh sách kịch bản.
- **Bản quyền:** học phong cách, nhịp, cấu trúc kể; trang phục và bối cảnh Việt riêng; không dùng tên/logo/tài sản thật của Roblox; asset ngoài chỉ CC0/CC BY (ghi `CREDITS.txt`); không chép nhân vật/bố cục/tên riêng của video mẫu.
- **Tài nguyên PC:** dừng nếu ổ C `< 15 GB` (cần `>= 40 GB` trước khi quay); tối đa 2 tiến trình Blender; gửi bản `540p <= 25 MB` khi chủ sở hữu dùng điện thoại.

## Bảo mật
Không lưu mật khẩu, API key, token, proxy, đăng nhập AdsPower (chỉ mã profile `Pxx`). Giữ ẩn danh trong video/mô tả/tên file/metadata. Gắn nhãn AI theo nền tảng; kiểm bản quyền hình/nhạc/giọng/kịch bản trước khi đăng; không nhân bản giọng người thật khác khi chưa có phép.

## Đầu ra
Video render, khung PNG, giọng đọc ở `C:\Projects\kenh-duongroblox2-out\<ten-video>\` (ngoài repo, không commit).

## Ghi nhớ bền
1. Sau mỗi góp ý/duyệt của chủ sở hữu hoặc lỗi cần tránh lặp lại: ghi 1 dòng vào `kinh-nghiem/nhat-ky-nhanh.md` (đuôi `| chưa`).
2. Trước `git commit` hoặc `/compact`: gộp mọi dòng `| chưa` vào file chuẩn (`chuan-duong.md` hoặc `quy-trinh-chuan.md`) rồi đổi thành `| có: <file>`.
3. Xong mỗi tập: giữ `nhat-ky-nhanh.md` tối đa 20 dòng mới nhất.
