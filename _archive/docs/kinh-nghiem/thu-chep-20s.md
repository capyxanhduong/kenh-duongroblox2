# Bài thử 2026-12-04: dựng lại 20 s đầu short AVqWipMIJIM (nội bộ, KHÔNG đăng)

Mã: `tools/thu-chep-20s/` (dung.py, chung.py, khop.py giải máy, ghep.py, so.py, r.sh). Video: `C:\Projects\kenh-botocdo-out\thu-chep-20s\`.
14 cảnh, 604 khung, 30 fps, 720x1280, nhân vật chính đổi thành Bo Tóc Đỏ; không dùng khung/âm gốc trong sản phẩm; video không có tiếng.

## Thời gian đo
- Cả bài (xem khung mẫu -> video cuối, gồm thử máy): khoảng 50 phút.
- Quay 604 khung EEVEE 16 mẫu: 1550 s (2,25 s/khung), 1 Blender; dựng cảnh 16 s; chỉnh màu + phụ đề + ghép 62 s.
- Lúc quay có 2 lỗi "Could not allocate shadow atlas" (thiếu VRAM; Roblox Studio đang mở); khung lấy mẫu vẫn có bóng.

## So máy dựng (720x1280, tb s/khung, bỏ khung đầu mỗi cảnh, 3 cảnh x 5 khung)
| EEVEE 8 | EEVEE 16 | EEVEE 32 | Cycles 16 | Cycles 48 | Cycles 128 |
|---|---|---|---|---|---|
| 1,38 (lần đầu 3,06, máy bận) | 1,11 | 1,31 | 1,51 | 2,14 | 3,41 |
Hình khối: Cycles ấm và mềm hơn chút, khác ít. Chọn EEVEE 16.
Roblox Studio: 224 khối dựng 0,007 s, hiện ngay; khung nhìn 1452x753 (cắt dọc ~423x753); chưa tìm cách xuất đủ khung. Chủ sở hữu bảo KHÔNG chạy Roblox Studio nữa.

## Cách làm đã hiệu quả
- Đặt vật theo điểm ảnh khung mẫu (Cam.P, Cam.G, at_head).
- Giải vị trí máy từ điểm đánh dấu (khop.py), lệch 0-8 điểm ảnh ở 270x480.
- Nhoè chuyển động chỉ bật cho khung lia.

## Còn khác mẫu
Cây, trời, mây đơn giản; gạch, tường, trường, hiệu thuốc thiếu chi tiết; tóc và mặt khác; đám đông cảnh 1 ít; cảnh 8 và 11 bố cục mái tháp lệch; vòng chuông cảnh 10 khác hình; cảnh 12 thiếu xe/biển; không có âm.
Đo: cắt/phút 41,7 (mẫu 44,7); đẩy kéo 5,5%/s (mẫu 14,9); mạnh 64% (mẫu 80%); dịch 54,9 (mẫu 45,4).

## Vòng 2 (cùng ngày)
Sửa: đẩy máy cảnh 3, 6, 9, 10; mái dưới tháp thành chóp cụt; cây tán nhiều tụm lá (dùng chung lưới); đám đông cảnh 1; nền, mây.
Quay lại 604 khung: 636 s (0,92 s/khung, không lỗi bóng; vòng 1 là 1550 s, nguyên nhân chênh chưa kiểm chứng). Ghép 46 s. Video `dung_lai_20s_v2.mp4`.
Số đo v2 (mẫu): cắt/phút 35,8 (44,7); số cảnh máy đo nhận 12 (15); đẩy kéo 4,8%/s (14,9) KHÔNG cải thiện so v1 5,5; dịch 23,3 (45,4; v1 54,9).
Bài học: công cụ đo gộp cảnh có khung giống nhau (4+5, 13+14) và luồng quang học phụ thuộc chi tiết nền (mảng phẳng ít điểm bám), nên so máy bằng mắt cạnh nhau cùng với số đo.
Bẫy đã gặp: đặt người theo điểm ảnh mà máy thấp thì chân chìm dưới đất -> phải kiểm độ cao máy đã giải.

## Vòng 3: chỉ camera (chủ sở hữu: chỉ cần camera, lia, tốc độ, nhịp; không cần đồ hoạ)
Công cụ (tools/thu-chep-20s/): duong_may.py (đường máy từng khung), lenh.py + vong_may.sh (đưa đường mẫu vào máy, quay nháp 270, bù lệch lặp), toc_do.py (tốc độ lia, đỉnh, nhoè), lenh_may.json (lệnh máy cuối).
Kết quả v3: cảnh 2,3,4,5,6,9,10,12,13,14 lệch tốc độ từng khung trung bình 0,0-2,3 %bề ngang/s. Còn lệch: cảnh 1 (68), 7 (40), 8 (33), 11 (66).
Video: dung_lai_20s_v3.mp4, so_canh_nhau_v3.mp4, toc_do_v3.png, duong_may_v3.png.
Bài học:
- Cảnh máy đứng: lấy đường mẫu làm lệnh máy là khớp ngay sau 2-4 vòng.
- Lia lớn bằng xoay máy: bù theo TỔNG BƯỚC từng khung, không bù theo quãng cộng dồn (cảnh 12 từng nhanh gấp đôi).
- Đo bằng chính thước dùng để chỉnh nên số gần 0 chưa phải bằng chứng độc lập: phải xem bằng mắt. Số cảnh 1 đổi 148 -> 118 %/s chỉ vì thêm nhà nền (máy không đổi): thước phụ thuộc chi tiết nền.
- Đổi đường máy xong phải soi lại bố cục: khung mở đầu từng quay vào nền trống.

## Vòng 4 và bài học tổng (2026-12-04)
- v3 khớp số đo đường trượt nền (10/14 cảnh lệch 0-2,3) nhưng NHÌN SAI bố cục: có cảnh nhân vật trôi khỏi khung, máy lùi ra khi mẫu tiến lên. Số đo nền không đủ để kết luận "khớp camera".
- Cách đúng hơn (hai cảnh tháp, v4): đánh dấu chủ thể trên khung mẫu cứ ~8 khung, giải vị trí máy từng mốc (khop.py: DAY, khop_day), giữ tiêu cự ~40 mm (để tự do tiêu cự thì máy chui vào vật, tiêu cự âm). Tỉ lệ mô hình phải gần mẫu trước, nếu không máy không khớp được.
- Luôn soi ảnh ghép mẫu/mình (nhiều khung trong cảnh) trước khi báo kết quả.
- Còn sai: cú lia mở đầu và cảnh cuối (bố cục); gác chuông và thân tháp hẹp hơn mẫu.
- Mẫu chỉ có 30 khung/s trên YouTube; mượt là nhờ đường tăng giảm tốc và nhoè chuyển động ([S] suy luận).
