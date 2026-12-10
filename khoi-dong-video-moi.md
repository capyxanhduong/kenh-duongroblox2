# Khởi động một video mới (Tối ưu Claude Pro)

Mục tiêu: phiên mới đọc nhanh, không hỏi lại thuật ngữ hay thông số đã chốt. Chủ sở hữu chỉ cần đưa **đề tài/kịch bản**, **file giọng**, và **duyệt qua từng cổng**.

## 1. Đọc theo thứ tự (4 tệp cốt lõi)
**Trước khi dựng hình:** đọc `kinh-nghiem/tham-chieu-hinh.md` và mở xem ảnh trong `kinh-nghiem/anh-mau-ro/`.
1. `style-chuan-ro.md` (thông số tổng hợp để dựng ngay).
2. `CLAUDE.md` (luật kênh, phân công 3 AI).
3. `tu-dien-chu-so-huu.md` (cách nói tắt của chủ sở hữu).
4. `quy-trinh/quy-trinh-chuan.md` (quy trình 4 cổng).
Khi cần tra sâu cho bước hiện tại mới mở `prompt/*`, `chuan-nhip-camera.md`, `kinh-nghiem/v08-ba-lo.md` hoặc `thuat-ngu-3d.md`.

## 2. Việc ĐÃ BIẾT, KHÔNG ĐƯỢC HỎI LẠI
- Thuật ngữ 3D: tra `thuat-ngu-3d.md`.
- Thông số render EEVEE, màu sắc, camera, tỷ lệ khung, xương: `style-chuan-ro.md` và `mac-dinh-chat-luong.md`.
- Luật bản quyền: trang phục Việt riêng, CC0/CC BY, không dùng tên/logo Roblox.

## 3. Chủ sở hữu CHỈ cần được hỏi những điều này
- **Đề tài / kịch bản** và **file giọng** của video mới.
- **Đề xuất mở đầu & bối cảnh** (Cổng 1 — chốt bằng chữ/sơ đồ trước khi dựng).
- **Duyệt qua ảnh/video thử** (Cổng 2 Blockout, Cổng 3 Ảnh ghép toàn phim chỉ lỗi bằng mã cảnh, Cổng 4 Bản 540p).
- **Rủi ro chính sách** (`made for kids`, quyết định đăng).

## 4. Sau mỗi video
Ghi bài học mới vào `kinh-nghiem/nhat-ky-nhanh.md` (ngắn gọn, đủ ý), cập nhật `style-chuan-ro.md` và `prompt/*` nếu có thông số mới tốt hơn, ghi `video/README.md`, commit và push.
