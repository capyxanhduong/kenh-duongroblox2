# Chuẩn nhịp và camera (so với kênh tham chiếu Rô tới chơi)
> **Cập nhật 2026-12-15:** Mọi số đo trong tệp này (cắt/phút, trung vị, tỉ lệ cảnh mạnh/đứng yên, các mức tối thiểu) chỉ là **số đo tham khảo của kênh mẫu**, không phải định mức. Số shot, độ dài shot, nhịp cắt và góc máy là Tầng 2 linh hoạt, theo `prompt/giao-an-phim-ngan-duong.md`.

Nguồn số đo: bảng chủ sở hữu và phiên làm video đầu đo cùng cách (2026-11-26). **Cảnh báo:** chuẩn dựa trên một kênh và hai video (chọn theo lượt xem cao); lượt xem cao chưa chắc do camera. Coi là mốc tham chiếu, không phải luật tuyệt đối. Ngưỡng định nghĩa "cảnh chuyển động mạnh" chưa được ghi, nên chỉ so được khi đo **cùng cách**.

## Hai video chuẩn
- **Chuẩn chính** (nhịp, máy quay toàn phim): Rô tới chơi, "Quả bóng nằm sau hàng rào" (10,7 triệu xem).
- **Chuẩn phụ** (đoạn đêm và cảm xúc): Rô tới chơi, "Cần được gọi tên" (9,2 triệu xem), máy rất êm.

## Số đo
| Chỉ số | Video đầu (bản đo) | Chuẩn chính | Chuẩn phụ | Nhận xét |
|---|---|---|---|---|
| Cắt mỗi phút | 43 | 41 | 33 | Ổn |
| Cảnh trung vị | 1,46 s | 1,47 s | 1,70 s | Ổn |
| Cảnh gần đứng yên | 1% | 18% | 23% | Không có chỗ thở |
| Cảnh chuyển động mạnh | 60% | 49% | 7% | Quá tay |
| Mạnh liên tiếp nhiều nhất | 28 | 6 | 1 | Ngộp |
| Đẩy, kéo máy mỗi giây | 20% | 9% | 11% | Gấp đôi chuẩn |
| Nghiêng máy mỗi giây | 2,1° (đầu phim 7–9°, có cú 40°) | 0,9° | 0,3° | Chóng mặt |
| Dịch khung mỗi giây | 10% (đầu phim 23–43%) | 8% | 1,5% | Rối ở đầu |
| Từ mỗi phút | 273 | 303 | 303 | Chậm hơn chuẩn ~10% |

Ghi chú tổng hợp (cả nhóm 9 video tiếng Việt): cảnh gần đứng yên trung vị 21% (10–58%); cảnh mạnh liên tiếp 5 (1–11); cảnh mạnh 37%; đẩy kéo 7%/giây (5–11); nghiêng 0,8°/giây; lia 6%/giây (1,5–14).

## Mục tiêu cho video sau (đề nghị)
| Chỉ số | Mục tiêu |
|---|---|
| Cắt mỗi phút | 35–45 |
| Cảnh gần đứng yên | 15–25% |
| Cảnh chuyển động mạnh | 35–50% cảnh thường; dưới 10% cảnh cảm xúc |
| Mạnh liên tiếp tối đa | <= 6 (sau đó xen cảnh tĩnh hoặc êm) |
| Đẩy, kéo máy | <= 9–11%/giây |
| Nghiêng máy | <= 1°/giây, không cú trên 5° |
| Dịch, lia khung | <= 8%/giây; đầu phim không quá 10% |
| Từ mỗi phút | ~290–305 |

## Cách áp dụng
1. Mỗi cảnh trong bảng cảnh có **mức chuyển động**: tĩnh, nhẹ, vừa, mạnh. Mặc định "nhẹ"; "mạnh" chỉ cho cao trào hoặc hài.
2. Giới hạn ngân sách camera: không quá 6 cảnh mạnh liền nhau.
3. Cảnh đêm và cảm xúc dùng chuẩn phụ (camera rất êm).
4. Tính chỉ số từ **dữ liệu camera trong Blender** (vị trí, góc, tiêu cự mỗi khung), không cần đo lại từ video; thêm vào bước tự chấm (mục "giống mẫu" và "nhịp").

## Định nghĩa 9 chỉ số và cách đo (BẮT BUỘC ghi đủ để đo lại giống nhau)
Phiên làm video đầu điền cho từng chỉ số: **công thức, ngưỡng, đơn vị, đo trên video hay trên dữ liệu camera, script nào, tham số nào**. Chưa điền thì mọi so sánh chỉ là tương đối.
| Chỉ số | Định nghĩa / công thức / ngưỡng | Cách đo (script, tham số) |
|---|---|---|
| Cắt mỗi phút | [điền] | [điền] |
| Cảnh trung vị | [điền] | [điền] |
| Cảnh gần đứng yên | [điền: ngưỡng chuyển động coi là đứng yên] | [điền] |
| Cảnh chuyển động mạnh | [điền: ngưỡng coi là mạnh] | [điền] |
| Cảnh mạnh liên tiếp nhiều nhất | [điền] | [điền] |
| Đẩy, kéo máy mỗi giây | [điền: % thay đổi kích thước hay khoảng cách mỗi giây?] | [điền] |
| Nghiêng máy mỗi giây | [điền: độ/giây của trục nào] | [điền] |
| Dịch khung mỗi giây | [điền: % khung mỗi giây] | [điền] |
| Từ mỗi phút | [điền: đếm theo từ hay âm tiết, có tính khoảng lặng không] | [điền] |

## Bảng số đo từng video (thêm một cột cho mỗi video đã đo)
| Chỉ số | Rô tới chơi (chuẩn chính) | Rô tới chơi (chuẩn phụ) | V01 bản đầu | V01 bản cuối | V02... |
|---|---|---|---|---|---|
| Cắt mỗi phút | 41 | 33 | 43 | [điền] | |
| Cảnh trung vị (s) | 1,47 | 1,70 | 1,46 | [điền] | |
| Cảnh gần đứng yên | 18% | 23% | 1% | [điền] | |
| Cảnh chuyển động mạnh | 49% | 7% | 60% | [điền] | |
| Mạnh liên tiếp nhiều nhất | 6 | 1 | 28 | [điền] | |
| Đẩy, kéo máy/giây | 9% | 11% | 20% | [điền] | |
| Nghiêng máy/giây | 0,9° | 0,3° | 2,1° | [điền] | |
| Dịch khung/giây | 8% | 1,5% | 10% | [điền] | |
| Từ mỗi phút | 303 | 303 | 273 | [điền] | |
