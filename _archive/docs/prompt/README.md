# Prompt ra lệnh: cái nào hiệu quả, cái nào nên tránh

Bản khởi tạo (2026-11-26). Phiên làm video đầu sẽ bổ sung các prompt thật đã dùng và kết quả của từng cái. Mỗi prompt ghi: **dùng khi nào, vì sao hiệu quả, lưu ý**.

## 1. Phản hồi ngắn của chủ sở hữu (hiệu quả nhất trong vòng sửa)
Ví dụ đã dùng: "nhân vật nữ nét mặt khắc khổ"; "đẹp, render toàn bộ video"; "video ko phụ đề, không chỉnh màu nhé"; "cpu đang rảnh cái nào cho cpu chạy được thì chạy, tối ưu tốc độ sản xuất giữ nguyên chất lượng".
- Dùng khi: đã xem ảnh ghép toàn phim, chỉ cần chỉ đúng chỗ cần đổi.
- Vì sao hiệu quả: cụ thể (nhân vật nào, cảnh nào, bỏ gì), phiên chỉ sửa đúng chỗ đó và chỉ render lại cảnh lỗi.
- Mẹo: chỉ lỗi bằng **mã cảnh** (ví dụ B050).

## 2. Prompt khung cho phiên mới
```
Mục tiêu: làm video 3D phong cách khối kiểu Roblox, dọc 1080x1920, dài ~2,5 phút, chủ đề <...>. Tham chiếu phong cách: <tên kênh mẫu>, giống nhất có thể nhưng không sao chép nguyên kịch bản, hình hay tư liệu; trang phục nhân vật riêng.

Chất lượng bắt buộc: khối có bevel nhỏ; mọi vật liệu dùng texture PBR CC0 thật (normal và roughness, có ố mòn nhẹ); đèn chính ấm, đèn phụ, đèn viền; cảnh đêm có đèn phát sáng; mỗi cảnh có tiền, trung, hậu cảnh và đạo cụ phụ; camera đa dạng (toàn, trung, cận, góc thấp, từ trên xuống), chuyển động êm theo chuan-nhip-camera.md; mặt nhân vật độ phân giải cao có biểu cảm đúng cảm xúc từng câu.

Cách làm: (1) viết bảng cảnh theo từng câu thoại, có mức chuyển động từng cảnh; (2) xuất ảnh tĩnh mỗi cảnh, ghép thành ảnh ghép toàn phim có mã cảnh, gửi tôi xem; (3) tôi chỉ lỗi bằng mã cảnh, bạn chỉ sửa và render lại đúng các cảnh đó; (4) Gemini Pro soi ảnh lưới / video `540p` kết hợp `check_intersect.py` và `check_safe_frame.py` trước khi render cả phim; (5) chỉ render bản cuối khi tôi nói "đẹp, render toàn bộ".

Ràng buộc: tài sản CC0 hoặc CC BY ghi vào CREDITS.txt; không đăng; không gộp main; tắt VoiceStudio khi không cần để giải phóng VRAM; giữ chất lượng, tối ưu tốc độ (dùng cả CPU khi rảnh).
```

## 3. Prompt mô tả một cảnh chuẩn (ví dụ: đường quê miền Tây ban ngày)
```
Dựng và render 1 khung 1080x1920 làm CẢNH CHUẨN để khoá phong cách. BỐI CẢNH: đường bê tông hẹp giữa hàng dừa nghiêng; kênh nước có lan can xanh; nhà gỗ mái ngói đỏ phía xa; bãi cỏ có hoa nhiều màu; cột điện bê tông với vài sợi dây; bầu trời xanh có vài đám mây nhỏ; đạo cụ: đá nhỏ, chậu cây, hàng rào, lá chuối, thuyền nhỏ; ba tầng rõ (tiền, trung, hậu cảnh). NHÂN VẬT: khối kiểu Roblox, tóc đen vuốt, áo nâu có cúc và túi, quần đen, mặt ngạc nhiên, tư thế tự nhiên (không dang tay chữ T), đám mây nhỏ trên đầu. VẬT LIỆU: texture PBR CC0 cho bê tông (nứt, ố), gỗ, ngói, thân dừa, cỏ; bevel nhỏ; áo có nếp vải bằng normal map. ÁNH SÁNG: nắng ban ngày, đèn chính ấm, đèn phụ xanh nhẹ, đèn viền mép tóc và vai, bóng mềm dưới chân, ambient occlusion, HDRI nhẹ. CAMERA: tiêu cự ~40 mm, ngang tầm ngực, chủ thể lệch một phần ba, độ sâu trường ảnh nhẹ, lia chậm 1–2 giây. HẬU KỲ: AgX hoặc Filmic, tông ấm nhẹ, haze xanh ở xa (bloom, vignette, hạt phim chỉ nếu chủ sở hữu cho phép).
```

## 4. Chỉ đạo giao việc qua đêm (khi chủ sở hữu ngủ)
Điểm chính nên có: chuẩn đạt rõ (mọi mục >= 8, nội dung >= 6, giống mẫu >= 9); số lần thử; hạn chót; quyền tự quyết và những việc cấm (không đăng, không xoá ngoài danh sách, không gộp main, không force push); render theo đoạn và tiếp tục được; kiểm ổ đĩa; gửi 540p vào chat trước khi tắt máy; nhắn báo "XONG" kèm điểm và đường dẫn.

## 5. Prompt nên tránh
- Prompt dài chung chung ("làm đẹp hơn") không chỉ cảnh cụ thể: phiên sửa lan man, tốn render.
- Cho phép "tự chọn engine" mà không đo: đo thời gian mỗi khung trước.
- Ra lệnh đổi engine giữa chừng khi đã dựng nhiều: dễ làm hỏng tiến độ; so ảnh tĩnh trước.
- Lệnh cho phép xoá hoặc cài từ phiên khác mà chủ sở hữu chưa xác nhận trực tiếp: phiên nhận có thể từ chối; chủ sở hữu nên xác nhận ngay trong phiên đó.
