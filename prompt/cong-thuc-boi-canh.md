# Công thức dựng BỐI CẢNH (bản đồ riêng cho từng kịch bản)

Mỗi kịch bản cần một bối cảnh (map) riêng, nên không dùng lại nguyên map cũ. Cái dùng lại được là **công thức và mô-đun**: nhờ đó dựng map mới nhanh và ổn định. Phiên làm video đầu điền các ô [điền]; mỗi video sau bổ sung.

## 1. Quy trình dựng một map mới (từ kịch bản)
1. Đọc kịch bản, liệt kê **mọi địa điểm** (đường làng, nhà trong ngoài, sân trường, quán...), cảnh ngày hay đêm, có mưa không.
2. Mỗi địa điểm chọn **mô-đun nền** (xem mục 2), rồi thêm **đạo cụ riêng** của kịch bản.
3. Dựng "cảnh chuẩn" cho mỗi địa điểm (một khung đẹp, khoá ánh sáng), duyệt, rồi mới làm các góc máy khác.
4. Kiểm vật chắn camera, khung đen, lặp góc bằng ảnh ghép.
5. Ghi **thời gian dựng** từng map vào bảng dưới để theo dõi tiến bộ.

## 2. Mô-đun dùng lại được (kho các khối dựng sẵn)
| Mô-đun | Gồm gì | Tham số chỉnh | Tệp/script tạo | Trạng thái |
|---|---|---|---|---|
| Đường làng + dừa + kênh | đường bê tông, hàng dừa, kênh nước, lan can, cột điện, dây | độ dài, số cây, độ cong | [điền] | [điền] |
| Nhà gỗ (ngoài) | tường, mái ngói/tôn, cửa, hiên | kích thước, màu | [điền] | [điền] |
| Nhà gỗ (trong) | giường, bàn, cửa sổ, đèn, sàn gạch | bố trí, ánh sáng | [điền] | [điền] |
| Sân trường | cổng, cờ, cây phượng, sân gạch | số cây, người | [điền] | [điền] |
| Quán/xe hàng | xe, biển hiệu, bàn ghế | biển chữ | [điền] | [điền] |
| Cỏ, hoa, lá, đá nhỏ (rải) | instancing, mật độ | mật độ, màu | [điền] | [điền] |
| Mưa và mây cảm xúc | hạt mưa, mây theo mức lo | mật độ, màu mây | [điền] | [điền] |
| Bầu trời ngày/đêm | HDRI, sao, trăng | giờ trong ngày | [điền] | [điền] |

## 3. Mật độ và kích thước mặc định (ghi số thật)
- Mỗi cảnh tối thiểu: số vật liệu có texture [điền], số đạo cụ phụ [điền], tiền/trung/hậu cảnh [điền].
- Mật độ cỏ/hoa mỗi m2 [điền]; số cây dừa mỗi đoạn đường [điền]; số nguồn sáng tối đa mỗi cảnh [điền].
- Kích thước tham chiếu (mét): nhân vật [điền], cửa [điền], nhà [điền], đường [điền].

## 4. Bảng thời gian dựng (để theo dõi tiến bộ)
| Video | Map/địa điểm | Giờ dựng | Số mô-đun dùng lại | Lỗi chính | Ghi chú |
|---|---|---|---|---|---|
| V01 | [điền] | [điền] | [điền] | [điền] | |

## 5. Quy tắc
- Mỗi map mới ưu tiên **ghép từ mô-đun**; chỉ dựng mới phần chưa có, rồi **thêm phần mới đó vào kho mô-đun**.
- Ghi prompt/chỉ đạo thật đã dùng cho từng map vào `the-gioi.md`.
- Lỗi và cách sửa vào `kinh-nghiem/README.md`.
