"""Chuyển động nền cho mọi cảnh: cây và lá dừa lay, cờ bay, quạt và chong chóng quay, cửa trụ sở mở, cửa kính tủ mở,
lá bay trong gió (ngoài trời) và bụi lơ lửng (trong nhà) bám theo máy để cảnh tổng nào cũng có vật chuyển động không phải người.
Tất cả là hàm của thời gian t, không dùng keyframe.
"""
import math

from mathutils import Vector

import dien
import nen
import the_gioi as tg
from bpy_extras.object_utils import world_to_camera_view

LA = []
BUI = []


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def tao():
    LA.clear()
    BUI.clear()
    for i in range(22):
        o = nen.vat("la_bay", "cube", (0, 0, -50), (0.08, 0.08, 0.015), rgb=[(.85, .70, .20), (.50, .65, .20), (.75, .45, .15)][i % 3])
        o.hide_render = True
        LA.append(o)
    for i in range(26):
        o = nen.vat("bui_nen", "cube", (0, 0, -50), (0.014, 0.014, 0.014), rgb=(.92, .86, .70), emit=0.35)
        o.hide_render = True
        BUI.append(o)


def ap_cay(t):
    """Cây, lá dừa, cờ, quạt, cửa."""
    for i, o in enumerate(tg.CAY):
        if "_r0" not in o:
            o["_r0"] = tuple(o.rotation_euler)
        r0 = o["_r0"]
        ph = (i * 0.91) % 6.283
        o.rotation_euler = (r0[0] + 0.035 * math.sin(1.2 * t + ph), r0[1] + 0.035 * math.cos(1.0 * t + ph * 1.3), r0[2])
    for i, o in enumerate(tg.LA_DUA):
        if "_r0" not in o:
            o["_r0"] = tuple(o.rotation_euler)
        r0 = o["_r0"]
        ph = (i * 0.53) % 6.283
        o.rotation_euler = (r0[0] + 0.10 * math.sin(2.0 * t + ph), r0[1] + 0.06 * math.sin(1.4 * t + ph), r0[2] + 0.10 * math.cos(1.7 * t + ph))
    for piv, ph in tg.CO_CUNG:
        piv.rotation_euler = (0.10 * math.sin(5.0 * t + ph), 0.12 * math.sin(3.0 * t + ph), 0.35 * math.sin(3.5 * t + ph) + 0.2 * math.sin(0.7 * t))
    for hub, toc in tg.QUAT:
        hub.rotation_euler = (0, 0, toc * t)
    for i, kg in enumerate(tg.DONG_HO):        # kim giây đồng hồ (nhanh gấp 6 lần thật để thấy được trong cảnh ngắn)
        kg.rotation_euler = (0, -t * 0.628 + i, 0)
    d = tg.GIAY.get("cua")
    if d is not None:      # cửa trụ sở mở khi vào C11
        d.rotation_euler = (0, 0, 1.55 * smooth((t - dien.T("C11") - 0.10) / 0.8))
    k = tg.GIAY.get("kinh")
    if k is not None:      # kính tủ mở khi bảo vệ chạm khoá (C18)
        k.rotation_euler = (0, 0, 1.4 * smooth((t - dien.T("C18") - 0.35) / 0.7))


def ap_nen(t, cam, ngoai_troi, lens):
    """Lá bay (ngoài trời) hoặc bụi (trong nhà) đặt trong khung nhìn của máy."""
    q = cam.rotation_quaternion
    fwd = q @ Vector((0, 0, -1))
    up = q @ Vector((0, 1, 0))
    rt = q @ Vector((1, 0, 0))
    pos = Vector(cam.location)
    hd = 36.0 / lens
    wd = hd * 9 / 16
    for nhom, bat in ((LA, False), (BUI, False)):      # chủ sở hữu bỏ vụn lá bay và hạt bay; vật động là cây, lá dừa, cỏ, cờ, quạt, cửa
        for i, o in enumerate(nhom):
            o.hide_render = not bat
            if not bat:
                continue
            a = (i * 0.618) % 1
            b = (i * 0.382 + 0.2) % 1
            if nhom is LA:
                dd = 2.5 + 6.0 * ((i * 0.137) % 1)
                W, H = dd * wd, dd * hd
                vx = (0.25 + 0.5 * ((i * 0.29) % 1)) * W * 0.35
                vz = -(0.05 + 0.15 * ((i * 0.43) % 1)) * H * 0.5
            else:
                dd = 1.2 + 3.8 * ((i * 0.137) % 1)
                W, H = dd * wd, dd * hd
                vx = 0.03 * W * (1 if i % 2 else -1)
                vz = 0.04 * H
            x = ((a - 0.5) * W + vx * t)
            x = (x + 0.6 * W) % (1.2 * W) - 0.6 * W
            y = ((b - 0.5) * H + vz * t)
            y = (y + 0.6 * H) % (1.2 * H) - 0.6 * H
            o.location = pos + fwd * dd + rt * x + up * y
            o.rotation_euler = (t * 1.7 + i, t * 1.1 + i * 2, t * 0.9)


def ap(t, cam, ngoai_troi, lens):
    ap_cay(t)
    ap_nen(t, cam, ngoai_troi, lens)


def dem_trong_khung(sc, cam):
    """Số vật chuyển động (không phải người) đang nằm trong khung nhìn: lá/bụi hiện, tán cây, lá dừa, cờ, quạt."""
    n = 0
    dem = {"la": 0, "bui": 0, "cay": 0, "co": 0, "quat": 0}

    def trong(p):
        v = world_to_camera_view(sc, cam, p)
        return v.z > 0.3 and -0.05 <= v.x <= 1.05 and -0.05 <= v.y <= 1.05 and v.z < 80

    for o in LA:
        if not o.hide_render and trong(o.matrix_world.translation):
            dem["la"] += 1
    for o in BUI:
        if not o.hide_render and trong(o.matrix_world.translation):
            dem["bui"] += 1
    for o in tg.CAY + tg.LA_DUA:
        if trong(o.matrix_world.translation):
            dem["cay"] += 1
    for piv, _ in tg.CO_CUNG:
        if trong(piv.matrix_world.translation):
            dem["co"] += 1
    for hub, _ in tg.QUAT:
        if trong(hub.matrix_world.translation):
            dem["quat"] += 1
    return dem
