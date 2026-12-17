"""Chép nhân vật phụ từ kho duongroblox vào repo cho gọn: thu ảnh in còn một nửa, lưu .blend nén.
blender -b --disable-autoexec <nguồn.blend> -P chep_nhan_vat.py -- <ra.blend>"""
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
ra = a[0]
if len(a) > 1:          # đổi màu mũ lưỡi trai (vật liệu mu_vai), mã hex không có dấu #
    c = [int(a[1][i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    bpy.data.materials["mu_vai"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
for im in bpy.data.images:
    w, h = im.size
    if w > 800 or h > 800:
        im.scale(max(1, w // 2), max(1, h // 2))
        im.pack()
bpy.ops.wm.save_as_mainfile(filepath=ra, compress=True, copy=True)
print("CHEP", ra, "collections=", [c.name for c in bpy.data.collections], "actions=", [a.name for a in bpy.data.actions])
