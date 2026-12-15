# THƯ VIỆN NHÂN VẬT SỐNG (đọc trước khi dựng bất kỳ cảnh nào có người)

Chủ sở hữu yêu cầu 2026-12-10: lưu nhân vật, biểu cảm, hành động để phiên sau dựng **đúng phong cách, có hồn, nhân vật như đang sống**.
Phong cách nền: `kinh-nghiem/tham-chieu-hinh.md`, `prompt/the-gioi.md`.

## 0. Xem ảnh trước (mở ảnh thật)
| Ảnh trong `anh/` | Nội dung |
|---|---|
| `dan-nhan-vat-kich-ban.jpg` | Dương và dàn nhân vật kịch bản "con đường làng" |
| `dan-nhan-vat-doi-thuong.jpg` | mẹ, bà Tư, thầy, tài xế, mấy đứa nhỏ |
| `bang-24-mat.jpg` | 24 khuôn mặt, có số và tên |
| `bang-20-cam-xuc.jpg` | 20 cảm xúc (mặt + dáng) |
| `canh-khung-lai.jpg`, `canh-hai-cam-xuc-doi-nhau.jpg`, `canh-nguoi-ke-nguoi-nghe.jpg`, `canh-duong-can.jpg` | cảnh mẫu đạt chất lượng |

## 1. Nhân vật
**Không dựng người bằng khối tay.** Mọi người đều dùng rig chung (xương `goc, than, dau, tay_tren.L/R, tay_duoi.L/R, dui.L/R, cang.L/R`; mặt hướng +Y).

| Mã | Vai | Cao (m) | Nhận ra bằng |
|---|---|---|---|
| `duong` | nhân vật chính | 1,75 | **tóc đỏ**; đồng phục `dong_phuc_doi` (áo vàng, thẻ THỰC TẬP / 2 THÁNG, quần xanh đen, giày đỏ) hoặc bộ thường `thun_do_soc` |
| `ong_cu` | ông cụ nhớ đường | 1,66 | tóc bạc, ria bạc, áo nâu |
| `bac_si` | bác sĩ | 1,76 | áo trắng, ống nghe, chữ thập đỏ, kính |
| `ky_su` | kỹ sư | 1,80 | mũ vàng, áo cam dải phản quang |
| `bao_ve` | bảo vệ | 1,82 | đồng phục xanh, mũ, biển BẢO VỆ |
| `doi_nam` | đội viên nam | 1,76 | đồng phục vàng, tóc nâu, tàn nhang |
| `doi_nu` | đội viên nữ | 1,68 | đồng phục vàng, tóc đen dài |
| `me` | mẹ | 1,68 | áo bà ba tím, tóc dài |
| `ba_tu` | bà Tư | 1,62 | áo nâu, nón lá, tóc bạc |
| `thay` | thầy giáo | 1,82 | sơ mi trắng, cà vạt đỏ, kính |
| `tai_xe` | tài xế | 1,80 | áo xanh, mũ đỏ, ria |
| `nho_1` | bé trai | 1,22 | đồng phục khăn quàng đỏ |
| `nho_2` | bé gái | 1,16 | khăn quàng đỏ, nơ hồng |

> **Cập nhật 2026-12-16:** bảng dàn nhân vật Tập 1 ở trên (Đội Ghi Nhớ Đường: công nhân, cà vạt đỏ, khăn quàng đỏ, dép xỏ ngón) chỉ để tra cứu Tập 1. **CẤM dùng sang tập khác**; `goi_phu` đã khoá. Tập mới dựng nhân vật bằng `goc_pho_ro.goi_nguoi` (tuỳ biến trang phục, tóc, giày kín, màu theo vai) trên rig Dương. Chỉ còn dùng lại từ thư mục này **bảng mặt** `mat_ro/<mã>.png` (nét mặt, lông mày, kính, râu).

Tệp: Dương ở `tools/blender/tai-nguyen/duong/` (rig dùng chung cho mọi người); bảng mặt ở `tools/blender/tai-nguyen/mat_ro/<mã>.png`; `tai-nguyen/nhan_vat/<mã>.blend` là đồ Tập 1, đã khoá.

## 2. Gọi nhân vật trong script
```python
import goc_pho_ro as pho
from dien_xuat import dien, song

duong = pho.goi_duong((0, 3, 0), math.pi, "duong_dung", 1, 0, 1.75, "dong_phuc_doi")   # thứ tự gọi không còn quan trọng
cu = pho.goi_nguoi((-0.5, 3.1, 0), math.pi * 1.2, "duong_dung", 1, 0, 1.66, kieu_toc="bac", mau_toc="#D6D6DC",
                   ao_mau="#86593A", quan_mau="#2B2A33", giay_mau="#4A3326", phu_kien=(("khuy", "#C9873A"),))   # nhân vật phụ dựng mới
dien(duong, "duong", "nghi_ngo")          # ảnh tĩnh: một cảm xúc
dien(cu, "ong_cu", "cuoi_lon")        # "ong_cu" = bảng mặt dùng cho người này
song(duong, "duong", "chao", t, noi=True, pha=0.0)   # phim: gọi mỗi khung (chớp mắt, nói, thở)
```
`huong`: 0 = nhìn +Y; `math.pi` = quay mặt về máy đặt phía -Y.
Mọi người là bản sao độc lập (mặt, tóc, áo riêng), nên gọi thứ tự nào cũng được.

## 3. 20 cảm xúc: dùng khi nào
| Tên | Dáng | Dùng khi |
|---|---|---|
| `binh_thuong` | đứng nghiêng nhẹ | kể, quan sát |
| `chao` | giơ tay vẫy cao | chào, giới thiệu "Tôi là Dương" |
| `cuoi_lon` | ngửa người, tay dang | khoái chí, kể chuyện vui |
| `tu_man` | chống hông, ngẩng cằm, nhắm mắt | tự hào, ra vẻ |
| `cuoi_nua` | tay chạm cằm, cười lệch | biết điều người khác chưa biết |
| `ngac_nhien` | bật ngửa, hai tay bật lên | phát hiện, khựng lại |
| `hoang` | ôm đầu, co một chân | sợ, mọi thứ biến mất |
| `khoc_oa` | ngửa mặt khóc, tay buông | vỡ oà |
| `rung_rung` | hai tay chắp trước ngực | sắp khóc, thương |
| `buon` | rũ vai, cúi đầu | mất mát, thất vọng |
| `gian` | chồm nhẹ, tay nắm dang | tức |
| `quat` | chỉ thẳng, bước tới | quát, buộc tội |
| `dau` | gập người, ôm | đau, gắng sức |
| `nghi_ngo` | tay chống cằm, liếc | không tin, cân nhắc |
| `met` | rũ người | kiệt sức, chán việc |
| `liec` | quay đầu liếc | để ý chuyện bên cạnh |
| `ngai` | gãi đầu, má hồng | ngượng, "mới vào được 2 tháng" |
| `quyet_tam` | nắm tay trước ngực | quyết làm |
| `to_mo` | cúi tới trước, nghiêng đầu | nhìn kỹ bản đồ, đồ vật |
| `chan_ghet` | ngả ra, quay mặt, lè lưỡi | ghê, không chịu |
| `cam_do` | tay phải gập đưa đồ ra trước, tay trái buông giãn, chân dạng | cầm đồ đứng kể, dáng Rô (mflANEFGv4o 43,2s) |

24 mặt (4 mặt chỉ dùng cho chuyển động): `nham` (chớp mắt), `noi_a`, `noi_o`, `noi_e` (miệng nói).

## 4. Hành động
- Động tác có chu kỳ trong rig: `duong_di_bo` (25 khung), `duong_chay` (17 khung), `duong_dung`, `duong_chi_tay`. Đi/chạy: gắn action rồi chỉ đổi mặt bằng `dien(..., giu_dang=True)` hoặc `song(..., giu_dang=True)`.
- Hành động đã viết bằng hàm cho khối cũ (đạp xe, ngồi, ngồi xổm gạt cỏ, bê hộp, viết sổ, che nắng nhìn quanh, rụt vai ngó): xem `tools/blender/dien.py`, **cần chuyển góc xoay sang rig này** khi dùng (chưa làm).
- Góc xoay (độ): `tay_tren` x+ đưa tay ra trước/lên; z âm (tay R), dương (tay L) là dang ra; `than` x âm = cúi; `cang` x âm = gập gối; `dau` y = quay đầu.

## 5. LUẬT CHO NHÂN VẬT SỐNG
1. **Mặt và dáng đổi cùng nhau.** Không để ai đứng thẳng, mặt thường quá 1 cảnh. Dáng nền đã là kiểu Rô: tay giãn, chân giãn và chùng nhẹ.
2. **Đổi cảm xúc đúng vào từ nhấn** của lời đọc, không đổi giữa chừng vô cớ.
3. **Hai người trong khung diễn hai cảm xúc đối nhau** (người cười kể, người nghi ngờ nghe; người tiu nghỉu, người sửng sốt).
4. **Chớp mắt** khoảng 3,4 giây một lần; **đang nói thì miệng mấp máy**; **luôn thở và đổi trọng tâm**. `song()` làm sẵn cả ba, mỗi người một `pha` khác nhau.
5. **Người nền cũng đang làm gì đó** (đi, chỉ, vẫy, mua hàng, nhìn theo), không xếp hàng đứng nhìn máy (trừ ảnh dàn nhân vật).
6. **Mắt nhìn đúng chỗ:** quay `dau` về người hay vật đang nói tới; dùng `liec` khi liếc.
7. **Đóng khung gần:** cảnh cảm xúc người chiếm 55–75% khung, đèn hắt mặt từ phía máy (có sẵn trong `goc_pho_ro.anh_sang`).
8. Trang phục bão hoà để tách khỏi nền; mỗi vai một màu riêng nhận ra trong 0,5 giây.

## 6. Thêm nhân vật hoặc cảm xúc mới
| Việc | Script |
|---|---|
| Nhân vật mới (áo, quần, tóc, mũ) | `tools/blender/tao_nhan_vat.py` (cần xưởng ở `C:\Projects\duongroblox\assets`), build bằng `build_nhan_vat.py` trong thư mục tạm, rồi `tools/blender/chep_nhan_vat.py` để chép bản nén vào repo |
| Bảng mặt cho người mới | thêm dòng vào `NV` trong `tools/blender/ve_mat_ro.py`, chạy `python ve_mat_ro.py` |
| Cảm xúc mới | thêm vào `CAM_XUC` trong `tools/blender/dien_xuat.py` |
| Xem thử | `blender -b -P tools/blender/xem_bieu_cam.py -- <thư mục ra>` |
| Cảnh mẫu theo kịch bản | `blender -b -P tools/blender/canh_kich_ban.py -- <thư mục ra> <tên cảnh>` |

Thêm xong thì cập nhật bảng ở trên và ảnh trong `anh/`.
