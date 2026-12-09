# Chuyển động nhân vật, Giọng, Âm thanh & Phụ đề

## 1. Animation (`dang_chay.py`)
- **Dáng chạy (`chay_that`):** 8 mốc Catmull-Rom, `bay = 1.4`, `chung_sau = 0.85` (chạy nhanh `TOC 20`, `NHIP 3.4 bước/s`, `manh = 1.08`, `nghieng = 8`).
- **Bộ động tác đời thường (idle, đi bộ, quay đầu, giật mình, chỉ tay, ngồi):** `[Chờ đo từ mẫu]`

## 2. Giọng đọc & Mốc từ
- **Nguồn giọng:** Chủ sở hữu gửi file vào (bỏ VoiceStudio). Tốc độ mục tiêu `~290–305 từ/phút` (chỉnh nhẹ `atempo` nếu cần).
- **Lấy mốc từ:** `faster-whisper large-v3` với `vad_filter=True`, `min_silence_duration_ms=200`; lọc bỏ từ ảo nằm trên khoảng lặng cuối tệp.

## 3. Phối âm (BGM & SFX)
- **Trộn cuối:** `loudnorm` mục tiêu `-15 LUFS`, đỉnh `<= -1 dBTP`. Lúc có lời, giọng nổi hơn hiệu ứng khoảng `~25 dB`. Giữ nguyên khoảng lặng kịch bản.
- **Tài nguyên SFX/BGM:** Chỉ dùng CC0 hoặc CC BY (ghi `CREDITS.txt`) hoặc âm thanh tự tổng hợp.
- **Danh sách BGM & 15–20 SFX xương sống theo mẫu:** `[Chờ đo từ mẫu]`

## 4. Quy chuẩn Phụ đề / Typography
- **Bật/tắt:** Tuỳ yêu cầu từng video của chủ sở hữu.
- **Khi bật (theo quan sát mẫu *Rô Tới Chơi*):** Phụ đề trắng viền đen, từ khoá nhấn màu đỏ, đặt cố định ở `~68%` chiều cao khung (nằm trong vùng an toàn Shorts, tránh `22%` dưới). Gộp cụm `1–3` từ (không để cụm `< 0.35 s`).
- **Font Việt hóa, cỡ chữ px & hiệu ứng pop-in:** `[Chờ đo từ mẫu]`
