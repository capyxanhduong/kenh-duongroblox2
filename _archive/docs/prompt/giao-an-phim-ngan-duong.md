# Giáo Án Làm Phim Ngắn 3D Roblox — Kênh Dương (`giao-an-phim-ngan-duong.md`)

> **Nguồn sự thật duy nhất (`Single Source of Truth`)** cho repo `kenh-duongroblox2`, hợp nhất trọn bộ tư duy đạo diễn, biên tập phim ngắn, hành động nhân vật, đường đi camera, VFX và look-dev Blender EEVEE.
> **Lưu ý tiết kiệm token cho Claude Code:** Không cần đọc file `kinh-nghiem/02_bang-110-shot-xuyen-suot-24fps-ke-ve-ban-do.md` ở mọi phiên dựng 3D; file 110 shot đó là **tài liệu tra cứu theo nhu cầu (`reference-only`)** chỉ mở khi cần xem ví dụ nối cảnh cụ thể. Mọi tên riêng trong tập mẫu (*Rô, Hội Dẫn Đường...*) chỉ dùng để học cấu trúc — **100% sản phẩm kênh mình dùng Dương tóc đỏ và bối cảnh/tên gọi gốc của kịch bản mình**.

## 1. Phân Vai Rõ Ràng & Ranh Giới 2 Tầng (Thông Số Cứng vs Linh Hoạt)

### A. Phân Vai Trong Đội Hình
- **Gemini + Chủ kênh (Đạo diễn & Biên kịch):** Chốt kịch bản thoại, sắc thái tập phim, cấu trúc 5 hồi, trật tự hiện hình (`Reveal Order`) và lập **Bảng Đạo Diễn 8 cột** (`prompt/bang-canh-mau.md`) cho từng tập.
- **Claude Code (Tổ Dựng 3D, Look-dev, Animation & VFX):** Thi công chính xác trong Blender theo **Tầng 1 khoá cứng** + **Bảng Đạo Diễn 8 cột** của đúng `2–3 shot` được giao. **KHÔNG tự ý sửa kịch bản hay thêm bớt thoại; giữ chuẩn nhịp ở mục 1B và 8, không đếm chỉ tiêu góc lạ hay cú lia.**

### B. Bảng Phân Tầng Bắt Buộc

| Hạng mục | Trạng thái | Quy tắc thực thi |
|---|---|---|
| **Chất liệu nhân vật Roblox** | **KHOÁ CỨNG (Tầng 1)** | 100% nhựa phẳng mịn (`Roughness 0.35–0.45`), cạnh bo `Bevel` sạch, **tuyệt đối không bump/noise trên da và quần áo**, `Ambient Occlusion` + bóng tiếp đất rõ. |
| **Chất liệu môi trường** | **KHOÁ CỨNG (Tầng 1)** | Dùng texture có chọn lọc trên kiến trúc mang sức nặng vật lý (đá, gạch, gỗ, thép, đường nhựa); giữ độ dịu màu nền để nhân vật phẳng mịn bật nổi ngay. |
| **Dương (lõi) & Hệ mặt 2D** | **KHOÁ CỨNG lõi (Tầng 1)** | Lõi theo **`chuan-duong.md`**: nam trẻ tóc đỏ, rig `duong_rig.blend` chunky cao `1,75 m`, nhựa mịn không bump, hệ `24 mặt + 20 cảm xúc`. **Kiểu tóc đỏ, quần áo, giày, phụ kiện được đổi theo bối cảnh từng video** qua tham số `goi_duong`. Nếu giáo án này lệch `chuan-duong.md` thì theo `chuan-duong.md`. |
| **Không lạm dụng DOF mờ hậu cảnh** | **KHOÁ CỨNG (Tầng 1)** | Giữ hậu cảnh nét sạch để đọc biển hiệu/chữ 3D; tạo chiều sâu bằng ánh sáng, AO và tiền cảnh. |
| **Vùng an toàn `9:16` & Phụ đề** | **KHOÁ CỨNG (Tầng 1)** | Phụ đề `#FFFFFF` viền đen dày + từ nhấn `#FF3B1F` nằm ở dải `68%–72%` chiều cao. Toàn bộ mặt nhân vật & chữ 3D đặt gọn ở vùng vàng `15%–58%`, né cụm nút UI mép phải dưới. |
| **Xuất file & Kiểm lỗi tự động** | **KHOÁ CỨNG (Tầng 1)** | EEVEE (`540p <= 25 MB` duyệt, Final `1080×1920 24fps`, `loudnorm -15 LUFS`); bắt buộc qua `check_intersect.py` và `check_safe_frame.py`. |
| **Số shot, độ dài shot & nhịp cắt** | **CHUẨN ĐỊNH LƯỢNG** (đo từ 5 video Rô) | `35–42` lần cắt/phút (`90–110` shot cho tập ~2,5 phút), trung vị `1,4–1,8 s`/shot, ít nhất `90%` shot `<= 3,0 s`; chỉ nới `3,5–4,5 s` ở tối đa 2–3 cú lật cảm xúc đắt nhất cuối phim. |
| **Cỡ cảnh** | **CHUẨN ĐỊNH LƯỢNG** | `65–70%` là cận mặt, trung cận, `OTS` và `Insert` đạo cụ có chữ/số đọc được trong `0,5 s` (`15–25` shot Insert/tập). Không lạm dụng toàn cảnh xa. |
| **Chuyển động máy & khung sống** | **CHUẨN ĐỊNH LƯỢNG** | `Zero Dead Air`: khung đứng yên `< 2%`; mọi shot có chuyển động tương đối từ frame 1 (mục 8). |
| **Độ sáng & bảng màu** | **CHUẨN ĐỊNH LƯỢNG** | Tươi, rõ trên điện thoại: `Lum ~125–189`, `Sat ~109–157`. Cảnh hồi tưởng: giảm bão hòa + ám vàng nhẹ. |
| **Góc máy, tốc độ lia & đường đi camera** | **LINH HOẠT (Tầng 2)** | Không đếm chỉ tiêu góc lạ hay cú lia; chọn góc và kiểu chuyển động theo tâm lý và kiểm soát thông tin của từng cảnh. |
| **Tông màu, ánh sáng & bối cảnh** | **LINH HOẠT (Tầng 2)** | Phối đèn theo cảm xúc kịch bản (xem bảng 3 cực sắc thái ở Mục 2 và bảng tham chiếu đèn EEVEE ở Mục 3). |

## 2. Chống Thiên Lệch 1 Thể Loại: Bảng 3 Cực Sắc Thái Phim Ngắn

Không bao giờ áp nhịp nhanh và tông tối của 1 tập hành động sang mọi tập khác. Trước khi dựng, đối chiếu sắc thái của tập mới với 3 cực chuẩn sau:

| Cực sắc thái (Ví dụ chuẩn) | Nhịp cắt & Nhịp thở | Chuyển động Camera | Ánh sáng & Không gian |
|---|---|---|---|
| **Hành động – Trinh thám căng** *(kiểu Kẻ vẽ bản đồ, Bản sao xám)* | Cắt gọn dồn dập khi truy đuổi; chỉ phanh dài lại ở giây lật bài & mở không gian | Ưu tiên bám chạy, lia 1 hướng dồn áp lực, nâng cẩu mở quy mô; ít máy tĩnh | Tương phản mạnh, phân tách rõ ánh sáng giữa các không gian (ngày / ngầm / đèn báo động đỏ) |
| **Cổ tích – Gia đình cảm động** *(kiểu Vị vua kim cương, Tháp Ánh Sáng)* | Nhịp vừa phải, **dám giữ dài thêm nhịp thở** ở cảnh nội tâm, hồi tưởng, ánh mắt | Chủ yếu **tĩnh nén cảm xúc + đẩy/lùi chậm êm**, hạn chế tối đa lia giật nhanh | Ánh sáng ấm–lạnh giàu cảm xúc, nhiều góc đối xứng, cú `Pull-back` lùi rộng tạo dư âm |
| **Hài châm biếm – Đấu trí sáng** *(kiểu Cú lắc tay, Càng thích càng đắt)* | Cắt dứt khoát đúng nhịp punchline và phản ứng "ơ kìa / cạn lời" | Sạch sẽ, trung cảnh ngang mắt + `OTS` đối thoại 2 phía + `Insert` đạo cụ/con số rõ chữ | Sáng trong, sạch sẽ, nền dịu để biểu cảm hài và 2 cảm xúc đối chọi bật rõ |

## 3. Bản Đồ Ánh Sáng & Màu Sắc Cho Blender EEVEE (Tách Rõ Vật Liệu vs Đèn)

> **Lưu ý kỹ thuật Blender:** Không lấy màu pixel sau render nhập thẳng làm màu đèn `Sun` (sẽ làm cháy/nhuộm sai màu toàn cảnh). Bảng dưới đây tách bạch rõ **Nền trời (`World`)**, **Màu vật liệu (`Base Color`)**, và **Màu đèn (`Light Color` dùng tông dịu, Saturation thấp)**:

| Tâm lý bối cảnh (Tham chiếu) | `World` / Bầu trời | `Base Color` tường & nền | `Light Color` (Key / Fill) | Màu nhấn (`Accent / Emission`) |
|---|---|---|---|---|
| **Phố ban ngày sáng sạch** | Xanh trời dịu `#6EC1F5` | Đá/tường xám ấm dịu `#7A6A5E` | `Sun` trắng ấm nhẹ `#FFF4E0` (góc nghiêng đổ bóng chéo rõ) | Áo/tóc nhân vật + biển hiệu nổi |
| **Hành lang tối / Cống ngầm** | Đen sâu `#0A0B0E` | Gạch tối `#383234` | `Point Light` vàng ấm `#FFD29D` đặt thấp dọc tường | Tóc đỏ đậm của Dương (theo `chuan-duong.md`) bật sáng khỏi nền tối |
| **Đêm nguy hiểm / Truy lùng** | Xanh đêm `#0B0E2E` | Tường đá xanh tối `#1C223D` | `Fill` xanh lạnh dịu `#8AA8E6` (năng lượng thấp) | Tia laser / Đèn cảnh báo đỏ `#FF1E1E` (`Emission + Bloom`) |
| **Cao trào bị dồn / Báo động** | Đỏ tối `#1A0406` | Gạch tối `#4A3434` | `Point Light` đỏ `#FF3B24` gắn gần đạo cụ/cổ tay hắt vào mặt | Bụi vôi trắng / chi tiết manh mối nổi bật dưới đèn đỏ |
| **Không gian máy móc / Lạnh** | Xanh thép `#10284A` | Thép/ống xanh xám `#3E638C` | `Area Light` trắng lạnh `#CFE6FF` đều khắp phòng | Lan can vàng `#F2C94C` / Van đỏ `#E03131` |
| **Phòng ẩn náu / Kết ấm áp** | Nâu đen `#160E07` | Tường vữa ấm `#634E3C` | 1 `Point Light` vàng hổ phách `#FFD479` từ đèn bàn trung tâm | Rìa ngoài giữ tối lạnh để ôm lấy vùng sáng ấm ở giữa |

**Ngữ nghĩa màu kể chuyện (đi cùng bảng đèn trên, để người xem nhìn một khung là biết đang ở hồi nào):**
- **Đỏ = nguy hiểm / bị dồn** (hàng 3, 4); **ấm vàng = ký ức, an toàn, nhà** (hàng 2, 6); **xanh lạnh = máy móc, cách ly** (hàng 5).
- Giữ nhất quán suốt tập: màu đã gắn nghĩa nào thì không dùng cho nghĩa khác. Màu đổi đúng lúc ý đổi (đỏ tắt trước khi hết nguy, xám rồi đỏ cho hồi tưởng đau).

## 4. Quy Đổi Tỷ Lệ Mét Thật & Blocking Khung Dọc `9:16` Trong Blender

Lấy **chiều cao chuẩn của Dương trong `duong_rig.blend` = `1,75 m`** (theo `chuan-duong.md`) làm thước đo chung cho mọi bối cảnh:
- **Tỷ lệ kiến trúc:** Tường công trình áp đảo (tường mê cung, tháp, sảnh lớn) cao **`7 – 9 m`** (`4–5×` nhân vật); hành lang hẹp / đường cống rộng **`2,2 – 2,8 m`** (`~2,5–3` bề vai nhân vật); mặt đường phố rộng **`4 – 6 m`**.
- **Định vị trên khung dọc `9:16`:**
  - *Toàn cảnh / Bám chạy (`24–30 mm`):* Nhân vật chiếm `30%–45%` chiều cao khung, đặt nửa dưới giữa để nửa trên (`10%–55%`) kể quy mô không gian.
  - *Trung cảnh / Đối thoại (`35–50 mm`):* Đỉnh đầu nằm ở `22%–32%` từ mép trên, tầm mắt ở `30%–40%` — luôn cao hơn hẳn dải phụ đề `68%–72%`.
  - *Cận mặt / Đặc tả `Insert` (`65–85 mm`):* Vật thể hoặc khuôn mặt chiếm `65%–85%` bề ngang khung, đặt gọn dải vàng `20%–55%`.
- **Chữ 3D & Biển hiệu:** Đặt toàn bộ trong dải `15%–58%` chiều cao, lệch khỏi mép phải dưới (vùng nút Like/Comment Shorts), kích thước đủ đọc trong dưới 1 giây trên điện thoại.

## 5. Thiết Kế Bối Cảnh Mô-đun Mở & Luật Chống Lặp Khung Hình

> **Phạm vi của mục này:** "ít nhất 4 hướng quay" và "tránh lặp góc" là **quy tắc dựng đủ mặt không gian bối cảnh để không bị hở nền** khi Bảng Đạo Diễn cần đổi hướng. Đây **KHÔNG phải định mức** ép số góc máy hay số shot mỗi tập; tập nào chỉ cần 1–2 hướng thì dựng 1–2 hướng.

Tuyệt đối không dựng 1 mảng tường phẳng rồi quay lặp đi lặp lại:
1. **Cấm đặt máy lặp góc trên cùng 1 mảng tường** ở các cảnh gần nhau — ngoại lệ **duy nhất** là khi Bảng Đạo Diễn chủ đích làm **khung hình đối xứng đầu–cuối (`Visual Callback`)** (ví dụ: tháp đồng hồ đầu phim vs cuối phim, quầy vé lúc đông vs lúc trống).
2. **Dựng bối cảnh Mô-đun Mở (`Modular Set`):** Mỗi cụm không gian phải đủ chiều sâu để quay được ít nhất **4 hướng khác nhau (`0° / 90° / 180° / góc cao–thấp`)**, mỗi hướng có **1 đạo cụ mỏ neo tiền cảnh riêng** (song sắt, thang leo + nắp cống, quầy gỗ + biển hiệu, ống nước + thùng gỗ, khung cửa/cột).
3. **Đổi tiêu cự + Đổi ánh sáng/thời điểm:** Cùng một con phố hay hành lang nhưng đổi từ ngày nắng sang đêm xanh hoặc ánh đèn báo động đỏ sẽ tạo cảm giác không gian hoàn toàn mới.

## 6. Kỹ Thuật VFX Nhẹ Máy Chuẩn Blender EEVEE

- **Kiến trúc chuyển động cơ học (tường xoay, cửa sập, thang máy):** Gắn nhóm mesh vào `Empty` trục xoay/trượt, keyframe mượt (`Bezier`), thêm rung camera siêu nhỏ (`0,01–0,02 m`) để tạo cảm giác khối lượng nặng.
- **Màn hình LED / Bảng số nhảy chữ:** 1 plane dùng shader `Emission`, chuyển texture ảnh PNG (vẽ sẵn bằng Pillow) đúng frame kèm chớp `Strength` nhẹ.
- **Tia laser / Chùm sáng quét:** Mesh hình nón `Cone` dùng `Mix Shader (Transparent + Emission, Fac ~0,3–0,4)` + bật `Bloom/Glare`, xoay trục quét đều.
- **Đèn gắn đạo cụ (đèn máy quét, đèn pin, đèn lồng):** `Parent` trực tiếp 1 `Point Light` bán kính nhỏ vào xương cổ tay hoặc đạo cụ để ánh sáng hắt thật lên mặt và tường xung quanh.
- **Chất lỏng / Vữa / Khói tối giản phong cách Roblox:** Dùng `Curve → Mesh` hoặc cụm khối bo tròn scale/dịch chuyển mượt, giữ chất nhựa mịn đồng bộ thế giới — không mô phỏng fluid nặng máy.

## 7. Hành Động Nhân Vật, Đạo Cụ & Hợp Đồng Animation Khối Vuông

1. **Không bao giờ để nhân vật đứng khoanh tay đọc thoại suông:** Mọi cảnh đều có hành động tay chân hoặc tương tác đạo cụ cụ thể (*cầm, chỉ, vạch phấn, mở cặp, vặn van, hé cửa, lùi sát tường, ngoái đầu*).
2. **Đời sống quần chúng nền (`Background Life`):** Trong cảnh công cộng, nhân vật phụ phải đang làm việc thật (xếp hàng, bước qua, phản ứng theo sự kiện), không đứng T-pose hay đứng đơ.
3. **Di chuyển kể tâm lý & Chu trình Animation:**
   - Áp dụng **`Anticipation` (2–4 frame lấy đà) → `Action` (dứt khoát) → `Settle` (dừng gọn)**.
   - **`Head-Turn Lead`:** Khi nhân vật chú ý hoặc ngoái nhìn, khối đầu xoay trước thân `3–4 frame`.
   - **Cặp cảm xúc đối lập:** Trong cảnh 2+ người, đặt 2 thái độ chọi nhau (tự mãn vs nghi ngờ, hốt hoảng vs bình tĩnh).
4. **Hợp đồng kỹ thuật Đổi Mặt 2D ngay trong 1 shot (QUAN TRỌNG):**
   - Trong các cảnh chuyển biến tâm lý (ví dụ `hoảng → khóc`, `vui → nghi ngờ`), đổi biểu cảm **ngay giữa shot** để nhân vật có hồn.
   - **Bắt buộc** đổi mặt bằng **keyframe UV offset / Image Texture Switch trên đúng 1 mesh khuôn mặt duy nhất** — **tuyệt đối KHÔNG xếp 2 mesh mặt chồng lên nhau** (gây lỗi nhấp nháy z-fighting và báo lỗi xuyên vật trong `check_intersect.py`).

## 8. Đường Đi Camera (3 Vế), Nối Cảnh & Nhịp Biên Tập Phim Ngắn

1. **Mọi chuyển động camera đều phục vụ 3 vế:** *(1) Điểm đầu → Điểm cuối máy* (tĩnh nén, đẩy chậm nội tâm, lia/bám 1 hướng dẫn mắt, nâng cẩu mở quy mô, hoặc lia gắt khi sốc) → *(2) Ý đồ Đạo diễn* (đang **giấu** điều gì bằng POV hẹp hay đang **mở** điều gì bằng góc cao/`Cutaway`) → *(3) Điểm đón Biên tập* (đặt mắt người xem vào đúng vị trí để shot sau cắt vào mượt mà).
2. **Đường cong keyframe camera:** Với shot ngắn (`< 2s`), ưu tiên `Linear` hoặc `Ease-Out` (vào nhịp ngay từ frame 1, không `Ease-In-Out` lề mề); mỗi cú lia chỉ đi **1 hướng rõ ràng**, không lắc ngang dọc vô nghĩa.
3. **Giữ trục `180°` & Nối mắt (`Eye-Trace`):** Trong cảnh đối thoại/đối đầu, giữ cố định nhân vật A bên trái – nhân vật B bên phải. Cuối cảnh A nhân vật nhìn hoặc chỉ về đâu → đầu cảnh B cắt thẳng vào đúng vật đó.
4. **Chuẩn thực chiến (đo từ 5 video Rô, bảng ở mục 1B):**
   - **Nhịp cắt:** `35–42` lần/phút, trung vị `1,4–1,8 s`/shot, `>= 90%` shot `<= 3,0 s`; `3,5–4,5 s` chỉ cho 2–3 cú lật cảm xúc cuối phim.
   - **Cỡ cảnh:** `65–70%` cận, trung cận, `OTS`, `Insert` (chữ/số đọc được trong `0,5 s`).
   - **`Zero Dead Air`:** khung đứng yên `< 2%`. Mọi shot mặc định có chuyển động camera tương đối (`Linear` hoặc `Ease-Out`) ngay từ frame 1, cộng trên `Cam_Sxx` trong `.blend`.
   - **Đổi mặt tức thì giữa shot:** `actions_ro.doi_mat_moc` đổi biểu cảm 2D đúng vào từ nhấn (theo hợp đồng ở mục 7.4).
   - **Độ sáng & màu:** `Lum ~125–189`, `Sat ~109–157`; hồi tưởng giảm bão hòa + ám vàng nhẹ.
   - **Nguyên tắc cốt lõi:** *4 trụ cột (kịch bản móc xích có va chạm + diễn xuất có hồn + camera sống cùng nhân vật + góc máy đa dạng có ý đồ) đi cùng đòn bẩy nhịp cắt (một cảnh một ý, ý đổi là đổi góc trên cùng bối cảnh `.blend` sẵn có).*
5. **Nhịp cắt & Âm thanh phim ngắn:**
   - Ưu tiên **cắt cứng sạch (`Hard Cut`)** theo nhịp hành động và thoại, không lạm dụng hiệu ứng lật/xoay màu mè.
   - *"Đủ ý là cắt — Đắt ý thì giữ"*: Cắt gọn ở cảnh dẫn, nhưng **dám nới dài nhịp thở** ở cú lật danh tính, biểu cảm đắt hoặc cảnh kết `Pull-back`.
   - Phối hợp **tiếng đi trước hình (`J-Cut` `0,2–0,4s`)**, **ngắt sạch nhạc nền (`Hard Silence`)** ngay trước cú twist lớn, và dùng **đổi tông màu ánh sáng** để phân biệt không gian song song (`Cross-cutting`) hoặc hồi tưởng mà không cần chèn chữ giải thích.

## 9. Gợi Ý Đặt Máy & Dựng Cho Tổ Dựng (tham khảo, KHÔNG phải định mức)

Rút từ phân tích video mẫu (`kinh-nghiem/tu-duy-dao-dien.md`, chỉ để tra cứu). Bảng Đạo Diễn của tập luôn thắng bảng này.

| Muốn người xem cảm | Hướng đặt máy gợi ý |
|---|---|
| Quy mô, luật của thế giới | Cao, xa, nhân vật nhỏ xíu |
| Đe doạ, áp đảo | Thấp, gần, có vật cản che một phần |
| Cảm xúc | Ngang mắt, cận mặt, nền đơn giản |
| "Manh mối đây" | Góc nhìn thứ nhất, hai tay cầm vật, vật choán khung |
| Phát hiện | Quay sau vai, nhân vật nhìn điều người xem cũng nhìn |
| Sửng sốt | Lùi xa dần, hoặc ngước theo vật khổng lồ |

- **Phụ đề 1–3 chữ mỗi nhịp**, giữ một vị trí cố định (mắt không phải tìm); ý đổi thì hình đổi.
- **Rung máy / nhòe chuyển động chỉ dùng ở khoảnh khắc đổi trạng thái** (sập, bị bắt, lật); phần còn lại cắt thẳng, máy trôi rất nhẹ (đẩy/lùi chậm), không đứng chết.
- **Cận tay hoặc đạo cụ kể thay lời:** một cú cận bàn tay / vật giữ đủ lâu để người xem tự ghép ý, không thêm câu giải thích.
