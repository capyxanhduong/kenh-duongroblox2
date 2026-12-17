# VẬT LIỆU chuẩn Rô: khối nhựa sạch (chủ sở hữu chốt 2026-12-10, bổ sung 2026-12-11)

## 1. LUẬT CẤM
- **Cấm texture PBR tả thực** (ảnh chụp bề mặt: gạch, vữa, ngói, đá cuội, ván gỗ, đất...), kể cả CC0.
- **Cấm câu đối.** Chỉ hai thứ bị cấm: ảnh PBR tả thực và câu đối. **Được dùng khi kịch bản hợp** (chốt 2026-12-15, khớp `CLAUDE.md` và `chuan-duong.md`): đá, gỗ, gạch vẽ hoa văn, đèn lồng, đèn treo, phố cổ.
- Nhân vật và tường sơn không nhiễu hạt, vết bẩn. Đá, gỗ, gạch vẽ hoa văn được có sắc loang và mạch (chốt 2026-12-15).

## 1b. LUẬT TEXTURE CÓ CHỌN LỌC (chốt 2026-12-11)
- **Nhân vật (da, tóc, quần áo) và tường sơn: luôn mịn 100%.** Không bump, không noise sần.
- **Bề mặt thế giới được dùng hoa văn vẽ:** tường gạch, tường đá, nền đá lát, mặt gỗ, sắt gỉ. Làm bằng thủ tục hoặc vẽ tay, vẫn cấm ảnh chụp PBR.

## 1c. Công thức nhân vật (`tools/blender/lookdev_ro.py`)
| Thứ | Thông số |
|---|---|
| Nhựa da, áo, quần | Roughness 0,40; Specular IOR Level 0,35; gỡ mọi node Bump |
| Da | vàng kem sáng (255,222,125) `#FFDE7D` = `DA_MOI` trong `lookdev_ro.py` (chốt 2026-12-17; trước đó vàng ấm 250,188,82), đổi cả trên bảng mặt lẫn bàn tay; Saturation ảnh mặt = 1,0 |
| Tóc Dương | luôn đỏ; mặc định tóc rig (`toc_duong`, đỏ đậm, hai mái vuốt), đổi `kieu_toc`/`mau_toc` theo `chuan-duong.md` mục 2 |
| AO | lớp AO nhân trong bộ ghép, xa 0,7 m, mạnh 0,85, **che khỏi trời theo độ sâu** (không che thì trời đen) |
| Ánh sáng | trời 0,52; nắng chính 5,3 ấm; đèn phụ 0,40; hắt mặt 0,95 ấm (hắt lạnh làm da vàng ám xanh rêu); exposure +0,05 |
| DOF | **tắt** (`use_dof = False`, khoá cứng Tầng 1): hậu cảnh và biển hiệu phải sắc nét. Bật thử bằng biến môi trường `BAT_DOF=1` |
| Nền phố | tường kem ngà, mái/cửa/hiên màu dịu; cuối phố là nhà và cụm cây dịu màu, **không đồi xanh neon** |

## 2. Công thức mặc định
| Bề mặt | Màu | Roughness | Ghi chú |
|---|---|---|---|
| Nhựa khối nhân vật | một màu bão hoà (nổi hơn nền) | 0,35–0,45 | bo cạnh nhỏ để bắt sáng |
| Tường sơn, đồ vật nền | màu dịu | 0,5–0,75 | mịn, không sần |
| Đường | `#6B7079` | 0,75 | |
| Vỉa hè, bó vỉa | `#D8C9A8`, `#EFE6D2` | 0,7 | khe là hình học |
| Gỗ | nâu `#8A5530`, xen `#9C6438` giữa các ván | 0,6 | mỗi ván một khối |
| Gạch | tường `#C9692E`, viên nổi xen `#B95A24` / `#D9793A` | 0,65 | viên gạch là khối mỏng |
| Ngói | `#B8402C` xen `#A53522` | 0,55 | hàng ngói là gờ nổi |
| Kính cửa sổ | `#5FB8E8` + vạch sáng chéo | 0,2 | |
| Mây | trắng, phát sáng nhẹ | 0,9 | |

## 3. Hoa văn
Làm bằng **hình học** hoặc **hai sắc màu xen kẽ**. Được phép ảnh vẽ phẳng kiểu hoạt hình do mình tự vẽ (mặt nhân vật, ảnh in áo quần, biển hiệu).

## 4. Ngoại lệ duy nhất
Ảnh in áo quần và mặt trong `duong_rig.blend` (tự vẽ).

## 5. Ghi chú
`tools/tai-polyhaven/`, `tools/blender/tai-nguyen/polyhaven/`, `tools/blender/lang_mau.py` là thử nghiệm đã bị bác ngày 2026-12-10. **Không dùng.**

Asset ngoài (nếu có) chỉ CC0 hoặc CC BY, ghi `CREDITS.txt`.
