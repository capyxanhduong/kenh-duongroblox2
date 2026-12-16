# Tập 2 "Tháp Ánh Sáng Của Người Bất Tử": bản giao để dựng video final (chốt 2026-12-16)

Chủ sở hữu + Gemini đã **duyệt chốt** lưới ảnh 4 Hồi (C01–C26) và lưới trang phục mới. Việc kế tiếp: dựng video final (ghép giọng đọc, xuất video).

## Trạng thái code (đã commit, mốc gần nhất `fbfbab2`)
| Hồi | File | Cảnh | Bối cảnh | Ánh sáng |
|---|---|---|---|---|
| 1 | `tools/blender/tap2_hoi1.py` | C01–C07 | quảng trường + tháp (hàm dựng dùng chung cho Hồi 3 C20 và Hồi 4) | `DEM_XANH` |
| 2 | `tap2_hoi2.py` | C08–C13 | lòng tháp đá, cầu thang xoắn ốc | `HAM_LANH` |
| 3 | `tap2_hoi3.py` | C14–C20 | phòng máy thấu kính (dựng lệch 400 m theo X) + tháp ngoài C20 | `HAM_LANH`, C20 `DEM_XANH` |
| 4 | `tap2_hoi4.py` | C21–C26 | quảng trường bình minh | C21 `DEM_XANH`, C22–C26 `BINH_MINH` |
Dùng chung: `tap2_chung.py` (FK giải tay, máy quay, **dàn nhân vật `TRANG_PHUC`**), `ghep_hoi2.py` / `ghep_hoi3.py` / `ghep_hoi4.py` (ghép lưới), `ve_trang_phuc.py` (trang phục vẽ 2D).

Lệnh mẫu (mỗi file): `blender -b --factory-startup --python-exit-code 1 -P tap2_hoiN.py -- --ra <thư mục> [--canh C08,C09] [--u 0,0.5,1] [--mau 32] [--kiem] [--luoi] [--luu-blend] [--cam=x,y,z,tx,ty,tz,lens]`
- `--luoi` = một ảnh đại diện mỗi cảnh (`LUOI_U`); không có `--luoi` thì render ảnh theo các giá trị `--u` (0 = đầu cảnh, 1 = cuối; máy nội suy êm đầu êm cuối).
- Với tham số âm trong `--cam` phải viết `--cam=...` (có dấu =). Ở Hồi 3 tọa độ x phải cộng 400 (phòng máy lệch `ROOM`).
- Blender: `out\blender-5.0.1-windows-x64\blender.exe`. Tối đa 2 tiến trình Blender cùng lúc; ảnh final `--mau 32`.
- Python hệ thống có Pillow (Blender không có): `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`; `ve_trang_phuc` tự gọi nó, cần thì đặt `PYTHON_PILLOW`. Lần dựng đầu sinh texture khoảng 80 giây (cache ở `tai-nguyen/trang_phuc_ve/`, đã .gitignore).

## Luật và quyết định đã chốt (đừng làm ngược)
- **Nhân vật:** CẤM dàn Tập 1 (Đội Ghi Nhớ Đường); `goi_phu` khoá. Mọi người dựng bằng `goi_nguoi` (hoặc `tap2_chung.nguoi("<tên>", vị_trí, hướng, động_tác)`) trên rig chunky + nhựa mịn + 24 mặt. Dương: tóc đỏ cam, gile navy, áo trong kem, khăn vàng đất, bốt nâu. Ông nội: len nâu, khuy đồng (Hồi 1 đủ 4 khuy, Hồi 3–4 còn 3 vì khuy rơi ở bậc 50, C10). Thị trưởng: áo choàng kem viền vàng. Dân/cụ/trẻ: `TRANG_PHUC["dan0..15"]`, `["cu0..7"]`, `["be1","be2"]`.
- **Ánh sáng/hậu kỳ:** `anh_sang_ro.cau_hinh_render` đã có Color Balance, Fog Glow, Vignette 10%; preset tối có Rim Light; `BINH_MINH` 3 điểm màu (chưa đối chiếu mẫu, nhưng đã duyệt bằng mắt).
- **Vật liệu:** `vat_lieu_ro.da_cong_trinh` kiểu Voronoi theo viên + khe sắc (không loang mây).
- **Sửa riêng của Hồi 4:** C21 bảng số "0" sáng 0,15 và không có sao; sao chỉ từ C22; C24 hai cánh cửa đá phẳng áp hai trụ cổng; C25 góc 3/4, kính lúp xanh nhạt không loá.
- **C20 bảng số "1000"** (tối mờ) cho khớp C06–C07.
- **C13** là ảnh ghép 2 lớp + ảnh C15: chạy `tap2_hoi2.py --luoi --canh C13` rồi `ghep_hoi2.py <thư mục> <lưới> --c15 <luoi_C15.png> --c13-ra <C13.png>`. Dựng lại C13 mỗi khi C15 đổi.

## Điều chưa làm / cần để ý cho video final
1. **Chưa có render chuyển động.** Mọi script mới xuất ảnh tĩnh. Video cần render chuỗi khung theo `u` (và dùng `dien_xuat.song()` cho chớp mắt, nói, thở) với `tg` giây của từng cảnh trong `CANH` (đang là **dự kiến**). Có giọng thì chạy `faster-whisper large-v3` (`vad_filter=True`) lấy mốc từ rồi sửa `tg`.
2. **Giọng đọc:** chủ sở hữu gửi file; chưa có.
3. **Các file `.blend` trong thư mục out đã cũ** (dựng trước khi đổi dàn nhân vật, trang phục, compositor). Muốn lưu lại phải chạy lại từng script với `--luu-blend`.
4. **Lưới Hồi 1–3 cũ** (`...\tap2-hoi1\final-hoi1`, `tap2-hoi2\luoi-hoi2-C08-C13.jpg`, `tap2-hoi3\luoi-hoi3-C14-C20.jpg`) chụp **trước** khi thay dàn nhân vật và hậu kỳ; chỉ C02, C04, C18, C23, C24, C25 đã được duyệt với giao diện mới (`tap2-hoi4\luoi-tong-the-moi.jpg`, `luoi-trang-phuc-moi.jpg`). Các cảnh còn lại nên render lại bằng code hiện tại rồi soi nhanh trước khi dựng video.
5. `--kiem`: Hồi 1, 2, 4 sạch. Hồi 3 còn đúng hai chỗ **tay chạm tay nắm có chủ ý** (C16 cụ già với tay quay, C17 ông nội với cần cầu dao); cụ già nền đã loại khỏi phép kiểm (tay họ luôn ở tay quay). Sau đợt trang phục chỉ mới kiểm lại C04, C18, C23, C25.
6. Hồi 3 nặng: mỗi lần chạy nạp cảnh khoảng 1,5 phút; `--kiem` cả Hồi mất vài phút.
7. Lưới/ảnh thử nằm ngoài repo: `C:\Projects\kenh-duongroblox2-out\tap2-hoi1..4\`.

## Video bản duyệt 540p (đã dựng 2026-12-16)
Mục "Điều chưa làm" 1–2 đã xong. Ra file `..\kenh-duongroblox2-out\thap-anh-sang\thap-anh-sang-540p.mp4` (24 fps, 16 samples).
1. `python tools/blender/tap2_moc.py <tu.json> 169.456` -> `video/thap-anh-sang/canh.json` + `phu_de.ass` (tu.json: mốc từng từ từ faster-whisper).
2. `blender -b --factory-startup --python-exit-code 1 -P tools/blender/tap2_dong.py -- --hoi N --ra <dir>` (N = 1..4; chạy tiếp được, `--de` để render đè). Đo thật: 2 tiến trình, khoảng 2 giờ.
3. `python tools/blender/tap2_video.py <dir> <giong.mp3> <out.mp4>` (ghép C13, loudnorm, phụ đề, <= 25 MB).
Bẫy: rig nhân bản đặt tên có đuôi `.001`, so tên vật phải tách đuôi.

## Bản v2 (2026-12-16)
- `tools/blender/tap2_v2.py`: diễn xuất/ánh sáng bổ sung cho C01, C04, C06, C07, C10, C16, C18, C19, C20, C25. `tap2_am.py`: nhạc nền + tiếng động tự tổng hợp (im 129,0-132,2 s).
- Phụ đề đặt ở y = 70% (`pos(270,672)`). Luật góp ý: phụ đề 68-72% không đè bảng số; cảnh không đứng im; hiệu ứng đúng câu lời đọc.
- Kiểm trên chuyển động: `tap2_dong.py -- --hoi N --canh ... --ra <dir> --kiem`. Ngoại lệ chấp nhận: C16 tay nắm tay quay.
- Render lại cảnh sửa: thêm `--canh` và `--de`; giữ 2 luồng Blender, chia khung đều.
- Final một lệnh (chưa chạy thử ở 1080): `python tools/blender/tap2_video.py ../kenh-duongroblox2-out/thap-anh-sang/render-final ../kenh-duongroblox2-out/thap-anh-sang/giong.mp3 ../kenh-duongroblox2-out/thap-anh-sang/final.mp4 --final 1080x1920 --mau 32`
