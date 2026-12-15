# CHUẨN DƯƠNG VÀ THẾ GIỚI (phiên nào cũng theo)

Chủ sở hữu chốt lại 2026-12-16: **giữ lõi kỹ thuật và nhận diện, mở khoá ngoại hình** để mỗi video có tạo hình hợp bối cảnh.

## 1. Lõi cố định của Dương

Gọi bằng **một hàm duy nhất** `goi_duong` (gọi **TRƯỚC** mọi người khác; Dương thứ hai trở đi nhân bản bằng `nhan_ban`):

```python
import goc_pho_ro as pho
from dien_xuat import dien
duong = pho.goi_duong((0, 3, 0), math.pi, "duong_dung", 7, 1)                 # mặc định: thun_do_soc, tóc rig
duong = pho.goi_duong((0, 3, 0), math.pi, "duong_dung", 7, 1, 1.75, "dong_phuc_doi",
                      kieu_toc="khoi", mau_toc="#C8321E", quan_mau="#222A3A", giay_mau="#F2F2F0",
                      phu_kien=("kinh", ("mu", "#2B6CB0")))                   # tuỳ biến theo bối cảnh
dien(duong, "duong", "ngac_nhien")
```

| Cố định | Chuẩn | Nằm ở |
|---|---|---|
| Nhận diện | **nam trẻ tóc đỏ** (đỏ, đỏ cam, đỏ đậm; `mau_toc` lệch tông sẽ bị cảnh báo) | `duong_tuy_bien.py` |
| Khung rig chunky | `duong_rig.blend`, cao 1,75 m, bề ngang X và Y nhân `KX = 1,17` (đo từ khung mẫu 495, `hieu-chuan-1-1`) | `dang_duong.py`, `goi_duong` |
| Chất liệu | nhựa mịn Roughness 0,40, **không bump, không nhiễu**; da vàng ấm (250,188,82) | `lookdev_ro.min_nhua` |
| Mặt | bảng 24 mặt `duong` + 20 cảm xúc; nhân vật phải sống (chớp mắt, nói, thở) | `thu-vien/nhan-vat/README.md`, `dien_xuat.py` |
| Dáng nền | tay giãn ~18°, khuỷu cong, chân giãn (đã gắn vào `NEN` của `dien_xuat.py`) | `dien_xuat.py` |

Chưa khớp mẫu (ghi nhận): chân Dương dài hơn mẫu ~8%, đầu nhỏ hơn mẫu ~10%; scale armature không sửa được, muốn khớp phải scale riêng xương `dau` và rút ngắn `dui/cang`.

**Cấm:** dựng Dương bằng khối tay, nạp thẳng `duong_rig.blend` ở script khác, bump hay nhiễu lên da/áo/tóc.

## 2. Tuỳ biến theo bối cảnh từng video (tham số của `goi_duong`)

| Tham số | Giá trị | Ghi chú |
|---|---|---|
| `trang_phuc` | thư mục trong `tai-nguyen/duong/trang_phuc/` (đang có `thun_do_soc`, `dong_phuc_doi`) | bộ mới = thêm thư mục 12 ảnh; **không bắt buộc** mặc `thun_do_soc` |
| `kieu_toc` | `"rig"` (sợi, hai mái vuốt) hoặc `"khoi"` (tóc khối dựng bằng hình học) | luôn là tóc đỏ |
| `mau_toc` | mã hex đỏ/đỏ cam | |
| `ao_mau`, `quan_mau` | mã hex | thay hoa văn in bằng nhựa trơn |
| `giay_mau` | mã hex | thêm giày che chân/dép in sẵn |
| `phu_kien` | `"kinh"`, `"mu"`, `"khan_co"`, `"balo"` hoặc `(tên, hex)` | bám xương nên đi theo dáng |
| `kx` | mặc định `1,17` | chỉ đổi khi chủ sở hữu duyệt |

Phụ kiện mới: thêm hàm vào `PHU_KIEN` trong `duong_tuy_bien.py`. **Chưa kiểm bằng ảnh** (chỉ kiểm dựng được, bám xương đúng); soi ở lưới ảnh đầu tiên của Hồi dùng nó.

## 3. Thế giới

- Thế giới khối kiểu Roblox, cạnh bo; EEVEE, `9:16`, roll 0°, **use_dof = False**.
- Đủ ba lớp tiền, trung, hậu cảnh; đường phố có sinh hoạt (biển hiệu tiếng Việt, sạp, xe, cây, dây điện).
- Có một nguồn sáng chính rõ, bóng đổ rõ, mặt nhân vật luôn đọc được.
- **Ánh sáng:** `tools/blender/anh_sang_ro.py` (6 preset: `NGAY_SANG`, `DEM_XANH`, `HAM_LANH`, `BAO_DONG_DO`, `TRONG_NHA_AM`, `BINH_MINH`; `BINH_MINH` chưa đối chiếu mẫu). Preset tối có sẵn Face Fill. Dùng `cau_hinh_render` của module này (AO chỉ nhân ở điểm AO > 0 nên không làm tối trời; `lookdev_ro.ao` đã vá giống vậy 2026-12-16).
- **Vật liệu môi trường:** `tools/blender/vat_lieu_ro.py` (tường gạch, nền đá lát, sàn thép gân, ống kim loại, ván gỗ, đá công trình; có sắc độ biến thiên + bump nhẹ). Object coords là khối đơn vị: truyền `ti_le` = kích thước thật (bộ 3 số) để hoa văn đúng mét; tường đứng dùng `xoay=VL.MAT_YZ` cho gạch/đá lát. Nhân vật không dùng module này.
- **Dương Tập 2 (đã duyệt):** `ao_mau="#4B6B38"`, `quan_mau="#2A2F3E"`, `giay_mau="#4A3326"`, `phu_kien=(("khan_co", "#D9A93A"))`, tóc rig.
- **Kỹ thuật dựng cảnh POV / lòng tháp (Tập 2 Hồi 2):** POV từ mắt Dương thì ẩn thân và đầu (hide_render), chỉ giữ cánh tay vươn ra (vừa đúng cảnh, vừa qua `check_intersect`). Nhân vật đứng trên bậc/sàn: nâng gốc +0,03–0,09 m so với mặt bậc (bàn chân nghiêng chạm sàn sẽ bị báo xuyên vật). Ánh lóa cháy sáng mà cần "vòng kính dịu lóa": render 2 lớp (lóa + dịu), ghép bằng `ghep_hoi2.py`. Gốc `arm` cần giải tay bằng FK thì dùng `tap2_chung.giai_tay` (khớp Blender tới 0,000 m).
- **Dựng nhiều Hồi trong một file (Tập 2 Hồi 3):** cảnh nội thất dựng lệch xa (ví dụ 400 m theo X) để chung file với cảnh ngoài; mỗi `tap2_hoiN.py` bọc `main()` bằng `if __name__ == "__main__"` để Hồi sau `import` lại hàm dựng. Vật đổi trạng thái giữa các cảnh (cần cầu dao...) dựng sẵn cả hai trạng thái rồi bật/tắt `hide_render`, không xoá vật sau khi `check_intersect` đã dựng BVH. Tay chạm tay nắm có chủ ý sẽ bị báo giao cắt: ghi chú trong báo cáo, nhân vật nền thì cho tay lơ lửng hoặc loại khỏi phép kiểm. Tắt phát sáng cả một công trình: quét vật liệu của vật (gồm FONT/CURVE) có `Emission Strength > 0`, lưu giá trị gốc để khôi phục.
- Cấm: ảnh chụp PBR tả thực, câu đối, chép bố cục hay nhân vật của video mẫu. Được dùng khi kịch bản hợp: đá, gỗ, gạch vẽ hoa văn, đèn lồng, đèn treo, phố cổ.
- Tỷ lệ người với nhà và đồ vật: `kinh-nghiem/ty-le-ro.md`. Đồ tái sử dụng: hàm trong `goc_pho_ro.py`.
- Trước khi dựng ghi trong tiền kỳ: nơi nào, giờ nào, nguồn sáng, tông màu, số ô mẫu (`kinh-nghiem/keyframe-net.md`).

## 4. Ảnh đối chiếu
Bài hiệu chuẩn 1:1 (nội bộ, ngoài repo): `C:\Projects\kenh-duongroblox2-out\hieu-chuan-1-1\doi-chieu-1-1.jpg` và `bao-cao.md`. Bảng Dương cũ: `thu-vien/anh-phong-cach/duong-chuan.jpg` (chỉ để tham khảo tóc/da/mặt gốc).

## 5. Trước khi gửi duyệt
Dương trong lưới ảnh phải còn: tóc đỏ, nhựa mịn, mặt 24 mặt, tỷ lệ chunky. Đặt cảnh cạnh ô mẫu đã ghi; lệch tông ánh sáng/vật liệu thì sửa preset rồi mới gửi.
