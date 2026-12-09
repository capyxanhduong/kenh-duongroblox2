# Script và công cụ

Chỗ để script dựng, render, đo đã **chạy tốt** (không chứa mật khẩu, key, proxy; không chứa file nặng). Phiên làm video đầu sẽ chép vào đây các script từ thư mục làm việc trên PC (bảng cảnh, dựng cảnh Blender, render theo đoạn, ghép/loudnorm, đo camera, soi ảnh ghép), kèm một dòng mô tả và cách chạy.

Mẫu một mục:
- `ten_script.py`: làm gì; chạy: `python ten_script.py <tham số>`; đầu vào/ra; đã dùng cho video nào; lưu ý.

## Đã có
- `do-nhip/chin_chi_so.py`: tính 9 chỉ số nhịp/camera trên chính tệp video (phần đo nằm trong `do-nhip/do_nhip.py`); chạy: `python -X utf8 tools/do-nhip/chin_chi_so.py <video.mp4 | thư mục> [--tu <thư mục mốc từ>] [--ra <bang.csv>]`; cần `pip install opencv-python numpy`; đã thử trên video tổng hợp (3 cảnh, zoom 15%/3 s ra 4,9 %/s), chưa đối chiếu với video thật của kênh.
