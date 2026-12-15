"""Bảng tạo hình chuẩn của Dương (để duyệt và để phiên sau đối chiếu).
blender -b --factory-startup --python-exit-code 1 -P tools/blender/bang_duong.py -- <ảnh ra .jpg> [R,G,B da thử]"""
import math
import os
import sys
import tempfile

import bpy
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import goc_pho_ro as pho
import lookdev_ro
import nen
from dien_xuat import dien

PI = math.pi
W, H = 540, 720
TOAN = ((0.0, -1.3, 1.25), (0.0, 3.0, 0.93), 70)     # máy: vị trí, điểm nhìn, tiêu cự
CAN = ((0.0, 1.25, 1.55), (0.0, 3.0, 1.47), 72)
# (mã ô, góc xoay thêm so với nhìn thẳng máy, cảm xúc, máy)
O = [
    ("thang", 0.0, "binh_thuong", TOAN), ("ba_tu", 0.72, "binh_thuong", TOAN),
    ("ngang", PI / 2, "binh_thuong", TOAN), ("lung", PI, "binh_thuong", TOAN),
    ("can_thuong", 0.0, "binh_thuong", CAN), ("can_ngac", 0.0, "ngac_nhien", CAN),
    ("can_tu_man", -0.45, "tu_man", CAN), ("can_nghi", 0.45, "nghi_ngo", CAN),
]


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    ra = os.path.abspath(a[0])
    if len(a) > 1:                          # thử màu da khác khi duyệt: R,G,B
        lookdev_ro.DA_MOI = tuple(int(v) for v in a[1].split(","))
    nen.khoi_tao()
    pho.anh_sang()
    pho.khoi((0, 6, -0.1), (40, 40, 0.2), "#8F8577", rough=0.8)
    arm = pho.goi_duong((0.0, 3.0, 0.0), PI, "duong_dung", 7, 1, 1.75, "thun_do_soc")
    tam = tempfile.mkdtemp()
    anh = []
    for ten, xoay, cx, (p, nhin, lens) in O:
        dien(arm, "duong", cx)
        arm.rotation_mode = "XYZ"
        arm.rotation_euler = (0, 0, PI + xoay)
        pho.quay_cac_goc([(ten, p, nhin, lens, (0.0, 3.0, 1.4), 16.0)], tam, (W, H), 32)
        im = bpy.data.images.load(os.path.join(tam, ten + ".png"))
        a = np.empty(W * H * 4, np.float32)
        im.pixels.foreach_get(a)
        anh.append(a.reshape(H, W, 4))
    # ghép 4 cột x 2 hàng (mảng điểm ảnh của Blender tính từ dưới lên)
    to = np.vstack([np.hstack(anh[4:]), np.hstack(anh[:4])])
    out = bpy.data.images.new("bang", W * 4, H * 2, alpha=True)
    out.pixels.foreach_set(to.ravel())
    os.makedirs(os.path.dirname(ra), exist_ok=True)
    out.filepath_raw = ra
    out.file_format = "JPEG"
    out.save()
    print("XONG", ra)


main()
