# Từ điển cách nói của chủ sở hữu (nói tắt -> nghĩa -> việc phải làm)

Chủ sở hữu nhắn từ điện thoại, hay nói tắt. Phiên mới hiểu và làm, **không hỏi lại nghĩa**. Mục [Q] là cách nói đã quan sát thấy; mục [S] là suy luận cần kiểm khi gặp. Phiên làm video bổ sung các cách nói mới vào đây sau mỗi video.

## Lệnh thao tác
| Chủ sở hữu nói | Nghĩa | Làm |
|---|---|---|
| "đẹp, render toàn bộ video" [Q] | Đã duyệt ảnh ghép, chốt | Render bản cuối toàn phim, rồi ghép, chấm, gửi 540p |
| "video ko phụ đề, không chỉnh màu" [Q] | Bỏ phụ đề và hậu kỳ màu | Ghép không phụ đề, không bloom/tăng màu/vignette/hạt; giữ màu như khung render |
| "nhân vật nữ nét mặt khắc khổ" [Q] | Chỉnh biểu cảm mặt nhân vật nữ | Sửa mặt (mày cau, nếp nhăn nhẹ, mắt buồn), xuất lại ảnh tĩnh để duyệt |
| "cpu đang rảnh thì cho cpu chạy, tối ưu tốc độ giữ nguyên chất lượng" [Q] | Dùng CPU cho việc không cần GPU | Chạy song song các việc CPU (ghép, nén, đo, phiên âm), giữ nguyên chất lượng render |
| "đang làm gì, làm tới đâu" [Q] | Báo tiến độ | Báo ngắn: đang ở bước nào, % xong, còn bao lâu, có chặn không |
| "ghi phiên" / "compat" | Lưu nhật ký / lưu rồi in lệnh /compact | Theo `CLAUDE.md` của bộ não |
| "gộp" | Gộp vào main | Tạo PR và gộp (chỉ khi chủ sở hữu bảo) |
| "hoàn thiện" [S] | Video xong | Chạy bước "Sau mỗi video" trong `khoi-dong-video-moi.md` |
| "sửa cảnh B050" (mã cảnh) [S] | Chỉ sửa cảnh đó | Sửa và render lại đúng cảnh, không render lại cả phim |

## Cách nói về hình ảnh (nghĩa và việc làm)
| Nói | Nghĩa | Làm |
|---|---|---|
| "trong thật hơn" [S] | Thêm cảm giác thật | Tăng texture PBR, bevel, ánh sáng, đạo cụ (xem `thuat-ngu-3d.md`) |
| "ngộp", "chóng mặt", "lao vào mặt" [S] | Camera quá mạnh | Giảm đẩy/kéo, nghiêng, lia; thêm cảnh tĩnh; theo `chuan-nhip-camera.md` |
| "đơn giản quá", "chỉ vậy thôi sao" [S] | Thiếu chi tiết | Thêm tiền-trung-hậu cảnh, đạo cụ, texture, ánh sáng |
| "còn AI", "dở", "khối hộp" [S] | Hình thô | Thay khối trơn bằng vật liệu thật, bevel, ánh sáng đúng |
| "tối quá" / "sáng quá" [S] | Ánh sáng | Chỉnh đèn chính/phụ/viền và độ phơi sáng, kiểm bằng ảnh tĩnh |
| "bị che mặt" [S] | Vật chắn camera | Dời camera hoặc vật chắn, kiểm ảnh ghép |
| "lặp cảnh" [S] | Dùng lại một góc | Đổi góc, cỡ cảnh khác |
| "nhanh hơn" / "chậm hơn" [S] | Nhịp hoặc tốc độ nói | Chỉnh cắt/phút, `atempo`, theo chuẩn |

## Thuật ngữ 3D
Tra `thuat-ngu-3d.md` (Là gì / Làm gì / Ví dụ / Lưu ý). Chủ sở hữu đã học các thuật ngữ đó; không giải thích lại dài dòng, chỉ nhắc nghĩa ngắn khi cần quyết định.
