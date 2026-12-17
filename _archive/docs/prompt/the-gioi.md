# THẾ GIỚI chuẩn Rô (chủ sở hữu chốt 2026-12-10)

Đọc cùng `kinh-nghiem/tham-chieu-hinh.md` (phải xem ảnh mẫu) và `prompt/vat-lieu-texture.md`.

## 1. Một câu
Thị trấn đồ chơi khối nhựa Roblox, sạch, màu bão hoà, nắng rõ bóng; **đẹp nhờ chi tiết hình học và hoa văn vẽ**, không nhờ ảnh chụp vật liệu thật.

## 2. LUẬT CẤM
- **Cấm vật liệu PBR tả thực** (ảnh chụp gạch, vữa, ngói, đá cuội, gỗ; tải từ Poly Haven hay nơi khác).
- **Cấm câu đối.** Đèn lồng, đèn treo, không khí phố cổ: được dùng khi kịch bản hợp (chủ sở hữu chốt 2026-12-15).
- Cấm đồng cỏ, đường, sàn trống chiếm quá nửa khung mà không có vật gì.
- Cấm đường chân trời trống.

## 3. Chi tiết bắt buộc ở mỗi góc phố
| Thành phần | Cách dựng |
|---|---|
| Đường | mặt nhựa một màu, vạch kẻ nổi mỏng, nắp cống |
| Vỉa hè **bó vỉa** | vỉa hè cao hơn đường; hàng viên bó vỉa rời, có khe, xen hai màu ở khúc cua; gạch lát chia ô bằng khe |
| Nhà | 2 tầng trở lên xen nhà 1 tầng; mỗi căn một màu; chân tường khác màu; chỉ phân tầng nổi |
| **Cửa sổ thụt sâu** | hốc lùi vào tường 0,15–0,25 m, khung dày bao quanh, kính xanh có gạch chéo sáng, bậu cửa nhô ra, đố chia ô |
| Cửa ra vào | khung nổi, cánh ghép ván bằng khối, tay nắm, bậc thềm |
| **Mái hiên** | bạt sọc hai màu, mép lượn bằng khối nhỏ, hai thanh đỡ chéo |
| Mái nhà | hàng ngói là khối bậc thang hoặc gờ nổi, diềm mái, máng nước |
| **Cột điện có dây** | cột bê tông, xà ngang, sứ, 3–4 dây võng nối các cột, hộp công tơ |
| Biển hiệu | tấm nổi có viền, chữ tiếng Việt thật đọc được |
| Sinh hoạt | sạp hàng, thùng, ghế, xe đạp, xe máy, chậu cây, thùng rác; vài người đi lại |
| **Mây** | **khối trắng** ghép từ nhiều hộp bo tròn, đáy phẳng, 2–3 cỡ, phát sáng nhẹ |
| **Núi** | **bo tròn, nhiều lớp** (ít nhất 3): lớp gần xanh đậm, lớp xa nhạt và ngả lam |
| Cây | thân khối, tán là chùm khối bo tròn 2–3 sắc xanh |

## 4. Bố cục
- Ba lớp: tiền cảnh (cột, mép sạp, bụi cây sát mép khung) + trung cảnh (nhân vật, mặt tiền) + hậu cảnh (dãy nhà xa, cây, núi, mây).
- Cảnh trung: nhân vật 55–75% chiều cao khung. Vùng an toàn: tránh 18% đáy (phụ đề) và 15% mép phải.
- Nhà hai bên tạo hành lang; trời hở khoảng 1/4–1/3 khung.

## 5. Ánh sáng
Nắng một hướng chéo từ trên, bóng sắc vừa; trời `#117AEA` (đỉnh) xuống `#84C7E7` (chân trời); đèn trời phụ nhạt. Chi tiết theo cảm xúc: `prompt/anh-sang.md`.
**Tông màu chọn theo kịch bản từng tập** (chủ sở hữu 2026-12-15): ba video mẫu được khen có ba tông khác nhau, mỗi tông hợp nội dung của nó. Màu trời ở trên là mặc định cho cảnh nắng, không phải tông bắt buộc cả tập. Xem `kinh-nghiem/keyframe-net.md`, mục mẫu ưu tiên.

## 6. Tệp dựng
`tools/blender/goc_pho_ro.py`: góc phố mẫu theo chuẩn này.
`tools/blender/the_gioi_ro.py`: phủ chuẩn này lên thế giới phim 37 cảnh (giữ bố cục và góc máy): mặt tiền, thêm tầng lầu, bó vỉa, cột dây, hàng quán, rào hồ, sân đội, hẻm có dây phơi, cây bo tròn, mây khối, núi ba lớp. **Bẫy:** núi xa phải chừa vùng ba phòng trong nhà (x = 200), nếu không vòm núi lọt vào phòng.

## 7. Chống "đơn sơ" (chủ sở hữu chê 2026-12-10)
Mảng màu phẳng trên khối trơn là chưa đạt. Mức tối thiểu (`tools/blender/chi_tiet_ro.py`):
- Mặt đất có vân loang, đường nứt, sỏi, lá rụng, cụm cỏ (vẽ thủ tục, không ảnh).
- Tường có từng viên gạch, ván ghép hoặc gờ đá góc; mỗi căn một chất liệu.
- Nhà hai tầng sát đường, ban công có cột và chậu hoa, biển treo, máy lạnh, bồn nước trên mái, thêm một dãy nhà cao phía sau.
- Cờ giăng ngang phố, đèn đường treo hoa, cột điện dây võng, hàng quán.
- Nắng ấm mạnh, trời phụ yếu để bóng đậm; trời xanh có mây bồng; làm mờ hậu cảnh (khẩu 1,4–2,8, cảnh đọc chữ khép 5–6).

## 8. Render và ghép cả phim
- Soát đủ mọi cảnh bằng ảnh tĩnh (`dung.py --chup`) và sửa trước, rồi mới render cả phim: `quay.py --fps 24 --res 540x960 --mau 32 --procs 2` (đo 2026-12-10: 1319 khung, khoảng 65 phút).
- Ghép giọng + phụ đề kiểu Rô (1–3 chữ, trắng viền đen, từ khoá đỏ): `ghep_ro.py <thu_muc_khung> <giong.wav> <giong.json> <ra.mp4> 24`. Chữ lấy từ `kich-ban.md`, mốc giờ lấy từ giọng. Bản 54,9 s nặng 20 MB.
