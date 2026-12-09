# Script và công cụ

Chỗ để script dựng, render, đo đã **chạy tốt** (không chứa mật khẩu, key, proxy; không chứa file nặng). Phiên làm video đầu sẽ chép vào đây các script từ thư mục làm việc trên PC (bảng cảnh, dựng cảnh Blender, render theo đoạn, ghép/loudnorm, đo camera, soi ảnh ghép), kèm một dòng mô tả và cách chạy.

Mẫu một mục:
- `ten_script.py`: làm gì; chạy: `python ten_script.py <tham số>`; đầu vào/ra; đã dùng cho video nào; lưu ý.

## Đã có
- `do-nhip/chin_chi_so.py`: tính 9 chỉ số nhịp/camera trên chính tệp video (phần đo nằm trong `do-nhip/do_nhip.py`); chạy: `python -X utf8 tools/do-nhip/chin_chi_so.py <video.mp4 | thư mục> [--tu <thư mục mốc từ>] [--ra <bang.csv>]`; cần `pip install opencv-python numpy`; đã thử trên video tổng hợp (3 cảnh, zoom 15%/3 s ra 4,9 %/s), chưa đối chiếu với video thật của kênh.
- `blender/` (dựng và quay khối thô EEVEE, Blender 5.3): `nen.py` (vật khối, nhân vật có khớp theo tên xương kênh, xe đạp, IK hai khúc), `the_gioi.py` (thị trấn ven hồ, ngõ, trụ sở, hồ chứa nước, ba phòng trong nhà), `dien.py` (ai ở đâu, tư thế gì theo thời gian, đọc thời gian cảnh từ `video/con-duong-lang/bang-canh.csv`), `may.py` (máy 37 cảnh và ánh sáng từng cảnh), `dung.py` (chạy: `blender -b -P dung.py -- --ra <thư mục> [--res 360x640 --mau 8 --fps 15 | --chup C05@0.5,... | --kiem --buoc 1]`), `quay.py` (chia khung cho tối đa 2 tiến trình Blender), `ghep_blockout.py` (ghép khung + giọng thành mp4, có mã cảnh và giờ ở góc trên). `--kiem` kiểm máy chui vào vật, vật che tầm nhìn, máy đâm người, người đứng trong vật, chân chìm hoặc lơ lửng, khung `TRAN`. Không dùng keyframe: mọi thứ là hàm của thời gian nên đổi `--fps 24 --res 1080x1920 --mau 32` là ra bản Final cùng bố cục.
