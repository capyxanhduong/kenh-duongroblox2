"""Mặc cho Dương một bộ trong tủ đồ, chọn ngẫu nhiên theo tên kịch bản (cùng tên -> cùng bộ).

Trong script dựng video:   from doi_trang_phuc import mac;  mac("tap-01-ten-kich-ban")
Dòng lệnh:  blender -b assets/duong_rig.blend -P assets/doi_trang_phuc.py -- <tên kịch bản> <file ra .blend> [mã bộ]
"""
import hashlib
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "trang_phuc")


def chon(ten_kich_ban):
    codes = sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)))
    return codes[int(hashlib.sha256(ten_kich_ban.encode("utf-8")).hexdigest(), 16) % len(codes)]


def mac(ten_kich_ban, ma=None):
    """đổi ảnh in của thân, tay, chân; trả về mã bộ đã mặc"""
    ma = ma or chon(ten_kich_ban)
    folder = os.path.join(ROOT, ma)
    for name in os.listdir(folder):
        m = bpy.data.materials.get("in_" + os.path.splitext(name)[0])
        if not m:
            continue
        img = bpy.data.images.load(os.path.join(folder, name))
        img.pack()
        m.node_tree.nodes["anh"].image = img
    # mặt trên/dưới của thân, tay, chân là màu trơn -> tô theo bộ mới
    for ten_mau, anh, y in (("mau_3_138_31", "than_ben.png", 0.9), ("mau_14_14_16", "chan_sau.png", 0.9)):
        m = bpy.data.materials.get(ten_mau)
        if not m:
            continue
        im = bpy.data.images.load(os.path.join(folder, anh))
        w, h = im.size
        i = (int(h * y) * w + w // 2) * 4
        rgb = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in im.pixels[i:i + 3]]
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
        bpy.data.images.remove(im)
    bpy.data.objects["Duong"]["trang_phuc"] = ma
    return ma


if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    code = mac(a[0], a[2] if len(a) > 2 else None)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]))
    print("TRANG PHUC", code)
