# Thuật ngữ 3D cho người mới (tài liệu tham khảo)

Ngày ghi: 2026-11-26, theo yêu cầu của chủ sở hữu (người mới học 3D). Kiến thức chung, **chưa kiểm chứng riêng cho Blender 5.3** và chưa đo trên PC của chủ sở hữu (RTX 5060 Ti 8 GB VRAM, 16 GB RAM). Mỗi thuật ngữ theo bố cục: Là gì / Làm gì / Ví dụ / Lưu ý.

## Nguyên tắc nhớ nhanh
- **Hình học = hình dáng; texture = bề mặt; ánh sáng = cảm giác thật.**
- Thêm hình học tốn bộ nhớ và thời gian dựng cảnh (vừa phải). Chi tiết bằng texture tốn chủ yếu VRAM, gần như không tốn thời gian tính. Ánh sáng và hiệu ứng nặng (ray tracing, sương mù thể tích, nhiều đèn đổ bóng) thường tốn thời gian render nhất.
- Hình học thật cho viền và hình dáng ngoài; texture và normal map cho bề mặt.

## A. Hình khối
**Hình học (geometry, đa giác).** Là gì: hình dáng thật của vật, ghép từ các mặt phẳng nhỏ. Làm gì: quyết định hình dáng và bóng đổ. Ví dụ: khung cửa, mái nhà, thân nhân vật. Lưu ý: nhiều quá thì tốn bộ nhớ; hình học chuyển động hoặc biến dạng (nhân vật có xương) bị tính lại mỗi khung.

**Bevel.** Là gì: bo nhẹ các cạnh khối. Làm gì: cạnh bắt sáng, bớt vẻ vuông cứng như nhựa mới. Ví dụ: cạnh viên gạch, mép bàn. Lưu ý: thêm rất ít hình học, chỉ dùng 1–2 lớp bo nhỏ.

**Instancing (nhân bản).** Là gì: nhân một vật ra nhiều bản mà máy chỉ nhớ một bản gốc. Làm gì: thêm nhiều chi tiết mà ít tốn bộ nhớ. Ví dụ: hàng trăm cọng cỏ, hàng rào, viên đá. Lưu ý: bản sao giống hệt thì lộ, nên xoay hoặc đổi cỡ ngẫu nhiên.

**Đạo cụ (props).** Là gì: vật nhỏ trang trí. Làm gì: làm cảnh có sự sống, bớt trống trải. Ví dụ: chậu cây, hộp, dây điện, biển hiệu. Lưu ý: đặt đúng ngữ cảnh, đừng nhồi quá nhiều.

## B. Vật liệu và texture
**Texture.** Là gì: các lớp ảnh dán lên bề mặt vật thể. Làm gì: cho vân, màu, vết bẩn, độ nhám mà không thêm hình học. Ví dụ: tường gạch có hình viên gạch, vết ố, rêu. Lưu ý: texture lớn tốn VRAM; ảnh lặp đều lộ ô vuông, cần thêm lớp bẩn ngẫu nhiên; kích thước texture phải khớp kích thước thật của vật.

**Bộ texture PBR.** Là gì: bộ nhiều ảnh, mỗi ảnh lo một việc. Làm gì: màu gốc (albedo) cho màu và hoa văn; normal giả độ nổi; roughness cho chỗ bóng chỗ nhám; ambient occlusion làm tối khe góc; height/displacement cho độ cao thật. Ví dụ: gạch có màu đỏ, vân nổi, mạch vữa nhám hơn mặt gạch. Lưu ý: height/displacement tốn thêm thời gian, dùng có chọn lọc.

**Normal map.** Là gì: ảnh mô tả hướng của từng điểm trên bề mặt. Làm gì: giả vân nổi mà không thêm đa giác. Ví dụ: vân gỗ, nếp vải, rãnh gạch. Lưu ý: nhìn xiên hoặc ở viền hình dáng thì lộ là giả.

**Roughness (độ nhám).** Là gì: mức bề mặt bóng hay xỉn. Làm gì: quyết định phản chiếu gắt hay mờ. Ví dụ: nền ướt mưa nhám thấp thì bóng, phản chiếu đèn. Lưu ý: cùng màu mà roughness khác thì trông như vật liệu khác.

**Vật liệu (material).** Là gì: gói thiết lập quyết định bề mặt trông thế nào. Làm gì: làm vật trông như gỗ, kim loại, nhựa, vải. Ví dụ: cùng một khối hộp, đổi vật liệu thành gạch hay gỗ. Lưu ý: texture đẹp mà độ bóng sai vẫn trông giả.

**Grunge / edge wear.** Là gì: lớp ố bẩn, vết mòn ở cạnh. Làm gì: bớt vẻ mới tinh như nhựa. Ví dụ: tường loang bẩn, mép bàn trầy. Lưu ý: nhẹ tay, bẩn quá thành cũ nát.

## C. Ánh sáng
**Đèn 3 điểm.** Là gì: ba nguồn sáng gồm đèn chính, đèn phụ, đèn viền. Làm gì: đèn chính tạo hình khối, đèn phụ làm dịu bóng, đèn viền tách vật khỏi nền. Ví dụ: nhân vật đứng giữa phố tối. Lưu ý: đèn chính nên ấm, đèn phụ yếu hơn.

**Đèn viền (rim light).** Là gì: ánh sáng chiếu từ sau tạo đường viền sáng ở mép vật. Làm gì: tách nhân vật khỏi nền, tăng chiều sâu. Ví dụ: viền sáng quanh vai và tóc. Lưu ý: quá sáng thì nhìn như phát sáng.

**HDRI.** Là gì: ảnh bầu trời 360 độ dùng làm ánh sáng nền. Làm gì: ánh sáng và phản chiếu tự nhiên từ mọi phía. Ví dụ: bầu trời hoàng hôn chiếu sáng cả cảnh. Lưu ý: dùng làm nền nhẹ, thêm đèn riêng để tạo hình.

**Emissive.** Là gì: vật liệu tự phát sáng. Làm gì: làm đèn đường, cửa sổ, đèn lồng sáng. Ví dụ: cửa sổ vàng ấm trong cảnh đêm. Lưu ý: không tự chiếu sáng mạnh như đèn thật, cần thêm đèn nếu muốn sáng lan ra.

**Bóng mềm (soft shadow).** Là gì: bóng có mép mờ dần. Làm gì: tự nhiên hơn bóng gắt. Ví dụ: bóng nhân vật trên đường lúc trời nhiều mây. Lưu ý: nguồn sáng càng lớn thì bóng càng mềm.

**Ambient occlusion (AO).** Là gì: làm tối nhẹ các khe, góc, chỗ tiếp giáp. Làm gì: tăng chiều sâu, vật không lơ lửng. Ví dụ: chân tường, gầm bàn. Lưu ý: quá đậm thành bẩn.

**Bake (nướng ánh sáng).** Là gì: tính ánh sáng một lần rồi lưu lại dùng tiếp. Làm gì: giảm tính toán lặp lại mỗi khung. Ví dụ: ánh sáng cố định của một bối cảnh. Lưu ý: đổi đèn hoặc vật thì phải nướng lại.

**Sương mù thể tích, tia sáng.** Là gì: hiệu ứng khói, bụi, tia sáng xuyên không khí. Làm gì: tạo không khí, chiều sâu, cảm giác điện ảnh. Ví dụ: tia đèn đường trong mưa đêm. Lưu ý: tốn thời gian render, chỉ dùng ở vài cảnh then chốt.

## D. Render (tính ra hình)
**EEVEE và Cycles.** Là gì: hai cách tính ra hình trong Blender. Làm gì: EEVEE tính nhanh kiểu thời gian thực; Cycles mô phỏng đường đi ánh sáng thật nên đẹp hơn nhưng chậm. Ví dụ: phong cách khối dùng EEVEE; cảnh đêm mưa phản chiếu có thể dùng Cycles. Lưu ý: chốt bằng cách so ảnh tĩnh cùng một cảnh và đo thời gian mỗi khung.

**Ray tracing.** Là gì: theo dõi tia sáng để tính phản chiếu và bóng chính xác hơn. Làm gì: phản chiếu và ánh sáng bật lại đẹp hơn. Ví dụ: nền ướt phản chiếu đèn. Lưu ý: tốn thời gian và VRAM.

**Samples (số mẫu).** Là gì: số lần tính mỗi điểm ảnh. Làm gì: nhiều mẫu thì hình mịn ít nhiễu nhưng lâu hơn. Ví dụ: 12–24 mẫu cho bản thử, cao hơn cho bản cuối. Lưu ý: dùng khử nhiễu để hạ mẫu, nhưng khử nhiễu có thể nhấp nháy giữa các khung.

**Khử nhiễu (denoise).** Là gì: thuật toán làm mịn nhiễu hạt khi ít mẫu. Làm gì: cho phép render nhanh mà vẫn sạch. Ví dụ: OptiX trên card NVIDIA. Lưu ý: có thể làm mờ chi tiết hoặc nhấp nháy.

**VRAM.** Là gì: bộ nhớ của card đồ họa (máy chủ sở hữu 8 GB). Làm gì: chứa texture và hình khối khi render. Ví dụ: nhiều texture 4K làm đầy VRAM. Lưu ý: đầy VRAM thì render chậm hẳn hoặc lỗi; tắt app thừa (VoiceStudio, trình duyệt) trước khi render.

## E. Camera
**Tiêu cự (focal length).** Là gì: độ rộng hẹp của ống kính. Làm gì: quyết định cảm giác khung hình. Ví dụ: 35–50 mm cho cảm giác tự nhiên. Lưu ý: quá rộng thì méo, quá hẹp thì mất bối cảnh.

**Bố cục.** Là gì: cách sắp xếp chủ thể trong khung. Làm gì: dẫn mắt người xem đúng chỗ. Ví dụ: quy tắc một phần ba, đặt chủ thể lệch khỏi giữa. Lưu ý: xen toàn, trung, cận cảnh để không nhàm.

**Độ sâu trường ảnh (DOF).** Là gì: nền hoặc tiền cảnh mờ khi lấy nét vào chủ thể. Làm gì: dồn mắt vào chủ thể, giống phim. Ví dụ: cận mặt nhân vật, nền mờ. Lưu ý: hơi tốn thời gian, dùng cho cận cảnh.

**Nhoè chuyển động (motion blur).** Là gì: nhoè nhẹ khi vật hay camera chuyển động nhanh. Làm gì: chuyển động mượt và thật hơn. Ví dụ: camera lia nhanh. Lưu ý: hơi tốn thời gian.

**Tiền, trung, hậu cảnh.** Là gì: ba lớp theo khoảng cách (vật gần, chủ thể, nền xa). Làm gì: tạo chiều sâu. Ví dụ: cành cây mờ ở góc, nhân vật giữa, núi xa. Lưu ý: không để mảng trống lớn ở lớp nào.

## F. Hậu kỳ và màu
**AgX / Filmic.** Là gì: cách chuyển màu từ máy tính ra hình hiển thị. Làm gì: vùng sáng không cháy trắng, màu mềm tự nhiên. Ví dụ: đèn đường sáng mà vẫn thấy chi tiết. Lưu ý: chọn một kiểu và dùng nhất quán cả video.

**Chỉnh màu (color grading).** Là gì: chỉnh tông màu và độ tương phản cuối cùng. Làm gì: cả video cùng một tông, có cảm xúc. Ví dụ: cảnh buồn tông lạnh, cảnh ấm tông vàng. Lưu ý: tham khảo tông của kênh mẫu.

**Bloom / glare.** Là gì: ánh sáng tỏa nhẹ quanh nguồn sáng mạnh. Làm gì: đèn trông sáng thật. Ví dụ: quầng quanh đèn đường. Lưu ý: nhẹ tay, quá nhiều thì bị mờ.

**Vignette và hạt phim.** Là gì: vignette làm tối nhẹ bốn góc; hạt phim là nhiễu rất nhẹ. Làm gì: dồn mắt vào giữa; bớt vẻ máy tính quá sạch. Ví dụ: phủ lên cả video ở bước cuối. Lưu ý: rất nhẹ, người xem không nên nhận ra.

## G. Chuyển động và âm thanh
**Ease in / ease out.** Là gì: chuyển động bắt đầu chậm, nhanh ở giữa, chậm lại ở cuối. Làm gì: chuyển động tự nhiên, không gượng. Ví dụ: nhân vật bắt đầu bước đi. Lưu ý: chuyển động đều như máy là dấu hiệu dở.

**Anticipation và follow-through.** Là gì: động tác chuẩn bị trước khi làm; phần phụ vẫn động tiếp sau khi dừng. Làm gì: cho nhân vật có trọng lượng và hồn. Ví dụ: hạ người trước khi nhảy; tóc và áo đung đưa sau khi dừng. Lưu ý: làm rất nhẹ với phong cách khối.

**Foley / SFX / ambience.** Là gì: tiếng động đúng cảnh / hiệu ứng / tiếng nền không khí. Làm gì: làm hình ảnh thật hơn. Ví dụ: bước chân, tiếng mưa, tiếng gió. Lưu ý: nhạc phải nhỏ lại khi có giọng (ducking), không át giọng.

## H. Mười thứ cần nhớ nhất
1. Bevel: bo nhẹ cạnh khối để bắt sáng. 2. Texture PBR: ảnh bề mặt thật thay vì màu phẳng. 3. Đèn 3 điểm. 4. Đèn viền. 5. Emissive cho cảnh đêm. 6. AgX/Filmic. 7. Chỉnh màu cả video. 8. Vignette + hạt phim (rất nhẹ). 9. Tiền-trung-hậu cảnh. 10. Ease in/out.
Dùng có chừng mực vì tốn thời gian: sương mù thể tích, độ sâu trường ảnh, nhoè chuyển động, ray tracing.
