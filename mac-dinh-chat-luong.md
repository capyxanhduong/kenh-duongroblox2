# Mặc định chất lượng (dùng luôn, đừng hỏi chủ sở hữu)

| Hạng mục | Mặc định đã chốt | Trạng thái |
|---|---|---|
| Khung hình | `1080x1920` (dọc 9:16), `24 fps`, ~2–2,5 phút | đã chốt |
| Engine render | **Chỉ dùng EEVEE**: Blockout `360x640` 8 mẫu; QA `540x960` 16 mẫu; Final `1080x1920` 32 mẫu (hoặc 16 mẫu khi gộp lưới `toi_uu.py`) | đã chốt (08/12) |
| Màu / View Transform | `Standard (exposure -0.25)` cho cảnh màu vàng/lửa rực; nếu dùng `AgX` giữ `emission <= 1.25–1.7` | đã đo (V04) |
| Cắt mỗi phút | `35–45` (mẫu mới `37,8`; chuẩn cũ `41–43`), cảnh trung vị `1,5–1,6 s` | đã đo |
| Nhịp chuyển động | Đứng yên `15–25%`; Mạnh `35–50%` thường (`< 10%` cảm xúc); Mạnh liên tiếp `<= 6` | đã đo |
| Chuyển động camera | Đẩy/kéo `<= 9–11%/s` (`12–15%/s` nếu bỏ cảm giác tĩnh); Nghiêng `<= 1°/s` (cấm `> 5°`); Lia `<= 8%/s` | đã đo |
| Trần khung & Vùng Shorts | Đầu `<= 16%`, cả người `<= 40%` (`TRAN=0.16, 0.40`); né `10% trên, 22% dưới, 15% phải` | đã chốt (V08) |
| Tốc độ nói | `~290–305 từ/phút` | đã đo |
| Giọng đọc | Chủ sở hữu gửi file vào (bỏ VoiceStudio); mốc từ bằng `faster-whisper large-v3` (`vad_filter=True`) | đã chốt (08/12) |
| Âm thanh | `loudnorm` mục tiêu `-15 LUFS`, đỉnh `<= -1 dBTP`; giọng rõ trên SFX (~25 dB lúc có lời) | đã đo |
| Vật liệu & Bevel | khối nhựa sạch, chi tiết bằng hình học, **cấm PBR tả thực** (`prompt/vat-lieu-texture.md`); bevel nhỏ `0,07–0,1` cho khối chính | chủ sở hữu chốt 2026-12-10 |
| Đèn EEVEE | `shadow_pool_size = 1024`; đèn phụ/trang trí đặt `use_shadow = False`; cảnh đêm `World >= 1.25` + đèn ấm `700W` cạnh người | đã đo (V02/V09) |
| Mặt nhân vật | Texture PNG nền trong suốt độ phân giải cao, thay ảnh vật liệu `mat_duong` | đã đo (V08) |
| Bản gửi điện thoại | `540p <= 25 MB` | đã chốt |
| Ổ đĩa & Blender | Dừng nếu ổ C `< 15 GB` (cần `>= 40 GB` trước khi quay); tối đa 2 tiến trình Blender | đã chốt |
