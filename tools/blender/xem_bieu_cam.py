"""Chụp bảng diễn xuất: Dương lần lượt đóng từng cảm xúc giữa phố.
blender -b -P xem_bieu_cam.py -- <thư mục ra> [360x480] [16] [danh sách cảm xúc]"""
import math
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import goc_pho_ro as pho
import nen
from dien_xuat import dien, CAM_XUC

a = sys.argv[sys.argv.index("--") + 1:]
ra = a[0]
res = [int(v) for v in (a[1] if len(a) > 1 else "360x480").split("x")]
mau = int(a[2]) if len(a) > 2 else 16
ds = a[3].split(",") if len(a) > 3 else list(CAM_XUC)

pho.dung()
pho.anh_sang()
arm = pho.goi_duong((0.0, 3.0, 0.0), math.pi * 1.05, "duong_dung", 1, 0, 1.75, "dong_phuc_doi")
for i, ten in enumerate(ds):
    dien(arm, "duong", ten)
    nen.SC.frame_set(1)
    pho.quay_cac_goc([("%02d_%s" % (i, ten), (0.22, 0.05, 1.58), (0.0, 3.0, 1.40), 52, (0.0, 2.9, 1.55), 1.8)], ra, res, mau)
