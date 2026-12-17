# Góc máy và camera: tra cứu kỹ thuật (không có định mức)

> **Quy tắc góc máy, đường đi camera, nhịp cắt và ánh sáng nằm ở `prompt/giao-an-phim-ngan-duong.md` (nguồn chuẩn duy nhất).** Tệp này chỉ giữ thông số kỹ thuật dùng để dựng và soát lỗi.
> **Tầng 2 là linh hoạt:** không ép số shot, độ dài shot, số cú lia, số góc lạ hay số lần đổi tông. Chọn theo tâm lý và thông tin cần cho người xem của từng cảnh, ghi trong Bảng Đạo Diễn 8 cột (`prompt/bang-canh-mau.md`).

## 1. Ống kính và cỡ cảnh (tham khảo)
* **Toàn cảnh / thiết lập:** `24–35 mm`, người chiếm khoảng `20–45%` chiều cao khung. Dùng mở không gian, đi đường dài, kéo lùi kết.
* **Trung cảnh / đối thoại / phản ứng:** `35–50 mm`, người chiếm khoảng `55–75%` chiều cao khung để thấy mặt và tay.
* **Cận đặc tả (`Insert`):** `50–85 mm`, vật, tay, mắt hoặc màn hình chiếm khoảng `60–85%` khung.
* **Khoảng cách:** số cũ tính theo đơn vị rig (Dương cao `12,62`, thường dựng `~10–12`). Hệ mét thật của `chuan-duong.md`: Dương cao `1,75 m` = `12,62 × 0,139`, nên nhân mọi khoảng cách đơn vị rig với `0,139` (ví dụ `14` đơn vị rig ≈ `1,95 m`). Lens `40 mm`: toàn cảnh đặt máy cách `>= 14` đơn vị rig (≈ `1,95 m` mét thật); vào trung cảnh thì tiến sát hoặc tăng tiêu cự nhưng không để máy cắt vào mặt (clipping).
* **Vùng an toàn Shorts:** mặt, chữ đạo cụ và điểm nhìn chính tránh `10%` trên, `22%` dưới, `15%` cột phải (chi tiết khung vàng ở giáo án mục 1).
* **Tính khung:** cảm biến dọc `36 mm`, chiều cao khung tại khoảng cách `d` là `d*36/tiêu cự`.

## 2. Các kiểu khoá máy và tracking (`khoa_may.py`)
1. **Đứng yên lia theo:** máy cố định, xoay theo nhân vật (trộn `35%` chuyển động đầu), lens `28–100 mm`.
2. **Chạy cùng:** máy song song, offset `(3, -17, 3)`, `45 mm`, nhún `55%`.
3. **Khoá đầu:** bám sát đầu (trễ `0.03 s`), `45 mm`, nhún `100%`, cho chạy gấp.
4. **Dẫn trước lượn sang bên:** đặt trước mặt nhân vật, xoay `181° → 207°`, `35 mm`, nhún `45%`.
5. **Tracking A:** vị trí = điểm đầu làm mượt `±0.35 s` + `(3, -17, 1.6)`, nhắm đúng điểm đầu.
6. **Tracking B:** như A nhưng nhắm điểm đầu làm mượt `±0.18 s`.

Nhún máy chỉ theo chuyển động thật; đi bộ nhún rất nhẹ hoặc không; không xoay hay vặn zoom đầu phim.

## 3. Easing và an toàn chuyển động
* Keyframe máy dùng `BEZIER`. Shot ngắn dưới `2 s` ưu tiên vào nhịp ngay (`Ease-Out` hoặc `Linear`), mỗi cú lia đi một hướng rõ (giáo án mục 8).
* Lia nhanh bật motion blur nhẹ `0.15–0.25`; tắt ở cận mặt và cảnh đọc chữ.
* Nghiêng không quá `5°`; Dutch chỉ khi nhân vật bị dồn hoặc bị áp đảo.
* Đây là mức an toàn kỹ thuật để không giật hoặc nhòe, không phải chỉ tiêu phải đạt.

## 4. Chống lỗi bố cục
* Dựng bối cảnh mô-đun mở (giáo án mục 5), không dựng sân khấu một bức tường.
* Khai báo vùng cấm đặt vật `chua(x, y)` quanh toạ độ máy và đường đi máy.
* Đổi tốc độ thì quay thử thưa cả đường máy (`THU=4`) để máy không xuyên người nền hoặc tán cây.
* Đổi điểm đầu thì đổi cả điểm cuối (`p1, t1`) để nhân vật không trôi khỏi khung `9:16`.
* Vật khổng lồ đặt máy phía đầu (`+y`). Một đạo cụ không quay liền quá `2` cảnh, xen cảnh tổng và người.

## 5. Từ vựng góc máy (để chọn khi cần, không phải danh sách phải đủ)
`Insert` (cận vật, số liệu, không dùng slide chữ phẳng), `OTS` (hai người đối thoại), khung lồng khung (cửa sổ, song sắt, nhìn từ đáy cống), thấp nhìn lên, cao nhìn xuống, `Cutaway` mở thông tin, `POV` đổi màu lúc nhận ra sự thật, `Pull-back` kết. Chọn góc nào là quyết định của Đạo diễn theo mục đích tâm lý, không đếm.

## 6. Bài học dựng thật (2026-12-09/10)
* Cần mạch xuyên suốt cho cảnh không rời rạc: một cử chỉ truyền người này sang người kia, một màu mang nghĩa, một cặp cảnh lặp bố cục nhưng đổi tông.
* Người luôn đang làm gì đó (ngoái, che nắng, ngồi xổm, bê đồ), đạo cụ đổi trạng thái (chữ hiện dần, tiền rơi).
* Lia nhanh không có motion blur khi đặt máy từng khung không keyframe: nếu giật thì đổi cách làm.
* Soát che khuất bằng đo: bắn tia từ máy tới mặt, tay, chữ ở mọi khung; người của cảnh sau không vào sớm.
* Vật động ở cảnh toàn phải gắn trong thế giới (cây, cờ, quạt, cửa); không dùng vụn lá bay gắn theo máy.
* Ghi chú phân tích `9APWinwJ_3c` ("gần như không xoay, không rung") chỉ đúng với riêng video đó; nhận xét của chủ sở hữu (Rô có lia, lướt, nhiều góc lạ, đồ vật động) được ưu tiên.
