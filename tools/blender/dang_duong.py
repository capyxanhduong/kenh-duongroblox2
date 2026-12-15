"""Hằng số tỷ lệ Dương (khung rig chunky), thuần Python, dùng chung cho goc_pho_ro, check_safe_frame và các script dựng.

Nguồn: bài hiệu chuẩn 1:1 (khung mẫu 495, cậu bé đo bằng lưới): rộng thân / cao cả người 0,37 ở mẫu so với 0,317 ở rig cũ.
Chunky = nhân bề ngang X và Y của armature với KX, giữ Z nên Dương vẫn cao CAO_DUONG.
"""
RIG_CAO = 12.62        # chiều cao rig gốc (đơn vị rig, kể cả tóc)
CAO_DUONG = 1.75       # mét, kể cả tóc
KX = 1.17              # hệ số nhân bề ngang (X và Y)
TI_LE_MAT = 0.87       # độ cao mặt so với chiều cao cả người
ROUGH_NHUA = 0.40      # nhựa mịn, không bump
