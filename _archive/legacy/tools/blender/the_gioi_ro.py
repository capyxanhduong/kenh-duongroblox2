"""Phủ phong cách Rô (prompt/the-gioi.md) lên thế giới phim của the_gioi.py, giữ nguyên bố cục nên 37 góc máy vẫn đúng.
    truoc()          gọi TRƯỚC tg.xay: vật liệu khối nhựa sạch, bão hoà (bỏ nhiễu bẩn)
    them(chua)       gọi SAU tg.xay: mặt tiền nhà, bó vỉa, vạch đường, cột điện, đồ vật, cây bo tròn, mây khối, núi ba lớp
    anh_sang(may)    gọi sau may.khoi_tao: trời xanh đậm, đèn hắt mặt, màu đậm hơn
"""
import colorsys
import math
import random

import bpy
from mathutils import Vector

import chi_tiet_ro
import goc_pho_ro as pho
import nen
import the_gioi as tg

hx = pho.hx
rnd = random.Random(23)
_MAT_GOC = nen.mat
_PROC_GOC = nen._proc


def truoc():
    def proc(m, b, kieu, c):
        if kieu in ("go", "ngoi", "gach"):          # hoa văn hình học đều, giữ lại
            _PROC_GOC(m, b, kieu, c)
            for n in list(m.node_tree.nodes):
                if n.type == "BUMP":
                    m.node_tree.nodes.remove(n)
        b.inputs["Roughness"].default_value = 0.6

    def mat(rgb, rough=0.85, emit=0.0, alpha=1.0, kieu=None):
        h, s, v = colorsys.rgb_to_hsv(*rgb[:3])
        if s > 0.12 and not emit:
            s, v = min(1.0, s * 1.22), min(1.0, v * 1.04)
        return _MAT_GOC(colorsys.hsv_to_rgb(h, s, v), min(rough, 0.62), emit, alpha, kieu)

    nen._proc = proc
    nen.mat = mat


def _gom(ham, cha):
    """Chạy hàm dựng trong hệ toạ độ cục bộ: mọi vật mới được gắn vào gốc `cha`."""
    truoc_ = set(bpy.data.objects)
    ham()
    for o in set(bpy.data.objects) - truoc_:
        if o.parent is None and o != cha:
            o.parent = cha


# ---------------------------------------------------------------- mặt tiền
HIEN = ["#E8412F", "#1F8FD0", "#3C8C5A", "#F2961B", "#8A4FB0"]
CUA = ["#2E7D8C", "#2F5E9E", "#B0402C", "#8A3A2A", "#2E7D46"]
BIEN = [("TẠP HOÁ", "#1F5FA8"), ("BÁNH MÌ", "#C42F1E"), ("NƯỚC MÍA", "#3C8C5A"), ("SỬA XE", "#2E7D46"), ("CƠM TẤM", "#B0402C"),
        ("PHỞ BÒ", "#8A3A2A"), ("CẮT TÓC", "#1F5FA8"), ("HOA TƯƠI", "#B8336A"), ("BƯU ĐIỆN", "#C98A12")]


def _huong_truoc(ten, cx, cy):
    """Góc của mặt tiền (0 = +X, 90 = +Y ...)."""
    if ten.startswith("hT") or ten.startswith("nT"):
        return 0.0
    if ten.startswith("hP") or ten.startswith("nP"):
        return math.pi
    return -math.pi / 2 if cy > tg.S_y(cx) else math.pi / 2


def _mat_tien(ten, cx, cy, w, d, h, i):
    goc = nen.khop("mt_" + ten, None, (cx, cy, 0))
    truoc_ = _huong_truoc(ten, cx, cy)
    hem = ten[0] in "hn" and len(ten) == 3          # nhà trong hẻm hẹp: không mái hiên
    for k in range(4):
        a = k * math.pi / 2
        doc = abs(math.cos(a)) > 0.5
        nua = (w if doc else d) / 2          # khoảng từ tâm nhà ra mặt tường
        rong = d if doc else w
        la_truoc = abs(math.remainder(a - truoc_, 2 * math.pi)) < 0.1
        f = nen.khop("mt_%s_%d" % (ten, k), goc)
        f.rotation_euler = (0, 0, a)

        def ve():
            pho.khoi((nua + 0.03, 0, 0.28), (0.10, rong + 0.08, 0.56), "#8C8276")
            for dy in (-rong / 2 + 0.08, rong / 2 - 0.08):
                pho.khoi((nua + 0.04, dy, h / 2), (0.14, 0.18, h), "#F4EFE4")
            pho.khoi((nua + 0.12, 0, h - 0.06), (0.34, rong + 0.30, 0.18), "#F4EFE4")
            if ten == "nT1" and la_truoc:        # tường có biển NGÕ 7: chỉ cửa thấp lệch một bên
                pho.cua_di(nua, 1, -rong * 0.32, CUA[i % 5])
                return
            if la_truoc:
                pho.cua_di(nua, 1, -rong * 0.22, CUA[i % 5])
                pho.cua_so(nua, 1, rong * 0.22, 1.45, min(1.5, rong * 0.28), 1.1)
                if not hem:
                    pho.mai_hien(nua, 1, rong * 0.02, rong * 0.80, 2.62, HIEN[i % 5])
                    if h > 3.55:
                        ten_b, mau_b = BIEN[i % len(BIEN)]
                        pho.bien(nua, 1, 0, min(h - 0.50, 3.12), ten_b, mau_b, min(2.6, rong - 1.2))
                elif h > 3.7:
                    pho.cua_so(nua, 1, rong * 0.2, 3.05, 0.8, 0.7)
                    pho.cua_so(nua, 1, -rong * 0.2, 3.05, 0.8, 0.7)
            else:
                for dy in (-rong * 0.24, rong * 0.24):
                    pho.cua_so(nua, 1, dy, 1.65, min(1.1, rong * 0.22), 1.05)
        _gom(ve, f)


# ---------------------------------------------------------------- thêm tầng, hàng quán, rào hồ, sân trụ sở
LAU = ["#F2B52E", "#35A79C", "#E87A8C", "#5BB4E8", "#F2961B", "#F0E0BE", "#C9692E", "#8FBF4A"]


def _them_tang(i, ten, cx, cy, w, d, h):
    """Chồng thêm một tầng lầu cho nhà phố chính: phố thành hành lang cao như ảnh mẫu."""
    cao = 2.7
    mau = LAU[i % len(LAU)]
    pho.khoi((cx, cy, h + cao / 2), (w - 0.35, d - 0.35, cao), mau)
    mai = bpy.data.objects.get(ten + ".mai")
    if mai:
        mai.location.z += cao
    g = nen.khop("lau_" + ten, None, (cx, cy, h))
    truoc_ = _huong_truoc(ten, cx, cy)
    for k in range(4):
        a = k * math.pi / 2
        doc = abs(math.cos(a)) > 0.5
        nua = ((w if doc else d) - 0.35) / 2
        rong = (d if doc else w) - 0.35
        la_truoc = abs(math.remainder(a - truoc_, 2 * math.pi)) < 0.1
        f = nen.khop("lau_%s_%d" % (ten, k), g)
        f.rotation_euler = (0, 0, a)

        def ve():
            for dy in (-rong / 2 + 0.08, rong / 2 - 0.08):
                pho.khoi((nua + 0.04, dy, cao / 2), (0.14, 0.18, cao), "#F4EFE4")
            pho.khoi((nua + 0.12, 0, cao - 0.06), (0.34, rong + 0.30, 0.18), "#F4EFE4")
            so = 3 if rong > 5.5 else 2
            for j in range(so):
                pho.cua_so(nua, 1, -rong / 2 + rong * (j + 0.5) / so, 1.45, 0.9, 1.15)
            if la_truoc and i % 2 == 0:
                pho.lan_can(nua, 1, 0, rong * 0.8, 0.30, "#8A5530")
        _gom(ve, f)


def _hang_rong(chua):
    """Đồ sát lề đường phố chính: xe đạp dựng, biển đứng, chậu cây, để mặt đường không trơ trọi."""
    for i, (p, g) in enumerate(_doc(tg.S_PTS, 3.4)):
        n = Vector((-math.sin(g), math.cos(g), 0))
        ben = 1 if (i // 2) % 2 else -1
        q = p + n * ben * (tg.S_W / 2 + 0.95)
        if chua(q.x, q.y, 1.4) or any(tg.trong_rect(r, q.x, q.y, 1.0) for r in (tg.ALLEY_H, tg.ALLEY_N, tg.HQ_RECT)):
            continue
        k = i % 4
        if k == 0:
            xe = nen.Xe("xe_dau%d" % i, hx(rnd.choice(["#E8412F", "#1F8FD0", "#3C8C5A", "#F2961B"])))
            xe.hien(True)
            xe.dat((q.x, q.y, 0.08), g - math.pi / 2, 0.0, 0.0)
        elif k == 1:
            pho.chau_cay(q.x, q.y, rnd.choice(["#F2557A", "#F7D32B"]), 1.3)
        elif k == 2:
            pho.khoi((q.x, q.y, 0.55), (0.08, 0.08, 1.0), "#4A4F57")
            pho.khoi((q.x, q.y, 1.12), (0.75, 0.10, 0.50), rnd.choice(["#C42F1E", "#1F5FA8", "#3C8C5A"]), (0, 0, g))
            pho.khoi((q.x, q.y, 1.12), (0.55, 0.12, 0.30), "#FBF6EA", (0, 0, g))
        else:
            pho.thung_go(q.x, q.y, 0.9, rnd.uniform(0, 1))


def _rao_ho(chua):
    """Đường ven hồ: lan can gỗ trắng phía hồ, bụi và hoa dọc hai lề, bến gỗ."""
    for i, (p, g) in enumerate(_doc(tg.L_PTS, 1.6)):
        n = Vector((-math.sin(g), math.cos(g), 0))
        q = p + n * (tg.L_W / 2 + 1.1)
        if not (chua(q.x, q.y, 1.0) or tg.trong_rect(tg.FIELD, q.x, q.y, 1.5)):
            pho.khoi((q.x, q.y, 0.50), (0.16, 0.16, 1.0), "#F6F1E4")
            for z in (0.55, 0.92):
                pho.khoi((q.x + math.cos(g) * 0.8, q.y + math.sin(g) * 0.8, z), (1.6, 0.08, 0.10), "#F6F1E4", (0, 0, g))
        for ben in (-1, 1):
            r = p + n * ben * (tg.L_W / 2 + rnd.uniform(0.5, 0.8))
            if i % 3 == 0 and not (chua(r.x, r.y, 1.0) or tg.trong_rect(tg.FIELD, r.x, r.y, 0.5)):
                pho.bo_tron((r.x, r.y, 0.18), (0.55, 0.55, 0.40), rnd.choice(XANH), 0.16)
                pho.bo_tron((r.x + 0.15, r.y, 0.42), (0.16, 0.16, 0.14), rnd.choice(["#F2557A", "#F7D32B", "#FFFFFF"]), 0.05)
    for x in range(-90, 95, 7):                     # bờ hồ: đá và lau sậy
        pho.bo_tron((x + rnd.uniform(-2, 2), 66.3, 0.1), (rnd.uniform(1.2, 2.6), 1.2, 0.7), "#B9BDC2", 0.3)
    for x, y in ((6, 92), (-62, 105), (44, 118)):   # thuyền trên hồ
        pho.bo_tron((x, y, 0.25), (6.0, 2.2, 0.9), "#E8412F", 0.4)
        pho.khoi((x, y, 1.9), (0.18, 0.18, 2.8), "#8A5530")
        pho.khoi((x + 0.9, y, 2.1), (1.7, 0.08, 2.0), "#FBF6EA")


def _nen_co():
    """Cỏ nền dịu hơn, cùng tông với góc phố mẫu."""
    for o in nen.TAP["dat"].objects:
        if o.name == "dat":
            o.material_slots[0].material = nen.mat(hx("#6DBB3F"), 0.62)


def _tuong_ban():
    """Tường sau bàn đối chiếu: bảng ghim bản đồ và giấy, khỏi trống nửa khung ở C27."""
    cx, cy = tg.PHONG["B"]
    y = cy + 4.94
    pho.khoi((cx + 0.3, y, 1.95), (3.3, 0.08, 1.55), "#8A5530")
    pho.khoi((cx + 0.3, y - 0.045, 1.95), (3.1, 0.03, 1.37), "#D9A76A")
    for dx, dz, w, h, mau in ((-1.0, 0.25, .75, .55, "#FBF6EA"), (-0.1, -0.2, .60, .75, "#F7E9A8"), (0.75, 0.3, .85, .50, "#BFE0F2"),
                              (0.85, -0.35, .55, .42, "#FBF6EA"), (-0.95, -0.38, .62, .40, "#F2B7C0")):
        pho.khoi((cx + 0.3 + dx, y - 0.075, 1.95 + dz), (w, 0.015, h), mau)
        pho.khoi((cx + 0.3 + dx, y - 0.09, 1.95 + dz + h / 2 - 0.05), (0.07, 0.02, 0.07), "#C42F1E")
        pho.khoi((cx + 0.3 + dx, y - 0.088, 1.95 + dz), (w * 0.7, 0.008, 0.035), "#4A4F57", (0, 0.35, 0))


def _quay_luong():
    """Người ở quầy lương đứng trên bục nên nâng biển và dải cờ lên cho khỏi bị mũ che."""
    for o in bpy.data.objects:
        if o.name.startswith("L.bang") or o.name.startswith("chu_BẢNG"):
            o.location.z += 0.36
        elif o.name.startswith("L.co") and not o.name.startswith("L.cot"):
            o.location.z += 0.36
        elif o.name.startswith("L.hau"):
            o.location.z += 0.25
            o.scale.z += 0.5


def _san_tru_so():
    """Sân đội: gạch dịu lại, bồn hoa, giá xe, thùng hàng ở rìa sân."""
    for o in bpy.data.objects:
        if o.name.startswith("san_ts"):
            o.material_slots[0].material = nen.mat(hx("#D9CBA6"), 0.62)
        elif o.name.startswith("san_m"):
            o.material_slots[0].material = nen.mat(hx("#B5A27C"), 0.62)
    for y in (-4.2, -6.8, -9.4, -12.0, -14.6):
        for x in (-43.2, -16.8):
            pho.khoi((x, y, 0.32), (1.0, 2.1, 0.56), "#C9603A")
            for k in range(4):
                pho.bo_tron((x, y - 0.75 + k * 0.5, 0.75), (0.62, 0.55, 0.50), XANH[k % 4], 0.18)
                pho.bo_tron((x - 0.1, y - 0.68 + k * 0.5, 1.02), (0.18, 0.18, 0.15), ["#F2557A", "#F7D32B"][k % 2], 0.06)
    for x, y in ((-40.0, -17.4), (-39.2, -17.6), (-20.4, -17.4)):
        pho.thung_go(x, y, 1.15, 0.2)
    for x, y in ((-36.2, -17.3), (-24.0, -17.3)):    # ghế đá cạnh cửa
        pho.khoi((x, y, 0.48), (1.8, 0.45, 0.10), "#C98A45")
        pho.khoi((x, y - 0.22, 0.84), (1.8, 0.08, 0.45), "#C98A45")
        for dx in (-0.7, 0.7):
            pho.khoi((x + dx, y, 0.25), (0.12, 0.40, 0.45), "#4A4F57")


def _hem(chua):
    """Hai hẻm: chậu cây sát tường, dây phơi quần áo bắc ngang trên cao."""
    for x0, nua, y_dau, y_cuoi in ((30.0, 1.45, -5.0, -29.0), (-8.0, 1.35, -4.0, -27.0)):
        y, i = y_dau, 0
        while y > y_cuoi:
            if i % 4 == 1:
                ben = 1 if (i // 4) % 2 else -1
                if not chua(x0 + ben * nua, y, 0.7):
                    pho.chau_cay(x0 + ben * nua, y, ["#F2557A", "#F7D32B", "#FFFFFF"][i % 3], 0.85)
            y -= 0.7
            i += 1
        for y in (-21.0,):
            a, b = (x0 - nua - 0.2, y, 3.75), (x0 + nua + 0.2, y, 3.75)
            pho.day_dien(a, b, 0.22, 8)
            for k, mau in enumerate(("#E8412F", "#FBF6EA", "#1F8FD0", "#F7D32B")):
                u = (k + 1) / 5
                pho.khoi((a[0] + (b[0] - a[0]) * u, y, 3.75 - 0.22 * 4 * u * (1 - u) - 0.24), (0.34, 0.05, 0.42), mau)


def _diem_nhan_pho(chua):
    """Sạp hàng sát lề ở đoạn máy lướt thấp (C02) và nắp cống trên phố."""
    for x, lech in ((21.0, 5.2), (27.5, -3.4), (13.0, -3.3), (36.0, 3.3), (-14.0, 3.3)):
        y = tg.S_y(x) + lech
        if not chua(x, y, 1.2):
            pho.sap_trai_cay(x, y)
            pho.thung_go(x + 0.9, y + (0.3 if lech > 0 else -0.3), 0.9, 0.4)
    for x, lech in ((16.0, 0.9), (22.5, -1.6), (29.0, 1.4), (4.0, -1.2), (-24.0, 1.1)):
        y = tg.S_y(x) + lech
        pho.khoi((x, y, 0.066), (0.85, 0.85, 0.012), "#565C66", kind="cyl")
        pho.khoi((x, y, 0.074), (0.62, 0.62, 0.012), "#8A929D", kind="cyl")


def _san_ve():
    """Hình bản đồ đường sơn giữa sân đội (nhìn từ trên cao ở C12)."""
    cx, cy = -30.0, -10.2
    pho.khoi((cx, cy, 0.062), (7.4, 7.4, 0.008), "#F2B52E", kind="cyl")
    pho.khoi((cx, cy, 0.068), (6.7, 6.7, 0.008), "#2F5E9E", kind="cyl")
    for dx, dy, dai, g in ((0, 0.6, 5.4, 0.25), (-0.6, -0.8, 4.6, -0.45), (0.9, -0.2, 4.0, 1.45)):
        pho.khoi((cx + dx, cy + dy, 0.074), (dai, 0.42, 0.006), "#FBF6EA", (0, 0, g))
    for dx, dy, mau in ((-1.6, 1.4, "#E8412F"), (1.7, -1.5, "#E8412F"), (0.2, 0.2, "#F7D32B")):
        pho.khoi((cx + dx, cy + dy, 0.080), (0.7, 0.7, 0.006), mau, kind="cyl")


def _duong_ky_uc():
    """Cảnh con đường cũ hiện lại: hàng cột đèn, cây và hoa hai bên, chỉ hiện cùng con đường (thêm vào tg.AO)."""
    truoc_ = set(bpy.data.objects)
    for i in range(7):
        y = 42.5 + i * 3.8
        for ben in (-1, 1):
            x = -30 + ben * 3.0
            if i % 2 == 0:
                pho.khoi((x, y, 1.35), (0.14, 0.14, 2.7), "#6B4A30")
                pho.khoi((x - ben * 0.28, y, 2.65), (0.65, 0.10, 0.10), "#6B4A30")
                pho.khoi((x - ben * 0.55, y, 2.45), (0.30, 0.30, 0.34), "#FFE27A", emit=1.4)
            else:
                pho.cay(x + ben * 1.2, y, 0.95)
            for k in range(3):
                pho.bo_tron((x - ben * 0.55, y + 0.9 + k * 0.7, 0.22), (0.34, 0.34, 0.30), ["#F2557A", "#F7D32B", "#FFFFFF"][k], 0.10)
    for x, mau, mai in ((-37.5, "#F2961B", "#C2432D"), (-22.5, "#5BB4E8", "#8A3A2A")):
        for y in (50.0, 60.0):
            pho.khoi((x, y, 1.4), (3.4, 4.0, 2.8), mau)
            pho.khoi((x, y, 2.95), (3.9, 4.5, 0.30), mai)
            pho.khoi((x + (1.72 if x < -30 else -1.72), y, 1.0), (0.08, 1.0, 2.0), "#5A3720")
    tg.AO.extend(o for o in set(bpy.data.objects) - truoc_ if o.type != "EMPTY")


# ---------------------------------------------------------------- đường phố
def _doc(pts, buoc):
    """Rải điểm đều dọc đường gấp khúc: (vị trí, góc)."""
    du = 0.0
    for a, b in zip(pts, pts[1:]):
        v = Vector((b[0] - a[0], b[1] - a[1], 0))
        L = v.length
        g = math.atan2(v.y, v.x)
        s = du
        while s < L:
            yield Vector((a[0], a[1], 0)) + v * (s / L), g
            s += buoc
        du = s - L


def _bo_via(pts, rong, chua):
    for i, (p, g) in enumerate(_doc(pts, 0.82)):
        n = Vector((-math.sin(g), math.cos(g), 0))
        for sg in (-1, 1):
            q = p + n * sg * (rong / 2 + 0.16)
            do = (i // 14) % 3 == 0
            mau = ("#E8503A" if i % 2 else "#F6F1E4") if do else "#EDE5D0"
            pho.khoi((q.x, q.y, 0.13), (0.78, 0.30, 0.20), mau, (0, 0, g))
            if i % 2 == 0:                          # gạch lát vỉa hè hai sắc
                for k in range(3):
                    r = p + n * sg * (rong / 2 + 0.78 + k * 0.84)
                    pho.khoi((r.x, r.y, 0.055), (1.58, 0.80, 0.05), ["#DCCCAA", "#CFBC94", "#E6D9BA"][(i // 2 + k) % 3], (0, 0, g))


def _vach(pts):
    for p, g in _doc(pts, 3.2):
        pho.khoi((p.x, p.y, 0.068), (1.5, 0.15, 0.015), "#F7E9A8", (0, 0, g))


def _qua_duong(x, y, g, rong):
    n = Vector((-math.sin(g), math.cos(g), 0))
    so = int(rong / 0.75)
    for i in range(so):
        q = Vector((x, y, 0)) + n * ((i - (so - 1) / 2) * 0.75)
        pho.khoi((q.x, q.y, 0.072), (2.0, 0.42, 0.015), "#F6F1E4", (0, 0, g))


def _cot_day(pts, rong, ben, chua):
    truoc_ = None
    for p, g in _doc(pts, 13.0):
        n = Vector((-math.sin(g), math.cos(g), 0))
        q = p + n * ben * (rong / 2 + 2.9)
        if chua(q.x, q.y, 2.2) or any(tg.trong_rect(r, q.x, q.y, 0.5) for r in (tg.ALLEY_H, tg.ALLEY_N, tg.HQ_RECT)):
            truoc_ = None
            continue
        pho.cot_dien(q.x, q.y, 6.2)
        if truoc_ is not None:
            for dx, z in ((-0.45, 6.15), (0.45, 6.15), (0.30, 5.70)):
                pho.day_dien((truoc_.x + dx, truoc_.y, z), (q.x + dx, q.y, z), 0.45)
        truoc_ = q


def _do_vat(pts, rong, chua):
    for i, (p, g) in enumerate(_doc(pts, 4.3)):
        n = Vector((-math.sin(g), math.cos(g), 0))
        ben = 1 if i % 2 else -1
        q = p + n * ben * (rong / 2 + rnd.uniform(1.7, 2.7))
        if chua(q.x, q.y, 2.0) or any(tg.trong_rect(r, q.x, q.y, 1.0) for r in (tg.ALLEY_H, tg.ALLEY_N, tg.HQ_RECT)):
            continue
        k = rnd.randrange(6)
        if k == 0:
            pho.sap_trai_cay(q.x, q.y)
        elif k in (1, 2):
            pho.chau_cay(q.x, q.y, rnd.choice(["#F2557A", "#F7D32B", "#FFFFFF"]), rnd.uniform(1.0, 1.35))
        elif k == 3:
            pho.thung_go(q.x, q.y, 1.0, rnd.uniform(0, 1))
            pho.thung_go(q.x + 0.5, q.y + 0.15, 0.75, rnd.uniform(0, 1))
        elif k == 4:
            pho.khoi((q.x, q.y, 0.57), (0.55, 0.55, 0.9), "#3C9E5A", kind="cyl")
            pho.khoi((q.x, q.y, 1.07), (0.62, 0.62, 0.12), "#2E7D46", kind="cyl")
        else:                                       # ghế đá
            pho.khoi((q.x, q.y, 0.48), (1.5, 0.45, 0.10), "#C98A45", (0, 0, g))
            pho.khoi((q.x + n.x * ben * 0.2, q.y + n.y * ben * 0.2, 0.82), (1.5, 0.08, 0.45), "#C98A45", (0, 0, g))
            for dx in (-0.6, 0.6):
                pho.khoi((q.x + math.cos(g) * dx, q.y + math.sin(g) * dx, 0.25), (0.12, 0.40, 0.45), "#4A4F57", (0, 0, g))


# ---------------------------------------------------------------- cây, bụi, hoa
XANH = ["#3FA62E", "#57BF35", "#2F8F25", "#74CF3E"]


def _tan_cay():
    for o in tg.CAY:
        x, y, z = o.location
        to = o.scale[0]
        o.hide_render = o.hide_viewport = True
        pho.bo_tron((x, y, z), (to * 0.72, to * 0.72, to * 0.62), XANH[0], to * 0.22)
        for k in range(5):
            a = k * 1.256 + x
            pho.bo_tron((x + to * 0.34 * math.cos(a), y + to * 0.34 * math.sin(a), z + (k % 3 - 1) * to * 0.17),
                        (to * 0.42, to * 0.42, to * 0.38), XANH[1 + k % 3], to * 0.14)
        pho.bo_tron((x, y, z + to * 0.36), (to * 0.46, to * 0.46, to * 0.34), XANH[3], to * 0.14)


def _bui_hoa(chua):
    """Bụi cây và hoa rải trên nền cỏ để không còn mảng xanh trống."""
    n = 0
    while n < 420:
        x, y = rnd.uniform(-85, 85), rnd.uniform(-55, 60)
        if (chua(x, y, 1.8) or tg.khoang_cach_duong(tg.S_PTS, x, y) < tg.S_W / 2 + 3.2 or tg.khoang_cach_duong(tg.L_PTS, x, y) < tg.L_W / 2 + 1.5
                or any(tg.trong_rect(r, x, y, 1.0) for r in (tg.ALLEY_H, tg.ALLEY_N, tg.HQ_RECT, tg.FIELD))
                or tg.trong_rect((-96, -66, -84, -54), x, y)):
            continue
        n += 1
        if n % 3:
            s = rnd.uniform(0.5, 1.1)
            pho.bo_tron((x, y, s * 0.3), (s, s, s * 0.7), rnd.choice(XANH), s * 0.25)
        else:
            mau = rnd.choice(["#F2557A", "#F7D32B", "#FFFFFF", "#F2961B"])
            for k in range(5):
                dx, dy = rnd.uniform(-.6, .6), rnd.uniform(-.6, .6)
                pho.khoi((x + dx, y + dy, 0.12), (0.05, 0.05, 0.24), "#2F8F25")
                pho.bo_tron((x + dx, y + dy, 0.28), (0.18, 0.18, 0.12), mau, 0.05)


# ---------------------------------------------------------------- trời: núi ba lớp (mây vẽ ở _may_bong)
def _may_nui():
    for o in list(tg.nen.TAP["dat"].objects):
        if o.name.startswith("doi"):
            o.hide_render = o.hide_viewport = True
    for r, mau, sang, rong, cao, n in ((150, "#2F9A3A", 0.04, 55, 17, 20), (215, "#46A98C", 0.16, 75, 34, 20), (300, "#8CC6DC", 0.22, 105, 58, 22)):
        for i in range(n):
            a = i * 2 * math.pi / n + r
            x, y = r * math.cos(a), r * math.sin(a) + 10
            if y > 66 and r < 200:                  # chừa mặt hồ ở phía bắc
                y += 120
            h = cao * rnd.uniform(0.55, 1.15)
            if abs(x - 200) < rong * 0.9 + 12 and -20 - rong * 0.6 < y < 100 + rong * 0.6:
                continue
            for dx, kr, kh, sg in ((0, 1.0, 1.0, 1.0), (rong * 0.22, 0.58, 0.76, 1.1)):
                o = nen.vat("nui_ro", "cau", (x + dx, y - dx * 0.15, -2.0), (rong * kr * rnd.uniform(.85, 1.15), rong * kr * 0.8, h * kh * 2),
                            rgb=tuple(min(1.0, v * sg) for v in hx(mau)), rough=0.95, emit=sang)
                o.visible_shadow = False


def them(chua):
    nen.mat = _MAT_GOC
    nen._proc = _PROC_GOC
    pho._BO.clear()
    for i, (ten, cx, cy, w, d, h) in enumerate(tg.NHA_DS):
        if ten != "ts":
            _mat_tien(ten, cx, cy, w, d, h, i)
        if ten.startswith("p") and i % 4 != 3:
            _them_tang(i, ten, cx, cy, w, d, h)
    _hang_rong(chua)
    _rao_ho(chua)
    _nen_co()
    _quay_luong()
    _tuong_ban()
    _san_tru_so()
    _san_ve()
    _hem(chua)
    _diem_nhan_pho(chua)
    _duong_ky_uc()
    _bo_via(tg.S_PTS, tg.S_W, chua)
    _vach(tg.S_PTS)
    _vach(tg.L_PTS)
    for x in (-18.0, -4.0, 17.0, 36.0, 55.0):
        g = math.atan2(tg.S_y(x + 1) - tg.S_y(x - 1), 2.0)
        _qua_duong(x, tg.S_y(x), g, tg.S_W - 1.0)
    _cot_day(tg.S_PTS, tg.S_W, 1, chua)
    _cot_day(tg.L_PTS, tg.L_W, -1, chua)
    _do_vat(tg.S_PTS, tg.S_W, chua)
    _tru_so()
    _tan_cay()
    _bui_hoa(chua)
    _may_nui()
    chi_tiet_ro.them(chua)


def _tru_so():
    """Mặt tiền trụ sở đội: hàng cửa sổ, mái hiên vàng, chậu cây hai bên cửa."""
    f = nen.khop("mt_ts", None, (-30, -23.5, 0))
    f.rotation_euler = (0, 0, math.pi / 2)

    def ve():
        for dy in (-6.2, -3.7, 3.7, 6.2):
            pho.cua_so(4.5, 1, dy, 1.65, 1.35, 1.3)
            pho.mai_hien(4.5, 1, dy, 1.9, 2.95, "#F2B52E")
        for dy in (-7.9, -2.0, 2.0, 7.9):
            pho.khoi((4.55, dy, 3.0), (0.22, 0.30, 6.0), "#F4EFE4")
        pho.khoi((4.62, 0, 3.78), (0.36, 16.4, 0.20), "#F4EFE4")
        pho.khoi((4.55, 0, 0.30), (0.14, 16.2, 0.60), "#8C8276")
    _gom(ve, f)
    for x in (-32.0, -28.0, -37.5, -22.5):
        pho.chau_cay(x, -18.3, "#F2557A", 1.3)


# ---------------------------------------------------------------- ánh sáng
# cảnh cần đọc chữ rõ: khép khẩu để không mờ
NET_SAU = {"C09": 5.6, "C15": 5.6, "C16": 6.0, "C17": 5.0, "C21": 5.6, "C25": 5.0, "C29": 5.6, "C31": 5.6, "C37": 4.0, "C30": 5.0, "C12": 6.0, "C07": 6.0, "C01": 6.0}


def _may_bong(world):
    """Mây bồng vẽ thẳng lên trời bằng nhiễu: bầu trời có hình khối ở mọi góc máy, kể cả khi mây khối nằm ngoài khung."""
    nt = world.node_tree
    nd, L = nt.nodes, nt.links
    bg = nd.get("Background")
    mau_troi = bg.inputs["Color"].links[0].from_socket
    huong = nd.new("ShaderNodeTexCoord").outputs["Generated"]
    det = nd.new("ShaderNodeMapping")
    det.inputs["Scale"].default_value = (1.0, 1.0, 2.3)      # mây dẹt theo phương đứng
    L.new(huong, det.inputs["Vector"])

    def nhieu(scale, lo, hi):
        n = nd.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 7.0
        n.inputs["Roughness"].default_value = 0.62
        L.new(det.outputs["Vector"], n.inputs["Vector"])
        r = nd.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = lo
        r.inputs["From Max"].default_value = hi
        L.new(n.outputs["Fac"], r.inputs["Value"])
        return r.outputs["Result"]

    def tron(fac, a, mau):
        x = nd.new("ShaderNodeMix")
        x.data_type = "RGBA"
        L.new(fac, x.inputs[0])
        L.new(a, x.inputs[6])
        x.inputs[7].default_value = mau
        return x.outputs[2]

    day = nhieu(2.6, 0.50, 0.60)
    c = tron(day, mau_troi, (0.93, 0.93, 0.96, 1))
    sang = nd.new("ShaderNodeMath")
    sang.operation = "MULTIPLY"
    L.new(day, sang.inputs[0])
    L.new(nhieu(5.5, 0.47, 0.62), sang.inputs[1])
    c = tron(sang.outputs[0], c, (1.15, 1.12, 1.08, 1))
    L.new(c, bg.inputs["Color"])


LANH = ("C33", "C34", "C35", "C36", "C37")       # cảnh cuối ánh lạnh


def _giu_do_vang(may):
    """Sau khi rút màu toàn khung, kéo riêng dải đỏ và vàng lên lại: tóc đỏ và áo vàng của Dương vẫn tươi trên nền lạnh.
    Trả về ổ cắm Factor (0 = tắt)."""
    g = may.GRADE.id_data
    hc = g.nodes.new("CompositorNodeHueCorrect")
    cong = hc.mapping.curves[1]                    # đường bão hoà theo sắc: 0,5 = giữ nguyên, 1,0 = gấp đôi
    for p, y in zip(cong.points, (0.92, 0.86, 0.50, 0.50, 0.50, 0.50, 0.50, 0.80)):
        p.location.y = y
    hc.mapping.update()
    cu = may.GRADE.outputs["Image"].links[0]
    dich = cu.to_socket
    g.links.remove(cu)
    g.links.new(may.GRADE.outputs["Image"], hc.inputs["Image"])
    g.links.new(hc.outputs["Image"], dich)
    o = hc.inputs["Factor"]
    o.default_value = 0.0
    return o


def anh_sang(may):
    may.SAT.update({"C33": 0.62, "C34": 0.60, "C35": 0.60, "C36": 0.66, "C37": 0.58})
    may.ANH["sang"] = ((1.0, .86, .62), 5.6, 38, 140, hx("#B4E0EE"), 0.62)
    may.ANH["sangB"] = ((1.0, .86, .62), 5.2, 38, 320, hx("#B4E0EE"), 0.68)
    may.ANH["xien"] = ((1.0, .80, .52), 5.4, 27, 200, hx("#B4E0EE"), 0.62)
    may.ANH["som"] = ((1.0, .78, .52), 5.2, 20, 120, hx("#FFF0CC"), 0.66)
    may.ANH["chieu"] = ((1.0, .68, .36), 5.0, 16, 250, hx("#F9CB8C"), 0.52)
    for k in ("sang", "sangB", "xien"):
        may.SKY_TOP[k] = hx("#3D93E8")
    may.SKY_TOP["som"] = hx("#4E9EEE")
    for n in may.WORLD.node_tree.nodes:          # chuyển màu trời gọn sát chân trời, phía trên xanh rõ
        if n.type == "MAP_RANGE":
            n.inputs["From Max"].default_value = 0.55
    _may_bong(may.WORLD)
    may.SKY_TOP["chieu"] = hx("#336CC2")
    L = bpy.data.lights.new("hat_mat", "SUN")
    L.use_shadow = False
    L.color = (1.0, 0.93, 0.84)
    L.angle = math.radians(40)
    hat = bpy.data.objects.new("hat_mat", L)
    nen.SC.collection.objects.link(hat)
    rim_goc, grade_goc = may.dat_rim, may.dat_grade
    giu_mau = _giu_do_vang(may)

    def dat_rim(ma, t):
        rim_goc(ma, t)
        fwd = may.CAM.rotation_quaternion @ Vector((0, 0, -1))
        d = Vector((fwd.x, fwd.y, 0)).normalized() if abs(fwd.x) + abs(fwd.y) > 1e-4 else Vector((0, 1, 0))
        hat.rotation_euler = Vector((d.x, d.y, -0.25)).normalized().to_track_quat("-Z", "Y").to_euler()
        L.energy = 0.62 if may.ngoai_troi(ma) else 0.22
        if not may.ngoai_troi(ma):
            may.RIM_PT.data.energy *= 0.12 if ma == "C18" else 0.5

    def dat_grade(ma, t):
        grade_goc(ma, t)
        s = may.GRADE.inputs["Saturation"]
        s.default_value = s.default_value * 1.12
        giu_mau.default_value = 1.0 if ma in LANH else 0.0

    may_goc = may.dat_may

    def dat_may(ma, t):
        kq = may_goc(ma, t)
        if ma == "C35":                                  # không để lá cỏ nào chắn ngay trước ống kính
            for o in tg.CO:
                if "_gx" in o and math.hypot(o["_gx"] - may.CAM.location.x, o["_gy"] - may.CAM.location.y) < 1.7:
                    o.hide_render = True
        nen.TAP["phong"].hide_render = ma == "C01"       # cảnh bay cao: giấu ba phòng đặt ngoài rìa
        pos, look = kq[0], kq[1]
        xa = max(0.3, (look - pos).length)
        dof = may.CAM.data.dof
        dof.use_dof = pho.BAT_DOF                # mặc định TẮT: hậu cảnh nét sạch (khoá cứng Tầng 1)
        if pho.BAT_DOF:
            dof.focus_distance = xa
            dof.aperture_fstop = NET_SAU.get(ma, 1.4 if xa < 3.0 else 2.0 if xa < 8.0 else 2.8)
        return kq

    may.dat_rim, may.dat_grade, may.dat_may = dat_rim, dat_grade, dat_may
