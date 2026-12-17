# Keyframe nét: mở trước khi dựng nhân vật và thế giới

60 khung 1080x1920 trích từ 14 video Rô Tới Chơi (chủ sở hữu yêu cầu 2026-12-15). Ảnh nằm ở `kinh-nghiem/anh-mau-ro/keyframe-net/`, **không commit** (`.gitignore`). Đường dẫn tuyệt đối trên máy này: `C:\Projects\kenh-duongroblox2\kinh-nghiem\anh-mau-ro\keyframe-net\`. Phiên mới cứ mở thư mục này là thấy đủ ảnh. Đừng chạy `git clean -x` trong repo: lệnh đó xoá cả file bị `.gitignore`, kể cả ảnh này.

**Chỉ học phong cách.** Không chép mặt, tóc, trang phục, phụ kiện, chữ biển hiệu, bố cục nguyên khung của họ. Cậu tóc đỏ cam trong mẫu (dây chuyền ngôi sao) chỉ để học khối tóc, mặt và diễn xuất. Dương vẫn là rig riêng: tóc đỏ, áo đỏ sọc trắng, quần xanh đen (`prompt/nhan-vat.md` mục 0).

## Mẫu ưu tiên: chủ sở hữu khen 2026-12-15 (mở trước các nhóm khác)

Ba video gốc của mẫu ưu tiên đã chép vào `kinh-nghiem/anh-mau-ro/video-goc/` (`mflANEFGv4o`, `Z26CZjGdkYo`, `WKYVVdab1pE`), cũng bị `.gitignore` chặn.

Ba video dưới đây có đủ trong nhà, ngoài trời, ban đêm, nhân vật và thế giới. Mỗi nhóm có 48 khung liền nhau (khoảng 2,5 s một khung) và một tờ ghép `BANG-0*.jpg`.

| Nhóm | Video | Chủ sở hữu khen |
|---|---|---|
| `0a-the-gioi-dep-nhat` | Kẻ vẽ bản đồ (`mflANEFGv4o`) | **Chất lượng thế giới tốt nhất.** Phố đá, cống ngầm, phòng máy, tháp đồng hồ. |
| `0b-texture-anh-sang` | Ba tiếng gõ (`Z26CZjGdkYo`) | Texture thế giới, ánh sáng, đồ vật tốt; "mọi thứ tốt". |
| `0c-nha-di-dong-vat` | Ngôi nhà biết đi (`WKYVVdab1pE`), 16 khung đầu là Chuyện cười hoá đá (`POwJ0lNxCjU`) | Cảnh nhà di chuyển; con vật (cá voi, chim cánh cụt) dựng giống thật. |

**Tông màu theo từng kịch bản, không cố định.** Chủ sở hữu thấy ba video có ba tông khác nhau và mỗi tông hợp với kịch bản của nó: ấm cam nâu (Ba tiếng gõ), lúc nắng vàng lúc đỏ nguy hiểm lúc xanh lạnh (Kẻ vẽ bản đồ), trời xanh biển ngọc và đêm xanh thẫm (Ngôi nhà biết đi). Chọn tông từ nội dung tập, ghi vào tiền kỳ, rồi giữ nhất quán trong tập.

**Đã chốt 2026-12-15:** đá, gỗ, gạch vẽ hoa văn, đèn lồng, đèn treo, phố cổ được dùng khi kịch bản hợp. Ảnh chụp PBR vẫn cấm.

## Cách dùng (tiết kiệm token)

Mở **một tờ ghép** đúng việc đang làm, rồi mới mở 1–2 ảnh gốc cùng nhóm để soi nét.

| Việc | Tờ ghép (trong `anh-mau-ro/keyframe-net/`) |
|---|---|
| Chất thế giới, texture, ánh sáng, tông theo kịch bản | `BANG-0a-*`, `BANG-0b-*`, `BANG-0c-*` (mẫu ưu tiên) |
| Tạo hình, tỷ lệ, tóc Dương | `BANG-1-dang-nhan-vat.jpg` |
| Mặt và cảm xúc | `BANG-2-mat-bieu-cam.jpg` |
| Tay, ngồi, cầm đạo cụ | `BANG-3-tay-va-dao-cu.jpg` |
| Phố, nhà, đường, trời | `BANG-4-the-gioi-ngay.jpg` |
| Trong nhà | `BANG-5-noi-that.jpg` |
| Đêm, mưa, màu theo cảm xúc | `BANG-6-dem-va-mau.jpg` |
| Góc máy, đặc tả | `BANG-7-goc-may.jpg` |

## Điều thấy trên hình (quan sát bằng mắt, chưa phải số đo dựng)

**Nhân vật** (nhóm 1, 2)
- Tỷ lệ toàn thân ước từ một khung chính diện: đầu kể cả tóc khoảng 30%, thân khoảng 28%, chân khoảng 42% chiều cao. Đầu to, hẹp hơn thân một chút; tay hơi dạng ra khỏi thân.
- Da vàng cam trơn, khối nhựa mịn bo cạnh, không hoa văn da.
- Tóc là nhiều lọn khối nhọn, có thể tích và bóng đổ riêng, nhìn từ sau lưng vẫn nhận ra người.
- Mặt 2D: mắt trắng to có con ngươi biết liếc, lông mày đổi mạnh, miệng nhỏ đổi hình; thêm má hồng, mắt sao, nước mắt, gân giận.
- Đầu nghiêng và thân xoay theo cảm xúc; ít khi đứng thẳng mặt thường.

**Thế giới** (nhóm 4, 5)
- Màu bão hoà, mỗi căn nhà một màu và một chất liệu; hoa văn gạch, ván, đá lát rõ (mình làm bằng vật liệu vẽ hoặc hình học, theo `prompt/the-gioi.md`, cấm ảnh PBR).
- Trời xanh đậm ở đỉnh, mây khối; cây tán chùm làm nền sau dãy nhà.
- Đường có vạch, vỉa hè lát ô, cột đèn, xe, thùng rác, sạp hàng, biển tiếng Việt đọc được.
- Trong nhà: đồ đạc đúng nghề của người ở đó, một nguồn sáng chính rõ màu.

**Sáng, máy, chữ** (nhóm 6, 7)
- Mỗi trạng thái truyện một tông: nắng ấm, đêm xanh thẫm có cửa sổ vàng, nguy hiểm đỏ, máy móc xanh lạnh.
- Cảnh tối vẫn đọc được mặt.
- Phụ đề 1–3 chữ, trắng viền đen, từ nhấn đỏ, khoảng 68% chiều cao.
- Ghi chú chủ sở hữu 2026-12-11 (nhật ký): nhân vật nhựa mịn, da sạch, có AO và tương phản, tắt xoá phông, nền dịu để người bật. Một số khung mẫu có mờ hậu cảnh: theo lời chủ sở hữu, không theo khung mẫu.

## Chọn mẫu theo tình huống kịch bản

| Tình huống trong lời kể | Nhóm / tên ảnh |
|---|---|
| Mở truyện "Ở ... này" | 4: `thi-tran-co-nhin-cao`, `pho-mien-tay`, `khu-pho-nhin-tu-tren` |
| Giới thiệu Dương | 1: `toc-do-toan-than-chinh-dien`, `toc-do-toan-than-ngoai-pho` |
| Dương đi, làm việc, phản ứng | 1: `toc-do-vut-rac-dang-dong`; 3: `ngoi-bam-may-tinh`, `gio-the-len` |
| Đối thoại hai người | 1: `toc-do-qua-vai`; 3: `hai-nguoi-doi-thoai-lop-hoc`; 5: `nha-go-ban-an` |
| Phát hiện manh mối | 7: `dac-ta-man-hinh`, `dac-ta-tay`; 2: `soc-ha-mieng`, `hoang-hot` |
| Buồn, hối hận | 2: `khoc`, `nhan-mat-kho-chiu`; 6: `phong-toi-dem` |
| Bí mật, nguy hiểm | 6: `ham-do-nguy-hiem`, `phong-may-xanh-lanh` |
| Kết ấm, lặng | 2: `cuoi-hien-ba-cu`; 5: `nha-go-ban-an` |

Tập "Tháp Ánh Sáng" (`video/thap-anh-sang/tien-ky.md`): K01 xem `qua-vai-nhin-nha` và `quang-truong-quay-hang`; K02 xem `bep-tuong-buu-thiep`; K03 xem `toc-do-qua-vai`; K05B xem `phong-may-xanh-lanh`; K06 xem `dac-ta-tay`; K07 xem `nha-go-ban-an`.

## Trích lại ảnh khi máy khác chưa có

Cần video gốc (tên tệp chứa ID YouTube). Bản trên máy này: `D:\SaoLuu\O_C\Projects\Ngach-ando\rotoichoi` và `rotoichoi-moi5-20261208`.

```powershell
blender -b --factory-startup --python-exit-code 1 -P tools/tham-chieu/trich_keyframe.py -- <thu_muc_video_1> <thu_muc_video_2>
```

Thêm khung mới: thêm dòng `[id, số_khung_30fps, "nhóm/tên"]` vào `tools/tham-chieu/keyframe_chon.json`.
