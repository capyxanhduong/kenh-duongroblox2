# CHUẨN DƯƠNG VÀ THẾ GIỚI (phiên nào cũng theo)

Chủ sở hữu chốt lại 2026-12-16: **giữ lõi kỹ thuật và nhận diện, mở khoá ngoại hình** để mỗi video có tạo hình hợp bối cảnh.
**Luật nhân vật chung (cả kênh, chốt 2026-12-16):** CẤM đưa dàn nhân vật làm sẵn của Tập 1 (Đội Ghi Nhớ Đường: áo công nhân/phản quang, cà vạt đỏ, khăn quàng đỏ, polo vàng, dép xỏ ngón) sang tập khác (`goi_phu` đã khoá). Mọi nhân vật, kể cả nhân vật phụ, dựng bằng `goi_nguoi` (Dương = `goi_duong`) trên khung rig chunky + nhựa mịn + hệ 24 mặt 2D, và **mỗi tập dựng mới hoàn toàn** trang phục, kiểu tóc, giày kín, màu sắc theo vai diễn của kịch bản. Dương chỉ giữ nhận diện nam trẻ tóc đỏ.
**Cổng duyệt Dàn nhân vật trước khi dựng Hồi 1 (chốt 2026-12-16):** sau khi chốt kịch bản và Bảng Đạo Diễn 8 cột, BẮT BUỘC dựng đủ dàn nhân vật theo kịch bản và xuất 1 ảnh Dàn nhân vật `bang-dan-nhan-vat-<tap>.jpg` cho chủ sở hữu + Gemini duyệt; duyệt xong mới được dựng Hồi 1. CẤM tự đẻ thêm nhân vật ngoài danh sách.

## 1. Lõi cố định của Dương

Gọi bằng `goi_duong` (thực chất là `goi_nguoi(la_duong=True)`; mọi nhân vật đều là bản sao độc lập của một rig mẫu ẩn, gọi thứ tự nào cũng được):

```python
import math
import goc_pho_ro as pho, chinh_rig_ro, actions_ro
from dien_xuat import dien
duong = pho.goi_duong((0, 3, 0), math.pi, "duong_dung", 7, 1, 1.75, kieu_toc="rig", mau_toc="#D8381E", ao_mau="#1B365D",
                      tay_mau="#F8FAFC", quan_mau="#1E293B", giay_mau="#FFFFFF", phu_kien=(("balo", "#111827"),),
                      hoa="varsity_hien_dai", bang_hoa=dict(trong="#FFFFFF"))      # tuỳ biến theo bối cảnh (ve_trang_phuc v4)
chinh_rig_ro.ap_dung_ty_le_ro(duong)                                              # ngay sau goi_duong / goi_nguoi
dien(duong, "duong", "binh_thuong"); chinh_rig_ro.cham_dat(duong)                 # đặt dáng xong thì chạm sàn z = 0
actions_ro.ap_dang(duong, actions_ro.dang("giat_minh_lui", t))                    # trong shot, t = giây từ đầu shot
actions_ro.doi_mat_moc(duong, "duong", [[0, "vui"], [0.7, "to_mo"]], t)           # đổi mặt đúng từ nhấn
```

| Cố định | Chuẩn | Nằm ở |
|---|---|---|
| Nhận diện | **nam trẻ tóc đỏ** (đỏ, đỏ cam, đỏ đậm; `mau_toc` lệch tông sẽ bị cảnh báo) | `duong_tuy_bien.py` |
| Khung rig chunky | `duong_rig.blend`, cao 1,75 m, bề ngang X và Y nhân `KX = 1,17` (đo từ khung mẫu 495, `hieu-chuan-1-1`) | `dang_duong.py`, `goi_duong` |
| Chất liệu | nhựa mịn Roughness 0,40, **không bump, không nhiễu**; da vàng kem sáng (255,222,125) `DA_MOI` | `lookdev_ro.min_nhua` |
| Mặt | bảng 24 mặt `duong` + 20 cảm xúc; nhân vật phải sống (chớp mắt, nói, thở) | `thu-vien/nhan-vat/README.md`, `dien_xuat.py` |
| Dáng nền | tay giãn ~18°, khuỷu cong, chân giãn (đã gắn vào `NEN` của `dien_xuat.py`) | `dien_xuat.py` |

**Tỷ lệ R6 (chốt 2026-12-17):** gọi `chinh_rig_ro.ap_dung_ty_le_ro(arm)` **ngay sau** `goi_duong` / `goi_nguoi` cho mọi nhân vật: xương `dau` scale `0,92` (`HE_DAU`), `dui/cang` rút `0,92` (`HE_CHAN`), bàn chân chạm sàn `z = 0,0` (không scale cả armature; đổi dáng thì gọi lại `chinh_rig_ro.cham_dat(arm)`).

**Cấm:** dựng Dương bằng khối tay, nạp thẳng `duong_rig.blend` ở script khác, bump hay nhiễu lên da/áo/tóc.

## 2. Tuỳ biến theo bối cảnh từng video (tham số của `goi_nguoi` / `goi_duong`, xử lý ở `duong_tuy_bien.ap_dung`)

| Tham số | Giá trị | Ghi chú |
|---|---|---|
| `trang_phuc` | thư mục trong `tai-nguyen/duong/trang_phuc/` (đang có `thun_do_soc`, `dong_phuc_doi`) | bộ mới = thêm thư mục 12 ảnh; **không bắt buộc** mặc `thun_do_soc` |
| `kieu_toc` | `"rig"` (sợi, hai mái vuốt), `"khoi"` (lookdev_ro.toc_moi) hoặc kiểu hình khối `"ngan"`, `"dai"`, `"bui"`, `"tet"`, `"bac"`, `"hoi"` | Dương luôn tóc đỏ; nhân vật phụ dùng mọi kiểu |
| `mau_toc` | mã hex | Dương: đỏ/đỏ cam (lệch tông bị cảnh báo); nhân vật phụ: màu bất kỳ khớp lông mày bảng mặt |
| `ao_mau`, `tay_mau`, `quan_mau` | mã hex | thay hoa văn in bằng nhựa trơn; `tay_mau` = màu riêng hai tay áo (áo trong) |
| `giay_mau`, `giay_kieu` | mã hex; `"giay"` hoặc `"bot"` | giày kín che hẳn bàn chân (không dép); bốt cao tới giữa cẳng chân |
| `phu_kien` | `kinh`, `mu`, `khan_co`, `balo`, `non_la`, `mu_vai`, `mu_long`, `khan_choang`, `tap_de`, `vay`, `ao_choang`, `cau_vai`, `khuy`; dạng tên hoặc `(tên, hex[, tham số])` | bám xương nên đi theo dáng |
| `la_duong` | `True` chỉ cho Dương | `False`: nhân vật phụ |
| `kx` | mặc định `1,17` | chỉ đổi khi chủ sở hữu duyệt |

Phụ kiện/kiểu tóc mới: thêm hàm vào `PHU_KIEN` / `_toc_khoi_hinh` trong `duong_tuy_bien.py`. Mặt (lông mày, kính, râu) lấy từ bảng `tai-nguyen/mat_ro/<mã>.png`; chọn mã có màu lông mày khớp màu tóc.
**Dàn nhân vật Tập 2** (`tools/blender/tap2_chung.py`, `TRANG_PHUC`): Dương (gile navy, áo trong kem, khăn vàng đất, bốt nâu, tóc đỏ cam), ông nội (gile len nâu, 3 khuy đồng, tóc bạc), Thị trưởng (áo choàng dài trắng kem, cầu vai và viền vàng), 8 cụ già, 16 dân làng, 2 trẻ em: mỗi người một màu, giày kín. Dựng bằng `chung.nguoi("<tên>", vị_trí, hướng, động_tác)`.
**Trang phục vẽ 2D (`hoa=`):** `tools/blender/ve_trang_phuc.py` (Pillow) vẽ 12 texture sắc nét kiểu hoạt hình (nét viền, đường may, khuy, túi, thắt lưng, gấu, giày/bốt có đế và dây buộc; KHÔNG ảnh chụp PBR) và `duong_tuy_bien` áp lên thân/tay/quần/giày. Mẫu: `gile_co_dien` (Dương), `ao_len_khuy` (ông nội, `khuy=` chọn khuy còn lại, khuy rơi có vết chỉ), `ao_choang_quy_toc` (Thị trưởng), `ao_dan_lang`, `ao_khoac_mo` (dân làng, trẻ em, cụ già). Blender không có Pillow: ảnh sinh tự động bằng Python hệ thống (đặt `PYTHON_PILLOW` nếu không tự tìm thấy) vào `tai-nguyen/trang_phuc_ve/` (đã .gitignore). Soi nhanh: `python ve_trang_phuc.py --thu --ra <tờ mẫu.jpg>`.
Động tác có sẵn trong rig: `duong_dung`, `duong_di_bo`, `duong_chi_tay`, `duong_chay`.

## 3. Thế giới

- Thế giới khối kiểu Roblox, cạnh bo; EEVEE, `9:16`, roll 0°, **use_dof = False**.
- Đủ ba lớp tiền, trung, hậu cảnh; đường phố có sinh hoạt (biển hiệu tiếng Việt, sạp, xe, cây, dây điện).
- Có một nguồn sáng chính rõ, bóng đổ rõ, mặt nhân vật luôn đọc được.
- **Ánh sáng:** `tools/blender/anh_sang_ro.py` (6 preset: `NGAY_SANG`, `DEM_XANH`, `HAM_LANH`, `BAO_DONG_DO`, `TRONG_NHA_AM`, `BINH_MINH`; `BINH_MINH` chưa đối chiếu mẫu). Preset tối có sẵn Face Fill. Dùng `cau_hinh_render` của module này (AO chỉ nhân ở điểm AO > 0 nên không làm tối trời; `lookdev_ro.ao` đã vá giống vậy 2026-12-16).
- **Vật liệu môi trường:** `tools/blender/vat_lieu_ro.py` (tường gạch, nền đá lát, sàn thép gân, ống kim loại, ván gỗ, đá công trình; có sắc độ biến thiên + bump nhẹ). Object coords là khối đơn vị: truyền `ti_le` = kích thước thật (bộ 3 số) để hoa văn đúng mét; tường đứng dùng `xoay=VL.MAT_YZ` cho gạch/đá lát. Nhân vật không dùng module này.
- **Kỹ thuật dựng cảnh POV / lòng tháp (Tập 2 Hồi 2):** POV từ mắt Dương thì ẩn thân và đầu (hide_render), chỉ giữ cánh tay vươn ra (vừa đúng cảnh, vừa qua `check_intersect`). Nhân vật đứng trên bậc/sàn: nâng gốc +0,03–0,09 m so với mặt bậc (bàn chân nghiêng chạm sàn sẽ bị báo xuyên vật). Ánh lóa cháy sáng mà cần "vòng kính dịu lóa": render 2 lớp (lóa + dịu), ghép bằng `ghep_hoi2.py`. Gốc `arm` cần giải tay bằng FK thì dùng `tap2_chung.giai_tay` (khớp Blender tới 0,000 m).
- **Dựng nhiều Hồi trong một file (Tập 2 Hồi 3):** cảnh nội thất dựng lệch xa (ví dụ 400 m theo X) để chung file với cảnh ngoài; mỗi `tap2_hoiN.py` bọc `main()` bằng `if __name__ == "__main__"` để Hồi sau `import` lại hàm dựng. Vật đổi trạng thái giữa các cảnh (cần cầu dao...) dựng sẵn cả hai trạng thái rồi bật/tắt `hide_render`, không xoá vật sau khi `check_intersect` đã dựng BVH. Tay chạm tay nắm có chủ ý sẽ bị báo giao cắt: ghi chú trong báo cáo, nhân vật nền thì cho tay lơ lửng hoặc loại khỏi phép kiểm. Tắt phát sáng cả một công trình: quét vật liệu của vật (gồm FONT/CURVE) có `Emission Strength > 0`, lưu giá trị gốc để khôi phục.
- **Cảnh có quầy, đối thoại gần (Multi-Cam):** tay rig dày ~0,31 m nên quầy cao ~0,82 m, mỗi người cách tâm quầy ít nhất 0,86 m; kính tròng đặc che mắt khi quay cận, dùng phụ kiện `kinh_gong`. Mẫu dựng: `set_tiem_dong_ho.py` + `render_cutlist.py`.
- Cấm: ảnh chụp PBR tả thực, câu đối, chép bố cục hay nhân vật của video mẫu. Được dùng khi kịch bản hợp: đá, gỗ, gạch vẽ hoa văn, đèn lồng, đèn treo, phố cổ.
- Tỷ lệ người với nhà và đồ vật: `kinh-nghiem/ty-le-ro.md`. Đồ tái sử dụng: hàm trong `goc_pho_ro.py`.
- Trước khi dựng ghi trong tiền kỳ: nơi nào, giờ nào, nguồn sáng, tông màu, số ô mẫu (`kinh-nghiem/keyframe-net.md`).

- **Từ Tập 3 (góp ý benchmark 15 s):** tường hậu cảnh lấp kín bằng kệ, tranh hoặc cửa sổ, không để mảng trống (lỗi S09); gọng kính 3D của nhân vật phụ làm mảnh hơn; chỉnh hoặc giấu dải đen của mũ tóc nền sát trán Dương để không lộ khi quay siêu cận.

## 3b. Luật chống phèn chuẩn Rô (chốt 2026-12-17)
- **Da và ánh sáng:** `DA_MOI = (255, 222, 125)`; View Transform `AgX` look `AgX - Punchy` (hoặc `Medium High Contrast`) đặt trong script dựng/render (`anh_sang_ro.cau_hinh_render` mặc định vẫn `Standard`); độ sáng `Lum 140–180`; cấm tường hậu cảnh trống trắng bệt (lấp kệ, tranh, cửa sổ).
- **Trang phục:** kịch bản hiện đại BẮT BUỘC dùng nhóm mẫu hiện đại của `ve_trang_phuc.py` v4 (`varsity_hien_dai`, `hoodie_hien_dai`, `thun_tap_de`, `ao_thun_the_thao`, `gile_co_dien`) phối tương phản cao; CẤM `ao_dan_lang`, `ao_choang_quy_toc` và bảng màu pastel xỉn cho bối cảnh hiện đại.
- **Tóc:** nhân vật chính và vai phụ quan trọng dùng `kieu_toc="rig"` (3D có lọn); không dùng tóc khối dẹt.
- **Biển hiệu và prop-insert (`bien_hieu.py`):** tách màu bản sắc theo từng địa điểm (tiệm ăn ấm, sự kiện đỏ-vàng, trường xanh-trắng, sân chơi xanh lá), cấm đúc chung một màu xanh viền vàng; thẻ/màn hình cận cảnh dùng nền tối phát sáng tương phản cao (`phat_sang` 1,4–2,2).

## 4. Ảnh đối chiếu
Bài hiệu chuẩn 1:1 (nội bộ, ngoài repo): `C:\Projects\kenh-duongroblox2-out\hieu-chuan-1-1\doi-chieu-1-1.jpg` và `bao-cao.md`.

## 5. Trước khi gửi duyệt
Dương trong lưới ảnh phải còn: tóc đỏ, nhựa mịn, mặt 24 mặt, tỷ lệ chunky. Đặt cảnh cạnh ô mẫu đã ghi; lệch tông ánh sáng/vật liệu thì sửa preset rồi mới gửi.
