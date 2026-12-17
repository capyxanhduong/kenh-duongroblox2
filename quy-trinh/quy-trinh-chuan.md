# Quy trình bán tự động 3 Cổng duyệt (chốt 2026-12-17)

Claude Code chạy độc lập, chủ sở hữu duyệt tay đúng **3 Cổng**. Gemini chỉ là cố vấn tuỳ chọn. Chuẩn nhân vật, luật chống phèn: `chuan-duong.md`; chuẩn nhịp và cỡ cảnh: `prompt/giao-an-phim-ngan-duong.md`; module được dùng: allowlist trong `CLAUDE.md`.

## 0. Đầu vào và máy
- Chủ sở hữu đưa **Kịch bản** (`.txt`/`.md`) + file **Voice** (`.mp3`/`.wav`); chỉ có Kịch bản thì chạy trước Cổng 1.
- Ổ C trống `>= 40 GB` trước khi quay (dừng nếu `< 15 GB`); tối đa 2 tiến trình Blender; đầu ra ở `C:\Projects\kenh-duongroblox2-out\<tap>\` (ngoài repo).

## Cổng 1: Duyệt Tạo hình (DỪNG chờ chủ sở hữu)
Từ Kịch bản, Claude dựng đủ nhân vật và đạo cụ, chỉ theo danh sách trong kịch bản (cấm thêm người ngoài danh sách), rồi xuất:
- `bang-dan-nhan-vat-<tap>.jpg`, `bang-dao-cu-<tap>.jpg`.
- `check_intersect.py` **0 lỗi**; tuân thủ Luật chống phèn (da, AgX Punchy, trang phục hiện đại, tóc rig, màu biển theo địa điểm).
Gửi ảnh, DỪNG.

## Cổng 2: Duyệt Cutlist, Bối cảnh và Góc máy (DỪNG chờ chủ sở hữu)
**Bước 2A: chặn lệch hình-thoại (trước khi dựng `.blend`)**
1. Chạy `faster-whisper large-v3` (`vad_filter=True`) trên Voice lấy mốc từ; sinh phụ đề `.ass` (1–3 từ mỗi cụm, `#FFFFFF` viền đen, từ nhấn `#FF3B1F`, vùng `68%–72%`).
2. Lập `cutlist_<tap>.json` (khuôn: `tools/blender/cutlist_test_15s.json`) đạt 4 chỉ số Rô: `35–42` shot/phút, trung vị `1,4–1,8 s`, `>= 90%` shot `<= 3,0 s` và **0 shot `> 4,5 s`**, `65–70%` shot cận / trung cận / `OTS` / prop-insert có chữ hoặc số, khung đứng yên `< 2%`.
3. In **bảng text** `Mã shot | Giây | Ý thoại | Cỡ cảnh + Trọng tâm` để chủ sở hữu liếc ~2 phút duyệt ý đồ kể chuyện. Chưa duyệt thì chưa dựng.

**Bước 2B: bối cảnh và góc máy**
1. Dựng từng `.blend` (tường kín, đặt sẵn `Cam_S01..Cam_Sxx` trong collection `Cameras`), `check_intersect.py` và `check_safe_frame.py` **0 lỗi**.
2. Xuất **một ảnh lưới đại diện theo Hồi** (`540x960`, có mã cảnh Sxx), DỪNG.
3. Chủ sở hữu có thể mở `.blend` trong Blender GUI (`Shift + ~` bay chỉnh, `Ctrl + Alt + Numpad 0`, `Ctrl + S`) chỉnh tay `Cam_Sxx` rồi báo Claude chạy tiếp. Script tuyệt đối không ghi đè góc máy đã chỉnh.

## Cổng 3: Duyệt 540p rồi xuất Final (DỪNG chờ chủ sở hữu)
1. `render_cutlist.py` render, ghép Voice + phụ đề `.ass` + BGM/SFX (`loudnorm -15 LUFS`, đỉnh `<= -1 dBTP`) thành bản **`540p <= 25 MB`**, DỪNG.
2. Chủ sở hữu xem một lượt, chỉ lỗi bằng **mã cảnh Sxx** (tối đa 1 lượt sửa chí mạng); Claude sửa và render lại đúng các shot đó, rồi xuất **Final `1080x1920`, `24 fps`**.

## Công cụ còn thiếu (cập nhật khi dựng)
Trong allowlist chưa có script cho: (a) mốc từ Whisper + sinh `.ass`, (b) ghép Voice + `.ass` + BGM/SFX và chuẩn hoá âm lượng (`render_cutlist.py --video` mới ghép khung thành video). Dựng mới khi bắt đầu tập đầu tiên theo quy trình này; **CẤM** copy logic từ `tap2_moc.py`, `tap2_video.py`, `tap2_am.py`.
