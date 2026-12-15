# Prompt và thông số NHÂN VẬT & DIỄN XUẤT (Chuẩn 10 Video Rô + V02–V09)

> **Luật bắt buộc:** Nhân vật khối kiểu Roblox nhưng **trang phục, tên gọi và tạo hình riêng theo kịch bản**; không dùng tên, logo hoặc Starter Rig/catalog thật của Roblox.

## 0. TẠO HÌNH CỐ ĐỊNH: Dương tóc đỏ (chủ sở hữu chốt 2026-12-10)

**Luôn dùng rig có sẵn, không dựng Dương bằng khối tay. Tóc luôn đỏ; kiểu tóc, quần áo, giày, phụ kiện đổi được theo bối cảnh (chuan-duong.md mục 2).**

> Từ 2026-12-16, [chuan-duong.md](../chuan-duong.md) đứng trên bảng này. Bảng dưới là **mặc định** (`thun_do_soc`, tóc rig, dép), không còn là luật ép.

| Phần | Chuẩn |
|---|---|
| Tệp rig | `tools/blender/tai-nguyen/duong/duong_rig.blend` (gộp collection `Duong`, không bật chạy script trong tệp) |
| Xương (armature `Duong`) | `goc, than, dau, tay_tren.L/R, tay_duoi.L/R, dui.L/R, cang.L/R` |
| Cỡ trong tệp | cao 12,62 đơn vị (kể cả tóc); chân ở z = 0; mặt hướng +Y. Cảnh tính bằng mét: nhân 0,139 để cao 1,75 m |
| Tóc | vật `toc_duong`, vật liệu `toc_do` (đỏ đậm, nền gần `#960A0C`, độ nhám 0,52), hai mái vuốt, nhiều lọn; lót `mu_toc` |
| Mặt | vật `dau_duong`, vật liệu `mat_duong` (mặt 2D; thuộc tính `bieu_cam` trên armature) |
| Áo | thun đỏ **sọc trắng ngang** (bộ `thun_do_soc`) |
| Quần | dài, xanh đen |
| Chân | dép xỏ ngón quai xanh viền vàng |
| Đổi bộ đồ | `tools/blender/tai-nguyen/duong/doi_trang_phuc.py`, `mac("", "thun_do_soc")` |
| Động tác có sẵn | `duong_dung`, `duong_di_bo` (25 khung), `duong_chay` (17 khung), `duong_chi_tay` |
| Biểu cảm (`bieu_cam`) | 0 bình thường, 1 vui, 2 bất ngờ, 3 buồn, 4 lo lắng. Sau khi đặt giá trị phải `update_tag()` rồi `frame_set` |
| Nạp trong script | `goc_pho_ro.goi_duong()`: động tác **không** đi kèm collection, phải nạp thêm vào `actions` |

**Mọi nhân vật khác dùng cùng bộ tạo hình với Dương** (chủ sở hữu chê người khối dựng tay là lệch chất). Dàn nhân vật, đồng phục `dong_phuc_doi` của Dương, cách gọi trong script: `thu-vien/nhan-vat/README.md`.
**Bẫy:** phải gọi Dương (`goi_duong`, thay áo) TRƯỚC mọi nhân vật khác, nếu không hàm thay áo sửa nhầm áo người nạp trước.

## 0b. BIỂU CẢM VÀ DIỄN XUẤT chuẩn Rô (chủ sở hữu yêu cầu "đa dạng, có hồn", 2026-12-10)

Học từ 71 khung cận trong 3 video mẫu: mắt trắng to có con ngươi **biết liếc**, lông mày dày đổi mạnh, miệng đổi hình liên tục, thêm dấu cảm xúc (nước mắt, mồ hôi, gân giận, má hồng, mắt nhắm tịt `> <`).

- **Bộ 24 mặt:** `tools/blender/ve_mat_ro.py` vẽ ra `tai-nguyen/mat_ro/<mã>.png` (mỗi nhân vật một bảng, giữ kính, ria, nếp nhăn riêng).
  binh_thuong, vui, cuoi_tit, cuoi_nua, tu_man, ngac_nhien, hoang, khoc_oa, rung_rung, buon, gian, quat, dau, nghi_ngo, met, liec, ngai, quyet_tam, nham (chớp mắt), noi_a, noi_o, noi_e (nói), to_mo, chan_ghet.
- **20 cảm xúc có dáng đi kèm:** `tools/blender/dien_xuat.py`, `dien(arm, mã, cảm_xúc)`; `giu_dang=True` nếu chỉ đổi mặt khi đang đi.
- **Luật:** không để nhân vật đứng thẳng mặt thường quá 1 cảnh; mỗi câu thoại đổi ít nhất một trong mặt hoặc dáng; cảnh hai người thì **hai cảm xúc khác nhau** (người kể cười, người nghe nghi ngờ); khi nói đổi luân phiên noi_a, noi_o, noi_e theo âm tiết; chớp mắt (nham) 3–4 giây một lần.
- Cho nhân vật sống theo thời gian: `song(arm, mã, cảm_xúc, t, noi=True, pha=...)` gọi mỗi khung. Mục 0b thay cho bộ 8 mặt cũ ở mục 3.
- Xem bảng thử: `blender -b -P tools/blender/xem_bieu_cam.py -- <thư mục ra>`.

## 1. Tỷ lệ khối, Kích thước & Hệ thống Xương
- **Tỷ lệ trong thế giới (`TYLE`):** Chuẩn mét thật của `chuan-duong.md`: Dương cao **1,75 m** = `12,62` đơn vị rig × **`0,139`**. Hệ số cũ `x0.77` (`~9,72` đơn vị rig, tức `~1,35 m`) là bản trước chuẩn, chỉ dùng cho nhân vật phụ thấp hơn khi kịch bản cần, đổi sang mét bằng cùng hệ số `0,139`; nhà `x(1.35, 1.35, 1.5)`; sạp hàng `x1.4` (đơn vị rig, tỉ lệ với người theo `kinh-nghiem/ty-le-ro.md`). Trẻ con hoặc nhân vật trong hồi tưởng phải thấp hơn và mặc áo khác màu người lớn (`do_ty_le.py`).
- **Lưu ý hàm `nv()`:** Khi đổi cỡ nhân vật, phải **nhân với cỡ gốc của rig** (`0,6–0,68`), tránh ghi đè làm em nhỏ cao bằng người lớn.
- **Bevel & Độ mập:** Các khối thân/tay/chân có bevel nhỏ (`0,07–0,1` cho khối chính) để bắt đèn viền tốt; có thể làm khối mập nhẹ (`x1.2 / 1.16 / 1.07`) cho phong cách gần mẫu *Rô Tới Chơi*.
- **Hệ xương chuẩn (tên không dấu, sai tên sẽ không có tác dụng mà không báo lỗi):**
  `goc`, `than`, `dau`, `tay_tren.L`, `tay_tren.R`, `tay_duoi.L`, `tay_duoi.R`, `dui.L`, `dui.R`, `cang.L`, `cang.R`
  *(Quy ước dấu: `dui` dương = đưa ra trước; `cang` âm = gập gối; `than` / `dau` âm = cúi về trước).*

## 2. Bộ Tư thế & Diễn xuất Toàn thân (Cấm đứng cứng `than = 0°`)

> **Luật diễn xuất:** Tuyệt đối **không** để nhân vật đứng thẳng đuột `0°` rồi chỉ xoay 1 khớp vai giơ tay ngang. Mọi hành động đều phải có chuyển động phối hợp của **`than` + `dau` + `tay`**.

### A. Dáng chạy chuẩn (`chay_that`)
- 8 mốc (`dui`, `cang`) nội suy Catmull-Rom. Chân chịu lực gập thêm `(+24, -50) * chung_sau`.
- Độ cao hông tính tự động theo đỉnh thấp nhất của lưới `chan_*` để chân chạm đất thật, cộng cung bay `bay` ở nửa sau bước.
- Thông số đang dùng: `bay = 1.4`, `chung_sau = 0.85`; chạy nhanh thêm `manh = 1.08`, `nghieng = 8` (`TOC 20`, `NHIP 3.4` bước/s). Khi chạy trốn phải thêm nhịp **ngoái đầu (`dau` xoay `±45°`)** nhìn lại sau.

### B. Năm (5) Tư thế Đời thường Chuẩn Rô (Bắt buộc dùng)
1. **Đứng nói chuyện (`idle` / `OTS`):** `than` xoay `5°–12°` hướng về người nghe, nhún thở nhẹ (`0,03–0,05` đơn vị); `dau` gật/nghiêng theo câu; hai tay cử chỉ bất đối xứng (tay cao tay thấp, gập khuỷu `tay_duoi -25°` tới `-55°`).
2. **Cúi ghi chép / Vẽ bản đồ / Soi vật trên bàn:** `than` gập `-18°` tới `-28°`, `dau` cúi `-15°` hướng thẳng ánh mắt vào đầu bút/tờ giấy; tay cầm bút tỳ sát mặt bàn.
3. **Giật mình / Khựng lại / Bất ngờ:** Giật lùi trọng tâm, `than` ngả sau `+6°–10°`, vai rụt nhẹ, hai `tay_tren` nâng nhanh lên `40°–55°` (`tay_duoi` gập `-65°` thủ trước ngực), kết hợp đổi mặt `ngac_nhien` hoặc `hoang` ngay lập tức.
4. **Chỉ trỏ / Dẫn hướng:** Toàn thân (`goc`/`than`) xoay `20°` về hướng vật thể; `tay_tren` vươn `65°–80°`, `dau` quay theo hướng ngón tay (kết hợp máy 3/4 sau vai để thấy cả vật được chỉ).
5. **Ngồi ghế / Ngồi xổm quan sát:** Ngồi ghế dùng `dui +85°`, `cang -85°`; ngồi xổm gạt cỏ/nhặt đồ hạ `goc` thấp sát đất, `dui +105°`, `cang -115°`, `than` gập `-20°` vươn tay chạm mặt đất.

## 3. Khuôn mặt 2D Vector Chuẩn Rô (8 Trạng thái Bắt buộc)

- **Thay thế khối mặt thô:** Cấm dùng 3 hình chữ nhật đen/đỏ làm mặt ở bản Look-dev/Final. Phải dùng **bảng texture 2D vector nét đen dày, mắt trắng to tròn có con ngươi đen** (`3744x2547` hoặc `1024px+` sắc nét) và đổi trực tiếp qua vật liệu `mat_duong`.
- **Tám (8) biểu cảm chuẩn (đổi ngay giữa câu khi tâm lý đổi):**
  1. `binh_thuong`: Mắt tròn, miệng ngang/mỉm nhẹ (lúc quan sát, đi bộ).
  2. `vui / tu_tin`: Mắt cong/nhếch mép cười tươi (lúc đắc ý, ấm áp).
  3. `ngac_nhien / soc`: Mắt mở to hết cỡ, con ngươi thu nhỏ, miệng chữ O (lúc phát hiện manh mối).
  4. `so_hai / lo_lang`: Mắt mở to, **giọt mồ hôi xanh** ở thái dương, miệng méo (lúc bị rượt, trốn).
  5. `buon / rung_rung`: Lông mày xếch xuống, **vệt nước mắt xanh** chảy dọc má (lúc hối hận, chia ly).
  6. `gian_du`: Lông mày nhíu chữ V, **ký hiệu gân đỏ `#`** trên trán, miệng nhe răng.
  7. `chan_ghet / buon_non`: **Sắc mặt tái xanh** vùng mũi/má, miệng trề xuống.
  8. `ngai_ngung`: **Má ửng hồng** nhẹ, mắt liếc né tránh.
- **Tránh dùng mặt `talk` mặc định cho cảnh hoảng sợ, sốc hoặc giận dữ.**

## 4. Phụ kiện, Đạo cụ Cầm tay & Nhân vật Xuyên suốt
- **Nhân vật cố định:** Mỗi tập neo từ **2–3 nhân vật chính** xuyên suốt từ giây đầu tới giây cuối; tránh dùng 7–8 người lạ mặt vô danh cho các cảnh minh họa.
- **Phụ kiện & Tóc:** Mọi phụ kiện (mũ, ba lô, kính, khăn, bút, còng, tờ giấy) dựng theo **tư thế nghỉ** rồi gắn cứng vào xương (`deo()`), đặt làm con (`parent`) của xương để không bay lơ lửng khi tạo dáng.
- **Đội mũ & Ẩn nhân vật:** Khi đội mũ bắt buộc ẩn phần tóc nổi xuyên qua mũ; khi ẩn nhân vật (`hide_render`) phải ẩn đệ quy toàn bộ vật con (`children_recursive`).
- **Tạo hình hồi tưởng:** Nhân vật lúc nhỏ/quá khứ phải thu nhỏ cỡ + đổi trang phục khác hẳn hiện tại để khán giả nhận biết ngay trong `0,5 s`.
