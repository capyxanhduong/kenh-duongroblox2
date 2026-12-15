# CHUẨN DƯƠNG VÀ THẾ GIỚI (phiên nào cũng theo, không tự chế)

Chủ sở hữu yêu cầu 2026-12-15: **một Dương duy nhất, một phong cách thế giới duy nhất**, đẹp và hợp từng kịch bản. Kịch bản chỉ được đổi trang phục, bối cảnh, tông màu.

## 1. Dương là ai (CỐ ĐỊNH mọi tập)

Gọi bằng **một hàm duy nhất**, hàm này tự gắn tạo hình chuẩn:

```python
import goc_pho_ro as pho
from dien_xuat import dien
duong = pho.goi_duong((0, 3, 0), math.pi, "duong_dung", 7, 1, 1.75, "thun_do_soc")   # gọi TRƯỚC mọi người khác
dien(duong, "duong", "ngac_nhien")
```

| Phần | Chuẩn | Nằm ở |
|---|---|---|
| Khối người, tỷ lệ | rig `tools/blender/tai-nguyen/duong/duong_rig.blend`, cao 1,75 m | `goi_duong` |
| Tóc | **tóc cũ của rig** (chủ sở hữu chốt 2026-12-15): đỏ đậm, sợi, hai mái vuốt (`toc_duong`, lót `mu_toc`). Không dùng `lookdev_ro.toc_moi` | có sẵn trong rig |
| Da, chất liệu | nhựa mịn Roughness 0,40, không bump; da vàng ấm (250,188,82), chủ sở hữu chốt 2026-12-15 | `lookdev_ro.min_nhua`, `DA_MOI` |
| Mặt | bảng 24 mặt `duong`, 20 cảm xúc | `thu-vien/nhan-vat/README.md`, `dien_xuat.py` |

**Dáng đứng kiểu Rô (2026-12-15):** tay giãn ra khoảng 18°, khuỷu hơi cong, chân giãn và chùng nhẹ. Đã gắn sẵn vào dáng nền `NEN` của `dien_xuat.py`, nên mọi nhân vật gọi `dien()` hay `song()` đều đứng như vậy. Không đứng khép chân buông tay. Ảnh so sánh: `out/lookdev-thu/dang-dung-pho.jpg`.

**Cấm:** tự dựng Dương bằng khối tay, nạp thẳng `duong_rig.blend` ở script khác, đổi tóc, mặt, da hay tỷ lệ theo ý riêng, lấy nhân vật khác (hoặc nhân vật trong ảnh mẫu Rô) làm Dương.

## 2. Được đổi theo kịch bản

- **Trang phục:** tham số `trang_phuc`. Đang có `thun_do_soc` (đồ thường, mặc định) và `dong_phuc_doi`. Bộ mới: thêm một thư mục 12 ảnh trong `tai-nguyen/duong/trang_phuc/`, giữ nguyên đầu, tóc, mặt.
- **Phụ kiện, biến thể tuổi:** chỉ khi kịch bản cần; vẫn giữ tóc đỏ và mặt.

## 3. Thế giới

**Cố định:**
- Thế giới khối kiểu Roblox, cạnh bo, mỗi vật một màu rõ, chi tiết bằng hình học (gờ cửa, khung kính, bậc, bó vỉa). EEVEE, khung 9:16, roll 0°.
- Đủ ba lớp tiền, trung, hậu cảnh. Đường phố phải có sinh hoạt: biển hiệu tiếng Việt đọc được, sạp, xe, cây, dây điện. Không để mặt đường trống quá 1/4 khung.
- Ánh sáng có một nguồn chính rõ, bóng đổ rõ, mặt nhân vật luôn đọc được.
- Người so đúng cỡ với cửa và vỉa hè.
- Cấm: ảnh PBR tả thực, câu đối, chép bố cục hay nhân vật của video mẫu.
- Được dùng khi kịch bản hợp (chốt 2026-12-15): đá, gỗ, gạch vẽ hoa văn, đèn lồng, đèn treo, phố cổ. Cảnh mẫu thử: `tools/blender/thu_canh_ngo.py` (hàm `da`, `van`, `den_long`).

**Đổi theo kịch bản:** địa điểm, thời điểm, thời tiết, tông màu. Trước khi dựng, ghi trong tiền kỳ: nơi nào, giờ nào, nguồn sáng, tông màu, và **số ô mẫu** đối chiếu (`kinh-nghiem/keyframe-net.md`).

**Tỷ lệ người với nhà và đồ vật:** theo số đo Rô trong `kinh-nghiem/ty-le-ro.md` (Rô dựng nhà, cửa, đồ vật to hơn cỡ thật so với người).

**Đồ tái sử dụng:** dựng từ `tools/blender/goc_pho_ro.py` (nhà, cây, cột điện, sạp, biển, mây). Đồ mới làm thành hàm trong đó để tập sau dùng lại, không viết bản riêng.

## 4. Ảnh chuẩn Dương

**Bảng chuẩn của Dương (đã duyệt 2026-12-15):** `thu-vien/anh-phong-cach/duong-chuan.jpg`. Render lại để đối chiếu:

```powershell
out\blender-5.0.1-windows-x64\blender.exe -b --factory-startup -P tools\blender\bang_duong.py -- out\lookdev-thu\bang-duong.jpg
```

Ảnh `thu-vien/anh-phong-cach/duong-va-bieu-cam.jpg` là bản thử cũ có kiểu tóc khác, **không** dùng làm mẫu tóc.

## 5. Trước khi gửi duyệt
Đặt Dương của cảnh cạnh bảng chuẩn: tóc, mặt, da, tỷ lệ phải y hệt. Đặt cảnh cạnh ô mẫu đã ghi. Lệch thì sửa rồi mới gửi.
