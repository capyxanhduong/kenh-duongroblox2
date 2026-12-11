# Tự chấm điểm video (video mẫu của phiên tìm ngách và mọi video trong repo kênh)

> **Cập nhật quy trình (2026-12-11):** Đã **bỏ bước gọi subagent tự chấm 3 vòng**. Thay bằng chạy 2 script kiểm tra tự động (`check_intersect.py`, `check_safe_frame.py`) và xuất bản `540p` (`<= 25 MB`) / ảnh lưới (`bang_anh.py`) gửi Gemini Pro soi duyệt.

Áp dụng cho: (1) **video mẫu/thử** trước khi chọn ngách; (2) **mọi video** trong repo kênh trước khi đưa chủ sở hữu duyệt.
Ngày tạo: 2026-11-11 (chủ sở hữu yêu cầu). Chưa chạy thử trên video thật; sửa bảng tiêu chí sau 3 video đầu.

## Giới hạn phải nhớ
- Claude không xem video liền mạch. Chấm dựa trên: khung hình trích đều (mỗi 2–5 giây + mọi điểm cắt), bản phiên âm giọng đọc, số đo bằng script (độ dài, nhịp cắt, chữ tràn khung, độ lớn âm thanh, khớp lời–hình).
- Cảm giác chuyển động, cảm xúc, độ cuốn: Claude chấm kém và dễ chấm rộng tay → **chủ sở hữu luôn là người duyệt cuối**.
- Việc render đầy đủ và trích khung hình đối thủ làm ở PC (đám mây chặn YouTube). File nặng ở PC, chỉ đẩy bảng điểm chữ lên repo.

## Bảng tiêu chí (thang 8–10; kèm bằng chứng)
Mỗi điểm phải ghi bằng chứng: giây thứ mấy / khung nào / số đo nào. Không có bằng chứng thì không tính điểm.
**Mọi mục phải đạt từ 8 đến 10, không lấy trung bình**, trừ **mục 8 chỉ cần ≥ 6** (chủ sở hữu duyệt 2026-11-11). Một mục dưới ngưỡng là video chưa đạt (ghi điểm thật, kèm lý do).
**Nguyên tắc sao chép (chủ sở hữu duyệt 2026-11-11):** **sao chép phong cách hình ảnh** của đối thủ (kiểu cảnh, màu, chuyển động, chữ/đồ hoạ, nhịp cắt, bố cục); **học cấu trúc và cách kể**; **không** sao chép nguyên nội dung kịch bản; **không** bắt chước giọng, chỉ tìm giọng phù hợp. Không dùng lại nguyên khung hình/đoạn video/ảnh của họ (bản quyền, xem mục 8): làm ảnh/cảnh mới cùng phong cách.
1. **Giống phong cách hình ảnh & cấu trúc chuẩn tham chiếu** (video đối thủ đã mổ xẻ): kiểu cảnh, màu sắc, chuyển động, kiểu chữ/đồ hoạ, nhịp cắt, cấu trúc; so với số đo trong hồ sơ mổ xẻ ([Q]). Đây là mục chính đo độ giống.
2. **Chất lượng thị giác ngang chuẩn tham chiếu**: cảnh dàn dựng AI hoặc ảnh có chuyển động, độ nét/chi tiết/độ phức tạp tương đương, không thẻ chữ/sơ đồ tĩnh thô (xem `research/quy-tac-tim-ngach.md`).
3. **Giọng đọc phù hợp**: giọng hợp chủ đề và khán giả (không cần giống giọng đối thủ, không nhân bản giọng người thật), một giọng nhất quán, ngắt nghỉ tự nhiên, không đọc sai từ (kiểm bằng phiên âm lại).
4. **Khớp lời–hình**: hình đúng nội dung câu đang nói (kiểm theo mốc từ) và đúng kiểu minh hoạ của đối thủ.
5. **Âm thanh**: nhạc nền không át giọng, độ lớn ổn định, không giật/clip.
6. **Chữ & đồ hoạ**: đọc được, không tràn khung/che mặt hình, đủ thời gian đọc; kiểu chữ/đồ hoạ cùng phong cách đối thủ.
7. **Nhịp & giữ chân**: mở đầu (30 giây đầu) có móc, không đoạn chết, độ dài trong khoảng đối thủ.
8. **Nội dung đúng & an toàn** (**ngưỡng đạt ≥ 6**): số liệu có nguồn, không thông tin sai, không vi phạm bản quyền/chính sách, đúng `checklist-truoc-khi-dang.md`, gắn nhãn AI (luật: `../research/chinh-sach-youtube-inauthentic-va-nhan-ai.md`).
9. **Độc đáo ở kịch bản & giọng**: không sao chép nguyên nội dung kịch bản (chỉ lấy cấu trúc, cách kể), có góc riêng; không bắt chước giọng. **Không trừ điểm vì hình ảnh giống phong cách đối thủ.**


## Cách chấm (để bớt thiên vị)
1. Chạy script đo các số đo (độ dài, nhịp cắt, chữ tràn, độ lớn âm thanh, khớp mốc từ) trước; ghi số, không ước lượng.
2. Người chấm là **subagent riêng**, chưa thấy quá trình làm video, chỉ nhận: video/khung hình, phiên âm, hồ sơ chuẩn tham chiếu, bảng tiêu chí này. Chấm khắt khe: khi nghi ngờ thì cho điểm thấp hơn.
3. **Đạt khi mục 1–7 và 9 đều ≥ 8, mục 8 ≥ 6.** Không có điểm trung bình.
4. Chưa đạt → ghi danh sách lỗi cụ thể (giây/khung), sửa, chấm lại bằng **subagent mới**. **Tối đa 3 vòng.**
5. Sau 3 lần chấm vẫn chưa đạt, hoặc phát hiện không làm nổi mức chuẩn bằng công cụ hiện có → **dừng và báo chủ sở hữu**, gồm: (a) mục nào dưới 8, điểm từng vòng, bằng chứng; (b) **lý do** không đạt (thiếu công cụ, thiếu kỹ năng, kịch bản yếu, chuẩn tham chiếu chưa đủ...); (c) **đề xuất** cụ thể, ví dụ: cần **phân tích thêm video đối thủ** nào/khía cạnh nào, đổi công cụ, đổi hướng làm, đổi ngách, hay cần chủ sở hữu quyết gì. Không tự hạ chuẩn, không làm bản "tạm", không tự cho qua.
6. Đạt → ghi bảng điểm (file `cham-diem-<tên-video>.md`: điểm từng mục + bằng chứng + số vòng) rồi **gửi chủ sở hữu duyệt**. "Đạt" của Claude chỉ là điều kiện cần; chưa được duyệt thì chưa coi là xong.

## Cổng theo từng nơi dùng
- **Phiên tìm ngách (video mẫu):** video mẫu tự chấm đạt → chủ sở hữu xem và duyệt → **mới chốt ngách và bàn giao tạo kênh/repo mới** (`/studio-brain kenh-moi <tên>`). Không đạt hoặc chủ sở hữu không duyệt → báo chủ sở hữu, không bàn giao, không tạo repo.
- **Repo kênh (mọi video):** video tự chấm đạt → chủ sở hữu duyệt → mới đăng. Không đạt → báo chủ sở hữu. Bảng điểm lưu trong repo kênh; mỗi repo kênh giữ **bản sao** bảng tiêu chí này và chỉnh theo kênh (bản sao, vì repo kênh độc lập với bộ não).
