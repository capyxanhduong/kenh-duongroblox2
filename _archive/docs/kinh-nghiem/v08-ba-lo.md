# V08 "Cái ba lô tìm chủ" (Tập 03): bài học đầy đủ (viết 2026-12-08)

**ĐỌC FILE NÀY TRƯỚC KHI RENDER bất cứ thứ gì của V08 hoặc video sau.** Đọc lại tốn ít token hơn nhiều so với render sai rồi làm lại (ý chủ sở hữu 2026-12-08).
Ký hiệu: **[Q]** lời chủ sở hữu hoặc số đo được. **[S]** suy luận của phiên, chưa được xác nhận.
Giờ trong bảng lời chủ sở hữu lấy theo bản ghi phiên (giờ UTC).

## 0. Soát trước khi render (rút từ mọi lỗi bên dưới)
1. Chỗ chủ sở hữu chưa duyệt hướng (mở đầu, bối cảnh, kiểu máy mới): **đề xuất bằng chữ hoặc sơ đồ trước, chờ duyệt**, rồi mới dựng.
2. Bối cảnh ngoài trời: làng thưa, đường đất rộng, cong ngẫu nhiên; không dùng phố của tập trước; không một phố chật, không ô bàn cờ.
3. Cỡ trong khung: đầu <= 16% chiều cao khung, cả người <= 40% (mức 40% chủ sở hữu chưa duyệt riêng).
4. Chiều cao: trẻ con thấp hơn người lớn, cửa cao hơn đầu người. Đổi cỡ xong thì đo lại (`do_ty_le.py`).
5. Đoạn có đạo cụ dài: một vật không quay liền quá 2 cảnh; mỗi đoạn dài có ít nhất một cảnh tổng; chen người và hồi tưởng.
6. Đổi đường đi, tốc độ nhân vật hoặc đường máy: quay thử thưa **cả đường máy** (`THU=4`), soi máy có đâm vào người, cây, tường không.
7. Tên xương, tên nét mặt đúng (xem mục 5); đặt `bieu_cam` không đổi mặt.
8. Soi bảng khung trước khi gửi: khung một màu, vật che mặt, vật lơ lửng, vật không gắn parent.
9. Chỉ quay lại cảnh có đổi; ghi số cảnh vào lệnh `phim.py`.

## 1. Lời chủ sở hữu, cách hiểu, việc đã làm, trạng thái
| Lúc | Lời [Q] (gần nguyên văn) | Cách hiểu, suy luận [S] | Đã làm | Trạng thái |
|---|---|---|---|---|
| 07/12 11:33 | "dựng lại mới hoàn toàn bằng eevee" | bỏ bản V08 cũ; mã mới, không vá mã cũ | `tools/ba-lo-2/` | xong |
| 11:43 | "dựng con đường khác đi. ko liên quan đến các video cũ" | mỗi tập có bối cảnh ngoài trời riêng; người xem không được nhận ra phố cũ | `duong_moi.py`, sau là `lang.py` | xong |
| 12:24 | "xem lại tỷ lệ nhân vật, tỷ lệ thế giới và khi xem trên đt, tv, máy tính" | hai việc khác nhau: (a) người so với nhà, cửa, sạp; (b) người so với khung hình | TYLE, trần khung | xong (a); (b) còn chờ duyệt mức mới |
| 12:27 | "thay 2 nhân vật học sinh, thêm quần chúng" | phố phải đông, đa dạng người | `QUAN_CHUNG` 14 biến thể | xong |
| 13:12 | 3 s đầu từ trên cao bay xuống; đồ vật tự tìm chủ; người thản nhiên né; người quên bánh mì khác người quên xe đạp; đoạn ba lô chen cảnh có ba | mỗi câu lời phải có hình đúng câu đó; hai vai khác nhau thì hai người khác nhau | VAI ban_banh, chu_xe, ba | phần vai xong; phần mở đầu đã đổi nhiều lần |
| 13:44 | "nhịp dựng, cảnh đúng lời, đúng thứ người xem cần thấy làm rất tốt. nhưng hơi thiếu đa dạng, thiếu cảnh tổng... nhân vật to quá tràn màn hình" | **GIỮ cách chia cảnh theo lời**; chỉ thêm đa dạng, cảnh tổng, lùi máy. Ba cất ba lô vào tủ, ba đeo ba lô là các hình ông gợi ra | cảnh ben, hồi tưởng, trần khung | xong |
| 14:29 | giây đầu cần thị trấn đẹp, rộng, nhiều đường; cảnh sau không thấy thị trấn nên không render lại | tiết kiệm render: chỉ quay lại cảnh bị ảnh hưởng | `tran_rong.py` (đã bỏ) | thay bằng làng |
| 14:42 | nhà thưa hơn, đường đất nhiều và rộng hơn, ngẫu nhiên không quy hoạch; đoạn đồ vật cắt nhiều cảnh | chủ sở hữu muốn **làng quê thoáng**, không phải thị trấn kiểu bản đồ; "cắt nhiều cảnh" không có nghĩa cắt vụn 0,5 s | `lang.py` | được duyệt |
| 15:07 | "render lại những cảnh sau theo thị trấn mới" | mọi cảnh ngoài trời phải cùng một làng, nếu không người xem thấy hai thế giới | `lang_gan.py` | xong |
| 15:52 | "5s đầu bị rối... zoom kiểu vặn" | quá nhiều cảnh ngắn gây rối | còn 5 cảnh, thêm vặn | vặn bị bác |
| 15:56 | "bỏ vặn xoay; nhịp này ok nhưng không hay, cảnh sơ sài, camera nghèo nàn; xem lại 10s đầu của Rô và gneef" | giữ nhịp, đổi nội dung hình và đường máy; không dùng mẹo xoay | xem 7 video mẫu | xong |
| 16:12 | "nhìn giả, quá nhiều đồ vật, ít người dân, không tự nhiên, đoạn này Rô chưa cần xuất hiện. đề xuất" | [S] "Rô" ở đây là nhân vật chính (Dương). Điều lạ phải xảy ra trong đời sống thật: đông người làm việc bình thường, ít vật, mỗi lúc một vật | đề xuất 2 phương án | **chưa duyệt** |
| 16:17 | máy cố định rồi lia theo; máy chạy cùng, người không văng khỏi khung; khoá vào đầu, đầu nhún thì máy nhún theo | khoá máy theo một điểm trên người, chuyển động mượt; "còn khoá kiểu khác tôi chưa biết" = phiên tự đề xuất thêm | `khoa_may.py` 4 kiểu | được duyệt |
| 16:17 (giữa lượt) | nhún theo vật lý của thứ đang quay; đi, đạp xe nhún nhẹ hoặc không; áo mưa bay thì máy bay theo; đừng lạm dụng | nhún phục vụ cảm giác thật, không phải hiệu ứng trang trí | ghi nhật ký | quy tắc đang áp dụng |
| 16:44 | "lấy cả 4; cho nhún nhiều hơn, gối co, thấp trọng tâm, gắn xương, có hồn; máy đặt xa ra; chỉnh toàn bộ tỷ lệ cho đt, tv, pc, laptop, ipad" | "có hồn" = chuyển động có trọng lượng: tiếp đất, chùng gối, đạp, bay | `dang_chay.py`, TRAN 0.16/0.40 | đã gửi thử; cả phim chưa quay lại |
| 08/12 15:47 | hiệu ứng âm thanh thêm qua đâu | muốn biết nguồn và cách làm | trả lời: chưa thêm | chờ chọn nguồn |
| 16:01 | "cho nhân vật chạy nhanh hơn" | [S] dáng đã được nhưng cảm giác chậm, chưa đủ gấp cho cảnh đuổi | TOC 20, NHIP 3.4 | đã gửi, chờ ý kiến |
| 16:31 | ghi kinh nghiệm và nhật ký đầy đủ, đúng ý, thêm suy luận theo ngữ cảnh; đã nhắc rồi | ghi cụt thì phiên sau render sai; ưu tiên đủ ý hơn tiết kiệm chữ | file này | đang áp dụng |

## 2. Máy quay: 4 kiểu khoá đã duyệt (`tools/ba-lo-2/khoa_may.py`)
| Kiểu | Cách đặt | Mức nhún | Dùng khi [S] |
|---|---|---|---|
| 1 Đứng yên lia theo | máy ở một điểm, xoay theo; ống kính tự đổi (28–100 mm) để người không văng | trộn 35% đầu thật | người đi qua, ba dắt xe |
| 2 Chạy cùng | cách theo hướng (3, -17, 3), 45 mm | 55% | đi đường, đuổi theo, đồ vật chạy |
| 3 Khoá đầu (chưa phải tracking, xem 2b) | theo đúng đầu, trễ 0,03 s, 45 mm | 100% | chạy gấp, cao trào trong mưa |
| 4 Dẫn trước lượn sang bên | trước mặt, xoay 181° đến 207°, 35 mm | 45% | cần thấy mặt khi đang chạy |

- Điểm nhìn thấp hơn đầu 1,7 đơn vị. Cả người chiếm 40% chiều cao khung (env `PHAN`).
- Nhún theo vật lý [Q]: chạy, nảy thì nhún; đi, đạp xe thì nhẹ hoặc không; áo mưa bay thì máy bay theo, chỉ nhún nếu áo nhấp nhô. Không lạm dụng.
- Đo 3 đoạn đi, chạy của Rô và gneef (ước lượng thô): máy họ đi êm, không nhún từng bước. Chủ sở hữu muốn nhún rõ hơn mẫu, nên **theo chủ sở hữu**.

### 2b. TRACKING: chủ sở hữu chỉnh lại cách hiểu (2026-12-08)
- **[Q]** "không phải rung theo nhân vật mà nó gọi là máy ảnh dõi theo, chọn 1 điểm trên nhân vật để luôn giữ cái đó ở giữa khung hình, chuyển động mượt mà. gọi là hiệu ứng tracking."
- **Lỗi hiểu của phiên:** từ lời 07/12 ("lấy 1 điểm trên đầu làm tâm... camera nhún theo") phiên chỉ chú ý chữ "nhún", bỏ chữ "làm tâm". Cả 4 kiểu cũ đặt điểm nhìn thấp hơn đầu 1,7 đơn vị và trộn 35–55% đầu thật, nên **không điểm nào nằm giữa khung**. Tên "khoá đầu: máy nhún theo" gây hiểu sai.
- **[S]** Mục tiêu là tâm đứng yên để mắt người xem bám một chỗ, cảnh chạy qua; nhún là hệ quả ở nền, không phải thứ cần phô. Yêu cầu "nhân vật nhún nhiều, gối co" vẫn đúng cho **dáng nhân vật**.
- **Cách làm** (`khoa_may.py`, kiểu số 5 và 6 trong lệnh): vị trí máy = điểm đầu làm mượt ±0,35 s + khoảng cách (3, -17, 1,6), 45 mm; hướng máy nhắm: **A (số 5)** đúng điểm đầu; **B (số 6)** đầu làm mượt ±0,18 s.
- **Số đo [Q]** độ lệch điểm đầu so với tâm: A 0,00% / 0,00% (ngang / dọc); B tối đa 1,87% / 5,78% khung.
- **Trạng thái:** quay thử `V08_tracking.mp4`, chờ chọn A hay B. Vòng tròn vàng ở tâm chỉ để kiểm, không đưa vào phim. 4 kiểu cũ đã duyệt vẫn giữ; chưa hỏi tracking có thay kiểu 3 không.
- **Tránh:** khi chủ sở hữu tả một hiệu ứng, nhắc lại bằng một câu "điểm nào đứng yên, cái gì chuyển động" và đo được, rồi mới render.

## 3. Dáng chạy (`tools/ba-lo-2/dang_chay.py: chay_that`)
- Xương: `goc, than, dau, tay_tren.L/R, tay_duoi.L/R, dui.L/R, cang.L/R`. `dui` dương là đưa ra trước, `cang` âm là gập gối, `than`/`dau` âm là cúi trước.
- 8 mốc (đùi, gối) nội suy Catmull-Rom. Chân chịu lực gập thêm (+24, -50) x `chung_sau`.
- Độ cao hông tính theo đỉnh thấp nhất của lưới `chan_*` nên chân chạm đất thật; cộng cung bay `bay` ở nửa sau mỗi bước.
- Giá trị đang dùng: `bay=1.4`, `chung_sau=.85`, bản chạy nhanh thêm `manh=1.08`, `nghieng=8`.
- Số đo độ nhún đầu [Q]: bản đầu 0,89 đơn vị (9% chiều cao người); `bay=1.75, chung_sau=1.0` ra 2,52 (26%). Giá trị đang dùng **chưa đo**.
- Tốc độ: chậm 11,5 đơn vị/s, 2,7 bước/s (bị coi là chậm); nhanh 20 đơn vị/s, 3,4 bước/s. [S] Người cao 9,72 đơn vị, nếu là trẻ 1,3 m thì khoảng 1,5 m/s và 2,7 m/s.
- **Chưa kiểm:** bàn chân có trượt trên đất ở tốc độ 20 không (sải 5,9 đơn vị/bước).
- **Chưa áp vào phim:** `phim.py` chưa gọi `chay_that`; các cảnh đuổi trong phim vẫn dáng cũ.

## 4. Tỷ lệ và khung hình
- Người so với thế giới (`nen.py`, TYLE mặc định bật): Dương và bạn x0,77; nhà x(1.35, 1.35, 1.5); sạp x1,4. Trước đó đo được: đường cao 12,6, mẹ 12,3, em nhỏ nho_1 8,5, cửa nhà 7,8 (thấp hơn người).
- Người so với khung (`phim.py: may_()` nới ống kính, máy đứng yên nên không chui tường): mới `TRAN=0.16,0.40`, cũ `0.22,0.50`. Đầu lớn nhất đo 42 cảnh: 0,22 xuống 0,16. Cảnh đại cận tay chân giữ nguyên: `CHUA={24,28,56,70,72}`.
- Ảnh so: `C:\Projects\kenh-botocdo-out\V08-moi\khung_cu_moi.jpg`, `khung_thiet_bi.jpg` (mô phỏng thiết bị là ước lượng theo góc nhìn, **chưa xem trên máy thật**).
- Vùng Shorts trên điện thoại (ước lượng): tránh chữ và vật chính ở 10% trên, 22% dưới, 15% cột phải.

## 5. Lỗi đã gặp: hiện tượng, nguyên nhân, cách sửa, cách tránh
| # | Hiện tượng | Nguyên nhân | Sửa | Tránh |
|---|---|---|---|---|
| V1 | Tư thế không có tác dụng, không báo lỗi | tên xương có dấu | `dang()` báo lỗi khi tên lạ | dùng đúng tên ở mục 3 |
| V2 | Mặt không đổi | đặt `sk["bieu_cam"]` không làm gì | thay ảnh vật liệu `mat_duong` | mặt ở `V07/mat/` và `V08-moi/mat/` (`mat_v08.py`) |
| V3 | Em nhỏ to bằng người lớn | `nv()` ghi đè cỡ gốc rig (0,6–0,68) | nhân với cỡ gốc | đổi cỡ xong đo chiều cao |
| V4 | Đạo cụ, cánh tủ hiện sai chỗ, chắn cảnh | không gắn parent | gắn parent | soi bảng khung mọi cảnh |
| V5 | Khung một màu | máy nằm ngoài tường hoặc trong cây, người | dời máy hoặc vật | lớp và chợ mưa: `abs(x máy) < 11`; soi trước khi báo |
| V6 | Chạy nhanh hơn thì máy đâm người, tán cây | đi xa hơn nên đường máy đổi | dời người nền, 3 vùng cấm `cho_chay`, máy kiểu 2 lệch ngang 6 xuống 3 | đổi tốc độ là soi lại cả đường máy |
| V7 | Cây, bụi che kín khung đầu | chỉ chừa vùng trống ở chủ thể | thêm vùng CHUA ở **vị trí máy** | |
| V8 | Nhìn từ cao: đường chìm vào nền, dốc lơ lửng | màu gần nhau; không dựng đất bên dưới | đường khác màu, rộng >= 14; có đất và nhà ở dưới | |
| V9 | Ô cửa đêm thành mảng trắng; bộ đệm bóng đầy | phát sáng quá mạnh; nhiều đèn đổ bóng | emit .55; đèn lồng `use_shadow=False` | |
| V10 | Vũng nước đêm thành lỗ đen | màu tối kim loại | xanh sáng, alpha .55 | |
| V11 | Mưa che mặt | hạt quá sáng và to | alpha .24, bán kính .012 | thử ở cỡ cận |
| V12 | Phiên âm nuốt 8,3 s giọng, không báo lỗi | Whisper large-v3 không VAD | `vad_filter=True`, `min_silence_duration_ms=200` | đếm từ so kịch bản, tìm khoảng trống bất thường |
| V13 | Hai phiên cùng làm một việc trên một repo | mở thêm phiên khác | chủ sở hữu dừng phiên kia | một video một phiên (lặp H11) |
| V14 | Lệnh `python -c` nhiều dòng treo; `cp` đôi khi "Permission denied" | Git Bash trên Windows | ghi tệp rồi chạy `python -I`; `cat a > b` | lặp B1, I4 |

## 6. Vì sao V08 tốn nhiều vòng [S]
- Mở đầu làm lại qua nhiều bản (3, 5, 6, 8, 9) và bản 9 vẫn bị bác: phiên dựng ngay theo cách hiểu của mình thay vì chốt hình dung bằng chữ hoặc ảnh phác trước.
- Thị trấn dựng 2 lần rồi bỏ (`thi_tran.py`, `tran_rong.py`): chưa hỏi chủ sở hữu muốn kiểu làng nào.
- Cỡ nhân vật bị nhắc 3 lần (12:24, 13:44, 16:44): mỗi lần chỉ chỉnh vừa đủ qua mức cũ, không có ảnh so nhiều thiết bị để chốt một lần.
- Quy tắc rút từ video mẫu ("dàn đồ vật số lượng lớn") áp quá máy móc nên ra hình giả. Mẫu là gợi ý, ý chủ sở hữu và câu chuyện quyết.

## 7. Số liệu và lệnh
- Giọng: 150,13 s, 691 từ, 276 từ/phút. Bảng 89 cảnh: `C:/Projects/kenh-botocdo-out/V08/canh.json`.
- Nháp cả phim (360x640, 8 mẫu, 15 fps, 2252 khung, 2 Blender): 608–915 s.
- Bản thử 4 kiểu máy (540p, 16 mẫu, 24 fps, 228 khung, 1 Blender): khoảng 13 phút.
- `bash tools/ba-lo-2/quay_nhap.sh <thư mục> 360 8 15`
- `python -X utf8 tools/ba-lo-2/ghep_phim.py <khung> <ra.mp4> 15` (chỉ giọng, loudnorm I=-15)
- `blender -b -P tools/ba-lo-2/phim.py -- <nhóm> <thư mục> <rộng> <mẫu> <fps> <all|thu|số cảnh>`
- `THU=4 blender -b -P tools/ba-lo-2/khoa_may.py -- <thư mục> 270 8 0,1,2,3,4` (kiểu 4 trong lệnh là máy nhìn ngang để soi chân)
- `nhoe.py` chỉ chạy một lần ngay sau khi quay lại cảnh 1–4.

## 8. Việc còn mở (2026-12-08)
1. Chủ sở hữu duyệt tốc độ chạy mới và mức khung 16%/40%.
2. **Mở đầu:** bản 9 đã bị bác. Hai đề xuất chờ duyệt. A: một cú liền theo cái nón bị bỏ quên. B (khuyên): giếng làng với xô để quên (0–2 s), nón lăn giữa chân người (2–4 s), dép bò về dưới chân ông ở quán trà (4–6,4 s). Nguyên tắc: đông người làm việc thật, mỗi lúc một vật lạ có trọng lượng, phản ứng nhẹ, Dương chưa xuất hiện.
3. Đưa `chay_that` và 4 kiểu máy vào cảnh phim. [S] đoạn ba: kiểu 1, 2; áo mưa: máy bay theo; đuổi trong mưa: kiểu 3.
4. Điểm yếu đã biết: thư trong ba lô như tấm bìa trắng; tay mẹ cầm nến như nến trên gỗ; bóng cuối là khối đen đặc; ảnh "lưng ba" còn khối.
5. Âm thanh: chưa có. Đề xuất tiếng CC0 cho mưa, chuông, bước chân, cửa (xin phép trước khi tải, ghi `CREDITS.txt`), còn lại tự tổng hợp, nhạc nhẹ. Chờ chọn.
6. Render 1080x1920 (đo thời gian trước), tự chấm độc lập, chủ sở hữu duyệt mới được đăng.
7. [S] Mặc định đang dùng, chưa xác nhận: không phụ đề.
