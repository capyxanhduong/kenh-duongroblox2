"""Góc phố mẫu chuẩn Rô (prompt/the-gioi.md) với Dương tóc đỏ lấy từ rig (prompt/nhan-vat.md mục 0).
Khối nhựa sạch, chi tiết bằng hình học: bó vỉa, cửa sổ khung thụt sâu, mái hiên sọc, cột điện dây võng, mây khối, núi bo ba lớp.
Không dùng ảnh vật liệu PBR.
blender -b -P goc_pho_ro.py -- <thư mục ra> [540x960] [16] [góc, vd 1,2]"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
DUONG = os.path.join(D, "tai-nguyen", "duong")
sys.path.insert(0, D)
sys.path.insert(0, DUONG)
import dang_duong
import lookdev_ro
import nen
from nen import vat, thanh, chu

BAT_DOF = os.environ.get("BAT_DOF") == "1"   # DOF mặc định TẮT (khoá cứng Tầng 1: hậu cảnh nét sạch)

rnd = random.Random(11)


def hx(s):
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


# màu có thể ghi đè theo tập (mặc định giữ nguyên như cũ)
MAU_KINH, PHAT_KINH, MAU_VET_KINH = "#3F8FC4", 0.0, "#A9DEF7"
MAU_NGOI = ("#A9604E", "#965242")
MAU_VIEN_BIEN = "#F7E7B0"


def khoi(loc, size, mau, rot=(0, 0, 0), kind="cube", rough=0.52, emit=0.0):
    return vat("k", kind, loc, size, rot, rgb=hx(mau), rough=rough, emit=emit)


_BO = {}


def bo_tron(loc, size, mau, r=0.3, emit=0.0, rot=(0, 0, 0), rough=0.8):
    """Hộp bo tròn mạnh (mây, tán cây, bụi)."""
    key = (tuple(round(v, 2) for v in size), round(r, 2))
    if key not in _BO:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r, 0.48 * min(size)), segments=4, profile=0.5, affect="EDGES", clamp_overlap=True)
        for f in bm.faces:
            f.smooth = True
        m = bpy.data.meshes.new("bo")
        bm.to_mesh(m)
        bm.free()
        m.materials.append(None)
        _BO[key] = m
    o = bpy.data.objects.new("bo", _BO[key])
    nen.SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    s = o.material_slots[0]
    s.link = "OBJECT"
    s.material = nen.mat(hx(mau), rough, emit, 1.0)
    return o


# ------------------------------------------------------------ mặt tiền (mặt phẳng x = xf, quay ra đường theo hướng n = +1 / -1)
def cua_so(xf, n, y, z, rong=0.9, cao=1.05, khung="#F4EFE4"):
    """Cửa sổ thụt sâu: khung dày nhô 0,18 m quanh ô kính nằm sát tường, đố chia ô, bậu nhô, vệt sáng chéo."""
    khoi((xf + n * 0.015, y, z), (0.03, rong, cao), MAU_KINH, rough=0.18, emit=PHAT_KINH)
    for dz in (-cao / 2 - 0.06, cao / 2 + 0.06):
        khoi((xf + n * 0.09, y, z + dz), (0.18, rong + 0.26, 0.13), khung)
    for dy in (-rong / 2 - 0.065, rong / 2 + 0.065):
        khoi((xf + n * 0.09, y + dy, z), (0.18, 0.13, cao), khung)
    khoi((xf + n * 0.05, y, z), (0.05, 0.07, cao), khung)
    khoi((xf + n * 0.05, y, z + cao * 0.16), (0.05, rong, 0.07), khung)
    khoi((xf + n * 0.034, y - rong * 0.2, z - cao * 0.14), (0.006, 0.08, cao * 0.5), MAU_VET_KINH, (0.62, 0, 0))
    khoi((xf + n * 0.034, y - rong * 0.07, z - cao * 0.20), (0.006, 0.04, cao * 0.34), MAU_VET_KINH, (0.62, 0, 0))
    khoi((xf + n * 0.16, y, z - cao / 2 - 0.17), (0.32, rong + 0.42, 0.10), "#E6D8B8")


def cua_di(xf, n, y, mau, khung="#F4EFE4"):
    khoi((xf + n * 0.015, y, 1.12), (0.03, 1.02, 2.2), "#2A1B12")
    for i in range(5):
        khoi((xf + n * 0.05, y - 0.40 + i * 0.20, 1.10), (0.05, 0.185, 2.12), mau)
    for z in (0.45, 1.75):
        khoi((xf + n * 0.085, y, z), (0.03, 0.96, 0.10), "#5A3720")
    khoi((xf + n * 0.11, y + 0.30, 1.08), (0.07, 0.09, 0.09), "#F2C23A", rough=0.3)
    for dy in (-0.60, 0.60):
        khoi((xf + n * 0.11, y + dy, 1.18), (0.22, 0.15, 2.36), khung)
    khoi((xf + n * 0.12, y, 2.40), (0.26, 1.40, 0.17), khung)
    khoi((xf + n * 0.30, y, 0.06 + 0.14), (0.42, 1.5, 0.12), "#CFC4AA")


def mai_hien(xf, n, y, rong, z, mau1, mau2="#FBF6EA"):
    so = max(4, int(rong / 0.26))
    b = rong / so
    for i in range(so):
        yy = y - rong / 2 + b * (i + 0.5)
        m = mau1 if i % 2 == 0 else mau2
        khoi((xf + n * 0.50, yy, z), (1.05, b, 0.08), m, (0, n * 0.38, 0))
        khoi((xf + n * 0.99, yy, z - 0.29), (0.07, b, 0.17), m)
        khoi((xf + n * 0.99, yy, z - 0.40), (0.07, b * 0.58, 0.09), m)
    for dy in (-rong / 2 + 0.06, rong / 2 - 0.06):
        thanh("do_hien", (xf, y + dy, z - 0.55), (xf + n * 0.85, y + dy, z - 0.18), 0.05, hx("#3A4048"))


def bien(xf, n, y, z, chu_, nen_mau, rong=1.8):
    khoi((xf + n * 0.12, y, z), (0.12, rong + 0.14, 0.62), MAU_VIEN_BIEN)
    khoi((xf + n * 0.19, y, z), (0.05, rong, 0.48), nen_mau)
    chu(chu_, (xf + n * 0.225, y, z), (math.pi / 2, 0, n * math.pi / 2), 0.29, (1.0, 0.98, 0.90), extrude=0.012)


def lan_can(xf, n, y, rong, z, mau):
    khoi((xf + n * 0.42, y, z), (0.86, rong, 0.12), "#E9DCC0")
    so = int(rong / 0.19)
    for i in range(so + 1):
        khoi((xf + n * 0.80, y - rong / 2 + 0.05 + i * (rong - 0.1) / so, z + 0.40), (0.07, 0.07, 0.70), mau)
    khoi((xf + n * 0.80, y, z + 0.78), (0.13, rong, 0.10), mau)
    for dy in (-rong / 2 + 0.15, rong / 2 - 0.15):
        thanh("do_bc", (xf, y + dy, z - 0.45), (xf + n * 0.55, y + dy, z - 0.05), 0.08, hx(mau))


def tuong_gach(xf, n, y0, y1, z0, z1, mau_vien):
    """Viên gạch nổi rải trên mặt tường (hoa văn bằng hình học)."""
    z = z0 + 0.10
    hang = 0
    while z < z1 - 0.08:
        y = y0 + 0.20 + (0.17 if hang % 2 else 0.0)
        while y < y1 - 0.18:
            if rnd.random() < 0.52:
                khoi((xf + n * 0.014, y, z), (0.028, 0.31, 0.13), rnd.choice(mau_vien))
            y += 0.345
        z += 0.165
        hang += 1


def tuong_van(xf, n, y0, y1, z0, z1, mau_van):
    z = z0 + 0.12
    i = 0
    while z < z1 - 0.05:
        khoi((xf + n * 0.022, (y0 + y1) / 2, z), (0.045, y1 - y0 - 0.06, 0.215), mau_van[i % len(mau_van)])
        z += 0.24
        i += 1


def mai_ngoi(xf, n, y0, y1, z, mau=None):
    """Mái dốc đưa ra đường, hàng ngói là gờ nổi."""
    mau = mau or MAU_NGOI
    cy, ly = (y0 + y1) / 2, y1 - y0 + 0.35
    for k in range(6):
        khoi((xf + n * (0.62 - k * 0.30), cy, z + 0.10 + k * 0.17), (0.42, ly, 0.15), mau[k % 2])
        for i in range(int(ly / 0.34)):
            khoi((xf + n * (0.79 - k * 0.30), cy - ly / 2 + 0.2 + i * 0.34, z + 0.14 + k * 0.17), (0.12, 0.24, 0.13), mau[(k + 1) % 2])
    khoi((xf + n * 0.80, cy, z + 0.01), (0.12, ly + 0.05, 0.14), "#F4EFE4")


def nha(n, xf, y0, y1, tang, mau, kieu="phang", phu=(), cua="#2E7D8C", hien=None, ten=None, mai=False):
    """n = hướng mặt tiền (+1: nhà bên trái quay sang phải)."""
    cy, ly = (y0 + y1) / 2, y1 - y0
    cao = 0.15 + 2.85 * tang
    khoi((xf - n * 1.7, cy, cao / 2), (3.4, ly - 0.04, cao), mau)
    khoi((xf + n * 0.03, cy, 0.32), (0.10, ly, 0.50), "#7E746A")
    if kieu == "gach":
        tuong_gach(xf, n, y0, y1, 0.6, cao, phu)
    if kieu == "van":
        tuong_van(xf, n, y0, y1, 0.6, cao, phu)
    for dy in (y0 + 0.07, y1 - 0.07):
        khoi((xf + n * 0.07, dy, cao / 2), (0.16, 0.16, cao), "#F4EFE4")
    yd = cy - ly * 0.22
    cua_di(xf, n, yd, cua)
    cua_so(xf, n, cy + ly * 0.22, 1.55, min(1.35, ly * 0.32), 1.15)
    if hien:
        mai_hien(xf, n, cy, ly - 0.35, 2.70, hien)
    if ten:
        bien(xf, n, cy, 3.18, ten[0], ten[1], min(2.2, ly - 1.0))
    for t in range(1, tang):
        z = 0.15 + 2.85 * t
        khoi((xf + n * 0.10, cy, z), (0.24, ly + 0.04, 0.17), "#F4EFE4")
        so = 2 if ly < 4.2 else 3
        for i in range(so):
            cua_so(xf, n, y0 + ly * (i + 0.5) / so, z + 1.62, 0.78, 1.15)
        if t == 1 and not ten:
            lan_can(xf, n, cy, ly - 0.5, z + 0.30, "#8A5530")
    if mai:
        mai_ngoi(xf, n, y0, y1, cao)
    else:
        khoi((xf + n * 0.14, cy, cao + 0.08), (0.34, ly + 0.10, 0.18), "#F4EFE4")
        khoi((xf + n * 0.04, cy, cao + 0.33), (0.18, ly, 0.34), mau)
        khoi((xf + n * 0.08, cy, cao + 0.54), (0.28, ly + 0.06, 0.10), "#F4EFE4")


# ------------------------------------------------------------ đường phố
def duong_pho():
    khoi((-0.1, 30, -0.30), (3.8, 90, 0.52), "#6E6F73", rough=0.75)
    for i in range(24):
        khoi((-0.1, -4 + i * 2.6, -0.035), (0.13, 1.3, 0.02), "#F7E9A8", rough=0.6)
    for i in range(7):          # vạch qua đường
        khoi((-1.62 + i * 0.51, 4.75, -0.033), (0.30, 1.35, 0.018), "#F6F1E4", rough=0.6)
    khoi((0.95, 6.4, -0.032), (0.78, 0.78, 0.02), "#565C66", kind="cyl")
    khoi((0.95, 6.4, -0.024), (0.58, 0.58, 0.015), "#7B828D", kind="cyl")
    for s, x0, rong in ((-1, -2.0, 1.75), (1, 1.8, 1.75)):
        khoi((x0 + s * (rong / 2 + 0.12), 30, -0.20), (rong + 0.2, 90, 0.52), "#8F8470", rough=0.7)
        y = -6.0
        while y < 40:       # gạch lát vỉa hè chia ô bằng khe
            for k in range(3):
                khoi((x0 + s * (0.24 + (k + 0.5) * 0.57), y, 0.085), (0.545, 0.545, 0.07), rnd.choice(["#DCCCAA", "#D3C19C", "#E4D6B6"]), rough=0.7)
            y += 0.57
        y, i = -6.0, 0
        while y < 40:       # bó vỉa: viên rời, khúc gần xen đỏ trắng
            mau = ("#E8503A" if i % 2 else "#F6F1E4") if 6.0 < y < 12.0 else "#EDE5D0"
            khoi((x0 + s * 0.09, y, 0.075), (0.22, 0.56, 0.22), mau, rough=0.65)
            y += 0.59
            i += 1
    khoi((-24, 30, -0.45), (36, 90, 0.5), "#86A66A", rough=0.9)
    khoi((24, 30, -0.45), (35, 90, 0.5), "#86A66A", rough=0.9)
    khoi((0, 90, -0.45), (180, 40, 0.5), "#7D9C62", rough=0.9)


def cot_dien(x, y, cao=6.4):
    khoi((x, y, cao / 2), (0.22, 0.22, cao), "#B9BDC2", kind="cyl", rough=0.7)
    khoi((x, y, 0.35), (0.30, 0.30, 0.45), "#F2C23A", kind="cyl")
    for z, w in ((cao - 0.18, 1.1), (cao - 0.62, 0.8)):
        khoi((x, y, z), (w, 0.11, 0.11), "#6B4A30")
        for dx in (-w / 2 + 0.08, w / 2 - 0.08):
            khoi((x + dx, y, z + 0.12), (0.10, 0.10, 0.15), "#F4F1E8", kind="cyl", rough=0.3)
    khoi((x + 0.17, y, 2.5), (0.18, 0.34, 0.48), "#E7E9EC")
    khoi((x + 0.27, y, 2.56), (0.02, 0.20, 0.16), "#3F8FC4", rough=0.2)


def day_dien(a, b, vong=0.38, doan=12):
    pts = []
    for i in range(doan + 1):
        u = i / doan
        p = Vector(a).lerp(Vector(b), u)
        p.z -= vong * 4 * u * (1 - u)
        pts.append(p)
    for p, q in zip(pts, pts[1:]):
        thanh("day", tuple(p), tuple(q), 0.022, hx("#202429"))


def cay(x, y, to=1.0):
    khoi((x, y, 0.9 * to), (0.30 * to, 0.30 * to, 1.8 * to), "#8A5530")
    mau = ["#3FA62E", "#57BF35", "#2F8F25", "#74CF3E"]
    bo_tron((x, y, 2.35 * to), (1.7 * to, 1.7 * to, 1.35 * to), mau[0], 0.5 * to)
    for k in range(6):
        a = k * 1.05
        bo_tron((x + 0.72 * to * math.cos(a), y + 0.72 * to * math.sin(a), (2.15 + (k % 3) * 0.33) * to), (0.95 * to, 0.95 * to, 0.85 * to), mau[1 + k % 3], 0.34 * to)
    bo_tron((x + 0.1, y, 3.15 * to), (1.05 * to, 1.05 * to, 0.8 * to), mau[3], 0.34 * to)


def chau_cay(x, y, hoa="#F2557A", to=1.0):
    khoi((x, y, 0.12 + 0.19 * to), (0.38 * to, 0.38 * to, 0.38 * to), "#C9603A")
    khoi((x, y, 0.12 + 0.39 * to), (0.45 * to, 0.45 * to, 0.07 * to), "#DB7448")
    for dx, dy, dz, s in ((0, 0, .60, .38), (-.14, .05, .52, .26), (.15, -.04, .54, .27), (.03, .1, .76, .24)):
        bo_tron((x + dx * to, y + dy * to, 0.12 + dz * to), (s * to, s * to, s * to), "#3FA62E", s * to * 0.35)
    for dx, dy, dz in ((-.12, -.14, .72), (.16, -.1, .66), (.02, -.12, .88)):
        bo_tron((x + dx * to, y + dy * to, 0.12 + dz * to), (.11 * to, .11 * to, .11 * to), hoa, .05 * to)


def thung_go(x, y, to=1.0, xoay=0.0):
    khoi((x, y, 0.12 + 0.27 * to), (0.54 * to, 0.54 * to, 0.54 * to), "#C98A45", (0, 0, xoay))
    for z in (0.06, 0.48):
        khoi((x, y, 0.12 + z * to), (0.58 * to, 0.58 * to, 0.08 * to), "#8A5530", (0, 0, xoay))


def sap_trai_cay(x, y):
    khoi((x, y, 0.62), (0.85, 1.5, 0.12), "#C98A45")
    for dx in (-0.35, 0.35):
        for dy in (-0.65, 0.65):
            khoi((x + dx, y + dy, 0.36), (0.09, 0.09, 0.50), "#8A5530")
    for i in range(36):
        px, py = x - 0.28 + (i % 4) * 0.19, y - 0.62 + (i // 4) * 0.155
        bo_tron((px, py, 0.76), (0.15, 0.14, 0.14), ["#F2961B", "#E8412F", "#9CC62E"][(i // 12) % 3], 0.06, rough=0.45)
    khoi((x, y, 1.45), (0.07, 0.07, 1.65), "#D9D9D9")
    for i in range(8):
        a = i * math.pi / 4
        khoi((x + 0.48 * math.cos(a), y + 0.48 * math.sin(a), 2.22), (0.98, 0.76, 0.07), "#E8412F" if i % 2 else "#FBF6EA", (0, 0.20, a))


def may(x, y, z, to):
    """Mây khối trắng: hộp bo tròn ghép lại, đáy phẳng."""
    for dx, w, h in ((-5.2, 5.0, 2.6), (-1.6, 6.2, 4.6), (3.0, 5.6, 3.7), (6.8, 4.2, 2.2), (0.4, 11.5, 1.7)):
        bo_tron((x + dx * to, y + rnd.uniform(-1, 1), z + h * to / 2), (w * to, 3.2 * to, h * to), "#FFFFFF", 1.4 * to, emit=0.62)


LA_DIU = ["#6E9160", "#7FA26C", "#5F8255", "#8FAE7A"]
TUONG_XA = ["#E8DEC8", "#D8C6A6", "#C3CBBE", "#D3BCAE", "#BCC6CD", "#E2D6BE"]
MAI_XA = ["#9C6453", "#7F6A62", "#6F7F88"]


def cay_diu(x, y, to=1.0):
    khoi((x, y, 0.9 * to), (0.30 * to, 0.30 * to, 1.8 * to), "#7C6049", rough=0.8)
    bo_tron((x, y, 2.35 * to), (1.7 * to, 1.7 * to, 1.35 * to), LA_DIU[0], 0.5 * to)
    for k in range(6):
        a = k * 1.05 + x
        bo_tron((x + 0.72 * to * math.cos(a), y + 0.72 * to * math.sin(a), (2.15 + (k % 3) * 0.33) * to),
                (0.95 * to, 0.95 * to, 0.85 * to), LA_DIU[1 + k % 3], 0.34 * to)
    bo_tron((x + 0.1, y, 3.15 * to), (1.05 * to, 1.05 * to, 0.8 * to), LA_DIU[3], 0.34 * to)


def cuoi_pho():
    """Cuối phố khép bằng hai lớp nhà dịu màu xen cụm cây (không dùng đồi xanh)."""
    for hang, (y, n, buoc, cao0, cao1) in enumerate(((33.0, 9, 4.3, 3.2, 5.6), (45.0, 13, 4.6, 5.0, 8.4), (62.0, 15, 5.6, 7.0, 11.0))):
        for i in range(n):
            x = (i - n // 2) * buoc + rnd.uniform(-0.6, 0.6)
            if hang == 0 and abs(x) < 2.4:
                continue
            h = rnd.uniform(cao0, cao1)
            w = buoc * rnd.uniform(0.72, 0.92)
            yy = y + rnd.uniform(-1.5, 1.5)
            khoi((x, yy, h / 2), (w, 3.2, h), TUONG_XA[(i + hang * 2) % 6], rough=0.75)
            khoi((x, yy, h + 0.14), (w + 0.3, 3.5, 0.28), "#EFE8D8", rough=0.75)
            for k in range(3):
                khoi((x, yy, h + 0.42 + k * 0.28), (w - 0.15 - k * 0.8, 3.2 - k * 0.8, 0.28), MAI_XA[(i + hang) % 3], rough=0.7)
            z = 1.4
            while z < h - 0.7:
                for j in (-1, 1):
                    khoi((x + j * w * 0.23, yy - 1.63, z), (0.78, 0.08, 1.0), "#F1EBDD", rough=0.7)
                    khoi((x + j * w * 0.23, yy - 1.68, z), (0.58, 0.05, 0.80), "#6D8DA0", rough=0.25)
                z += 1.75
    for x, y, to in ((-1.6, 31.0, 1.15), (1.9, 36.0, 1.35), (-0.4, 39.5, 1.6), (-4.2, 29.0, 1.0), (4.4, 29.5, 1.1),
                     (-9.0, 39.0, 1.7), (9.6, 38.0, 1.6), (-14.0, 52.0, 2.2), (0.8, 53.0, 2.4), (13.5, 54.0, 2.1)):
        cay_diu(x, y, to)
    for i in range(24):
        bo_tron(((i - 12) * 6.0 + rnd.uniform(-2, 2), 75 + rnd.uniform(-3, 3), rnd.uniform(1.5, 3.5)), (8.0, 5.0, 7.0), LA_DIU[i % 4], 2.4)


def dung():
    nen.khoi_tao()
    duong_pho()
    gach = ["#A87258", "#B98468", "#98644D"]
    van = ["#A4835F", "#967553", "#B0906C"]
    # bên trái (quay sang phải): tường kem ngà, mái/cửa dịu để nhân vật nổi
    nha(1, -3.75, 0.2, 4.3, 2, "#E9DCBC", hien=None, cua="#55787C", mai=True)
    nha(1, -3.95, 4.35, 9.0, 2, "#AA7A62", "gach", gach, cua="#566C86", hien="#6C8CA0", ten=("BÁNH MÌ", "#9E4A3C"))
    nha(1, -3.75, 9.05, 13.0, 3, "#A9BDB2", cua="#80594C", mai=True)
    nha(1, -3.95, 13.05, 17.6, 2, "#9C7C5A", "van", van, cua="#55787C", hien="#B0685A", ten=("TẠP HOÁ", "#47657F"))
    nha(1, -3.75, 17.65, 21.5, 2, "#D8B9AE", cua="#566C86", mai=True)
    nha(1, -3.85, 21.55, 26.0, 3, "#EEE4CC", cua="#80594C", hien="#6E8C74")
    # bên phải (quay sang trái)
    nha(-1, 3.80, 0.4, 5.1, 2, "#E4CFA6", cua="#566C86", hien="#B0685A", mai=True)
    nha(-1, 3.60, 5.2, 9.6, 1, "#B4C4CC", cua="#95584A", hien="#C09A66", ten=("SỬA XE", "#4F7358"), mai=True)
    nha(-1, 3.80, 9.7, 14.2, 2, "#AA7A62", "gach", gach, cua="#55787C", mai=False)
    nha(-1, 3.60, 14.3, 18.4, 2, "#EBDDB4", cua="#566C86", hien="#6C8CA0", ten=("NƯỚC MÍA", "#5C7C64"))
    nha(-1, 3.80, 18.5, 23.0, 3, "#9C7C5A", "van", van, mai=True)
    nha(-1, 3.65, 23.1, 27.5, 2, "#EFE9DA", cua="#80594C", mai=True)
    # cột điện và dây
    cot = [(-2.22, 3.9), (-2.22, 12.2), (-2.22, 20.6), (-2.22, 29.0)]
    for x, y in cot:
        cot_dien(x, y)
    cot_dien(2.04, 7.6, 5.6)
    cot_dien(2.04, 16.0, 6.0)
    for (x0, y0), (x1, y1) in zip([(-2.22, -4.0)] + cot, cot):
        for dx, z in ((-0.47, 6.34), (0.47, 6.34), (0.32, 5.9)):
            day_dien((x0 + dx, y0, z), (x1 + dx, y1, z), 0.30)
    day_dien((-1.75, 12.2, 6.34), (2.04, 16.0, 5.9), 0.35)
    day_dien((-1.75, 3.9, 6.34), (2.04, 7.6, 5.45), 0.28)
    day_dien((2.04, 7.6, 5.5), (2.04, 16.0, 5.9), 0.4)
    day_dien((2.04, 7.6, 5.0), (3.6, 3.0, 5.6), 0.2)
    # đồ vật sinh hoạt
    sap_trai_cay(-3.0, 7.0)
    chau_cay(-3.45, 3.0, "#F7D32B", 1.05)
    chau_cay(-3.5, 10.2, "#F2557A")
    chau_cay(3.05, 5.0, "#F2557A", 1.1)
    chau_cay(-2.55, 15.4, "#FFFFFF")
    thung_go(3.0, 6.0, 1.0, 0.25)
    thung_go(3.05, 6.65, 0.8, -0.2)
    khoi((2.45, 11.2, 0.57), (0.55, 0.55, 0.9), "#3C9E5A", kind="cyl")
    khoi((2.45, 11.2, 1.07), (0.62, 0.62, 0.12), "#2E7D46", kind="cyl")
    xe = nen.Xe("xe", hx("#E8412F"))
    xe.hien(True)
    xe.dat((2.45, 8.7, 0.12), 0.05)
    # tiền cảnh sát mép khung
    chau_cay(-1.05 - 1.35, 1.55, "#F2557A", 1.35)
    thung_go(2.15, 3.3, 1.15, 0.4)
    chau_cay(2.20, 4.2, "#F7D32B", 1.0)
    sap_trai_cay(2.95, 10.1)
    cuoi_pho()
    for x, y, z, to in ((-26, 150, 34, 1.35), (20, 170, 52, 1.7), (-8, 150, 70, 1.0), (48, 160, 30, 1.1), (-60, 160, 62, 1.2)):
        may(x, y, z, to)


_RIG = {}                       # mẫu rig Dương (ẩn) để nhân bản; mọi nhân vật đều là bản sao của mẫu này
_BAN = {"n": 0}


def _mau_rig(trang_phuc=None):
    """Nạp rig Dương MỘT lần (ẩn) làm mẫu: nhựa mịn Roughness 0,40, 24 mặt, 4 động tác. trang_phuc đổi bộ in sẵn của mẫu
    (ảnh hưởng mọi bản sao còn dùng hoa văn in; nhân vật có ao_mau/quan_mau thì không bị ảnh hưởng)."""
    if _RIG.get("ten", "") not in bpy.data.objects:
        _RIG.clear()
        with bpy.data.libraries.load(os.path.join(DUONG, "duong_rig.blend")) as (src, dst):
            dst.collections = ["Duong"]
            dst.actions = list(src.actions)          # duong_dung, duong_di_bo, duong_chi_tay, duong_chay
        col = dst.collections[0]
        nen.SC.collection.children.link(col)
        import doi_trang_phuc
        doi_trang_phuc.mac("", trang_phuc or "thun_do_soc")
        arm = bpy.data.objects["Duong"]
        lookdev_ro.min_nhua([arm])
        for o in [x for x in col.all_objects if x is not None]:
            o.hide_render = o.hide_viewport = True
        _RIG.update(ten=arm.name, acts={a.name: a for a in dst.actions}, trang_phuc=trang_phuc or "thun_do_soc")
    elif trang_phuc and trang_phuc != _RIG["trang_phuc"]:
        import doi_trang_phuc
        doi_trang_phuc.mac("", trang_phuc)
        _RIG["trang_phuc"] = trang_phuc
    return bpy.data.objects[_RIG["ten"]]


def _nhan_ban(goc, ten):
    """Bản sao độc lập của rig mẫu: mặt, tóc có vật liệu riêng (đổi biểu cảm, màu tóc không ảnh hưởng người khác)."""
    col = bpy.data.collections.new(ten)
    nen.SC.collection.children.link(col)
    moi = goc.copy()
    moi.name = ten
    col.objects.link(moi)
    moi.animation_data_clear()
    moi.hide_render = moi.hide_viewport = False
    for o in lookdev_ro.luoi_cua(goc):
        n = o.copy()
        if o.name.startswith(("dau_duong", "toc_duong", "mu_toc", "toc_khoi")):
            n.data = o.data.copy()
            for i, m in enumerate(list(n.data.materials)):
                if m:
                    n.data.materials[i] = m.copy()
            for sl in n.material_slots:
                if sl.link == "OBJECT" and sl.material:
                    sl.material = sl.material.copy()
        n.hide_render = n.hide_viewport = False
        col.objects.link(n)
        n.parent = moi
        n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for md in n.modifiers:
            if md.type == "ARMATURE":
                md.object = moi
    return moi


def goi_nguoi(vi_tri, huong, dong_tac="duong_dung", khung=7, bieu_cam=1, cao=1.70, *, ten="nguoi", la_duong=False,
              trang_phuc=None, kieu_toc="ngan", mau_toc=None, ao_mau=None, tay_mau=None, quan_mau=None, giay_mau=None,
              giay_kieu="giay", phu_kien=(), kx=dang_duong.KX, hoa=None, bang_hoa=None):
    """HÀM CHUNG gộp MỘT nhân vật bất kỳ (Dương hay nhân vật phụ) trên cùng khung rig chunky + nhựa mịn + hệ 24 mặt 2D.
    Chiều cao đúng `cao` m, bề ngang x kx, đặt tại vi_tri (mét), huong = góc quay quanh Z (0 = nhìn về +Y).
    dong_tac: duong_dung | duong_di_bo | duong_chi_tay | duong_chay. Mặt và biểu cảm: dien_xuat.dien(arm, mã_mặt, ...).
    Mọi tập dựng MỚI trang phục, kiểu tóc, giày kín, màu sắc cho từng vai (tham số của duong_tuy_bien.ap_dung);
    CẤM đưa dàn nhân vật Tập 1 sang tập khác. la_duong=True chỉ cho Dương (nam trẻ tóc đỏ)."""
    goc = _mau_rig(trang_phuc)
    _BAN["n"] += 1
    arm = _nhan_ban(goc, "%s_%02d" % (ten, _BAN["n"]))
    s = cao / dang_duong.RIG_CAO
    arm.scale = (s * kx, s * kx, s)
    arm.location = vi_tri
    arm.rotation_mode = "XYZ"
    arm.rotation_euler = (0, 0, huong)
    act = _RIG["acts"][dong_tac]
    arm.animation_data_create()
    arm.animation_data.action = act
    arm.animation_data.action_slot = act.slots[0]
    arm["bieu_cam"] = bieu_cam
    arm.update_tag()
    nen.SC.frame_set(khung)
    lookdev_ro.min_nhua([arm])
    import duong_tuy_bien
    duong_tuy_bien.ap_dung(arm, kieu_toc, mau_toc, ao_mau, quan_mau, giay_mau, phu_kien,
                           tay_mau=tay_mau, giay_kieu=giay_kieu, la_duong=la_duong, hoa=hoa, bang_hoa=bang_hoa)
    return arm


def goi_duong(vi_tri, huong, dong_tac="duong_di_bo", khung=7, bieu_cam=1, cao=dang_duong.CAO_DUONG, trang_phuc="thun_do_soc",
              *, kieu_toc="rig", mau_toc=None, ao_mau=None, tay_mau=None, quan_mau=None, giay_mau=None, giay_kieu="giay",
              phu_kien=(), kx=dang_duong.KX, hoa=None, bang_hoa=None):
    """Dương = goi_nguoi(la_duong=True): nam trẻ tóc đỏ trên rig chunky, nhựa mịn, 24 mặt + 20 cảm xúc.
    Tuỳ biến theo bối cảnh (chuan-duong.md mục 2): trang_phuc (bộ in sẵn), kieu_toc, mau_toc (phải đỏ/đỏ cam), ao_mau, tay_mau,
    quan_mau, giay_mau, giay_kieu, phu_kien (xem duong_tuy_bien.py)."""
    return goi_nguoi(vi_tri, huong, dong_tac, khung, bieu_cam, cao, ten="Duong", la_duong=True, trang_phuc=trang_phuc,
                     kieu_toc=kieu_toc, mau_toc=mau_toc, ao_mau=ao_mau, tay_mau=tay_mau, quan_mau=quan_mau,
                     giay_mau=giay_mau, giay_kieu=giay_kieu, phu_kien=phu_kien, kx=kx, hoa=hoa, bang_hoa=bang_hoa)


# nhân vật phụ (cùng khung xương với Dương): mã, cao (m), vị trí, hướng (0 = nhìn +Y), động tác, biểu cảm
PHU = [
    ("me", 1.68, (-1.50, 4.9, 0.0), math.pi * 1.18, "duong_dung", 1),
    ("ba_tu", 1.62, (-2.15, 9.2, 0.12), math.pi * 1.30, "duong_dung", 1),
    ("nho_1", 1.22, (0.98, 5.3, 0.0), math.pi * 0.90, "duong_di_bo", 1),
    ("nho_2", 1.16, (1.36, 6.5, 0.0), math.pi * 0.86, "duong_di_bo", 1),
    ("tai_xe", 1.80, (0.70, 10.2, 0.0), math.pi * 1.03, "duong_di_bo", 0),
    ("thay", 1.82, (-1.30, 12.4, 0.0), 0.08, "duong_di_bo", 0),
]


def goi_phu(ma, cao, vi_tri, huong, dong_tac, bieu_cam):
    """ĐÃ KHOÁ (chủ sở hữu chốt 2026-12-16): dàn nhân vật làm sẵn của Tập 1 (Đội Ghi Nhớ Đường: áo công nhân, cà vạt đỏ, khăn
    quàng đỏ, dép xỏ ngón) KHÔNG được dùng cho tập khác. Dựng người mới bằng goi_nguoi (tuỳ biến trang phục, tóc, giày kín).
    Chỉ dựng lại cảnh Tập 1 cũ khi đặt biến môi trường CHO_PHEP_DAN_TAP1=1."""
    if os.environ.get("CHO_PHEP_DAN_TAP1") != "1":
        raise RuntimeError("goi_phu bị khoá: dùng goc_pho_ro.goi_nguoi (xem chuan-duong.md mục 2)")
    with bpy.data.libraries.load(os.path.join(D, "tai-nguyen", "nhan_vat", ma + ".blend")) as (src, dst):
        dst.collections = [ma]
        dst.actions = [dong_tac]
    col = dst.collections[0]
    nen.SC.collection.children.link(col)
    arm = next(o for o in col.all_objects if o.type == "ARMATURE")
    arm.location = (0, 0, 0)
    arm.rotation_mode = "XYZ"
    arm.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    dinh = max((o.matrix_world @ Vector(c)).z for o in col.all_objects if o.type == "MESH" for c in o.bound_box)
    k = cao / dinh
    arm.scale = tuple(v * k for v in arm.scale)
    arm.location = vi_tri
    arm.rotation_euler = (0, 0, huong)
    act = dst.actions[0]
    arm.animation_data_create()
    arm.animation_data.action = act
    arm.animation_data.action_slot = act.slots[0]
    arm["bieu_cam"] = bieu_cam
    arm.update_tag()
    return arm


def anh_sang():
    sc = nen.SC
    w = bpy.data.worlds.new("troi")
    w.use_nodes = True
    sc.world = w
    nt = w.node_tree
    nd = nt.nodes
    bg = nd.get("Background")
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    mr = nd.new("ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = 0.45
    mx = nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs[0])
    mx.inputs[6].default_value = tuple(v ** 2.2 for v in hx("#B4E0EE")) + (1,)
    mx.inputs[7].default_value = tuple(v ** 2.2 for v in hx("#117AEA")) + (1,)
    nt.links.new(mx.outputs[2], bg.inputs["Color"])
    bg.inputs[1].default_value = 0.52

    def mat_troi(huong, mau, manh, goc, bong=True):
        L = bpy.data.lights.new("nang", "SUN")
        L.energy = manh
        L.color = mau
        L.angle = math.radians(goc)
        L.use_shadow = bong
        o = bpy.data.objects.new("nang", L)
        sc.collection.objects.link(o)
        o.rotation_euler = Vector(huong).normalized().to_track_quat("-Z", "Y").to_euler()
    mat_troi((-0.55, 0.42, -0.72), (1.0, 0.92, 0.80), 5.3, 3.0)      # nắng chính chéo từ trên, bóng mềm rõ
    mat_troi((0.7, 0.35, -0.35), (1.0, 0.93, 0.88), 0.40, 20, False)  # đèn trời phụ (giữ thấp để có tương phản)
    mat_troi((0.25, -0.8, -0.55), (1.0, 0.96, 0.90), 1.6, 4)         # viền tóc và vai
    mat_troi((0.08, 0.93, -0.22), (1.0, 0.88, 0.82), 0.95, 40, False)  # hắt mặt từ phía máy để biểu cảm rõ


# (tên, vị trí máy, điểm nhìn, tiêu cự, điểm lấy nét, khẩu độ)
GOC = [
    ("1_goc_pho_duong", (0.75, -0.45, 1.25), (-0.18, 6.0, 1.68), 29, (0.05, 3.0, 1.35), 2.4),
    ("2_can_duong", (0.50, 1.15, 1.42), (-0.12, 3.4, 1.38), 38, (0.05, 3.0, 1.55), 1.8),
    ("3_toan_pho", (0.9, -6.5, 3.9), (-0.3, 9.0, 1.9), 34, (0.0, 6.0, 1.5), 8.0),
]


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    ra = a[0]
    res = [int(v) for v in (a[1] if len(a) > 1 else "540x960").split("x")]
    mau_ = int(a[2]) if len(a) > 2 else 16
    chon = [int(v) for v in a[3].split(",")] if len(a) > 3 else None
    dung()
    anh_sang()
    pos = Vector((0.05, 3.0, 0.0))
    goi_duong(tuple(pos), math.atan2(-(GOC[0][1][0] - pos.x), GOC[0][1][1] - pos.y) + 0.22)
    for nv in PHU:
        goi_phu(*nv)
    nen.SC.frame_set(7)
    quay_cac_goc(GOC, ra, res, mau_, chon)


def quay_cac_goc(ds_goc, ra, res, mau_, chon=None):
    sc = nen.SC
    cd = bpy.data.cameras.new("may_pho")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36.0
    cam = bpy.data.objects.new("may_pho", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.image_settings.file_format = "PNG"
    sc.eevee.taa_render_samples = mau_
    for k, v in (("shadow_ray_count", 4), ("shadow_step_count", 16), ("use_raytracing", True), ("shadow_resolution_scale", 1.0)):
        setattr(sc.eevee, k, v)
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.05
    g = bpy.data.node_groups.new("chinh_mau", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    vl = sc.view_layers[0]                  # bật pass TRƯỚC khi tạo node RLayers (Blender 5.0: thiếu ổ "Depth")
    vl.use_pass_ambient_occlusion = True
    vl.use_pass_z = True
    rl = g.nodes.new("CompositorNodeRLayers")
    hs = g.nodes.new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = 1.03
    bc = g.nodes.new("CompositorNodeBrightContrast")
    bc.inputs["Contrast"].default_value = 0.10
    out = g.nodes.new("NodeGroupOutput")
    g.links.new(lookdev_ro.ao(sc, g, rl.outputs["Image"]), hs.inputs["Image"])
    g.links.new(hs.outputs["Image"], bc.inputs["Image"])
    g.links.new(bc.outputs["Image"], out.inputs["Image"])
    sc.compositing_node_group = g
    os.makedirs(ra, exist_ok=True)
    for i, (ten, p, nhin, lens, net, f) in enumerate(ds_goc, 1):
        if chon and i not in chon:
            continue
        cam.location = p
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = (Vector(nhin) - Vector(p)).to_track_quat("-Z", "Y")
        cd.lens = lens
        cd.dof.use_dof = BAT_DOF                 # mặc định TẮT: hậu cảnh nét sạch (khoá cứng Tầng 1)
        if BAT_DOF:
            cd.dof.focus_distance = (Vector(net) - Vector(p)).length
            cd.dof.aperture_fstop = f
        r.filepath = os.path.join(ra, ten)
        bpy.ops.render.render(write_still=True)
        print("GOC", ten, flush=True)


if __name__ == "__main__":
    main()
