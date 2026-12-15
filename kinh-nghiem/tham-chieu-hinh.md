# Tham chiếu hình: ĐỌC VÀ XEM ẢNH TRƯỚC KHI DỰNG

Chủ sở hữu yêu cầu 2026-12-10. Lý do: phiên trước dựng thế giới theo số đo (nhịp, độ động máy) mà không xem hình mẫu, ra phong cách lệch (màu phẳng trống, rồi phố cổ đèn lồng, câu đối).

## 1. Xem ảnh mẫu trước (mở bằng công cụ đọc ảnh, không chỉ đọc chữ)
Theo [keyframe nét](keyframe-net.md): mở tờ ghép đúng việc đang làm trong `kinh-nghiem/anh-mau-ro/keyframe-net/` (dựng người: `BANG-1`, `BANG-2`; dựng cảnh: `BANG-4`, `BANG-5`).

Ảnh là khung của video Rô Tới Chơi. **Chỉ để học phong cách**, không đưa vào sản phẩm, không chép thiết kế nhân vật hay bối cảnh của họ.

## 2. Kết luận hình ảnh
- **Khối nhựa kiểu Roblox, bề mặt sạch**, màu bão hoà, mỗi vật một màu rõ. Không phải ảnh thật.
- **Chi tiết đến từ hình học**: bó vỉa, khung cửa sổ thụt sâu, mái hiên, lan can, cột, biển hiệu, dây điện, đồ vật.
- [Q] Trong ảnh mẫu, tường gạch, ván gỗ, đất cát có **hoa văn vẽ kiểu hoạt hình**. Mình được làm hoa văn đó bằng vật liệu vẽ hoặc hình học (chốt 2026-12-15); **cấm ảnh chụp PBR**.
- **Nắng một hướng, bóng đổ rõ**, trời xanh đậm chuyển nhạt, mây khối trắng.
- **Đóng khung gần**: người chiếm khoảng nửa khung trở lên ở cảnh trung; luôn có ít nhất 2 lớp trước sau.
- **Trang phục bão hoà** để tách khỏi nền.

## 3. Nhân vật chính
**Dương tóc đỏ**, rig `tools/blender/tai-nguyen/duong/duong_rig.blend`. Thông số tạo hình ở `prompt/nhan-vat.md` mục 0. Không dựng Dương bằng khối tay.

## 4. Nguồn
| Thứ | Trong repo này | Gốc |
|---|---|---|
| Rig Dương, bộ áo `thun_do_soc`, hàm thay áo | `tools/blender/tai-nguyen/duong/` | `C:\Projects\duongroblox\assets\` (chép 2026-12-10) |
| Style bible (3 profile, màu, góc máy) | `kinh-nghiem/style-bible-ro.md` | `C:\Projects\duongroblox\refs\style_bible.md` |
| Khung mẫu Rô | `kinh-nghiem/anh-mau-ro/` | `C:\Projects\duongroblox\refs\HdVuuyiIx7A\shot_frames\` |
| Thế giới, vật liệu | `prompt/the-gioi.md`, `prompt/vat-lieu-texture.md` | chủ sở hữu chốt 2026-12-10 |

`kenh-botocdo` (Bo Tóc Đỏ, đám mây cảm xúc) là **kênh khác**, không dùng làm chuẩn cho repo này.

## 5. Trước khi gửi ảnh cho chủ sở hữu
Đặt ảnh mình cạnh ảnh mẫu và tự trả lời: (1) bề mặt có sạch và bão hoà như mẫu không; (2) có bóng đổ rõ không; (3) khung có chỗ nào trống to không; (4) Dương có đúng tóc đỏ, áo sọc, và đủ to không; (5) có lọt câu đối, vật liệu ảnh chụp thật không.

## Bài học gộp từ nhật ký (2026-12-11)
- Lỗi Tập 1 chủ sở hữu chốt: đường nhựa sạch (không cỏ, đá, mảnh vụn); không có cục mây trắng bẹt đơn độc; không cắt trán, tóc đỏ hay nửa mặt ở mép khung; tay không che chữ đạo cụ; nhà biến mất gọn; cảnh lạnh cuối phim vẫn giữ tóc đỏ và áo vàng tươi. Cú lia vào/ra góc lớn (40–45°) quăng mặt ra mép khung: giữ dưới 12° khi có chủ thể. Hue Correct kéo riêng dải đỏ, vàng sau khi rút bão hoà.
- Lỗi hệ thống: `check_intersect` cũ báo BVH = 0 giả (allow-list so chuỗi con, toạ độ cục bộ, `than`/`dau` là khớp rỗng). Thêm luật kiểm mới phải thử ngược (bật lại lỗi cũ xem có bắt không). Không tra `sc.objects[tên]` trong vòng lặp mỗi khung (40 s); giữ tham chiếu vật (0,3 s mỗi khung).
