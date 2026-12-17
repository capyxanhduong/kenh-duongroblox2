"""Tập 2, đợt v2: diễn xuất và ánh sáng bổ sung cho 10 cảnh sửa theo đánh giá bản 540p.

tap2_dong.khung() gọi sua() sau khi đã đặt pose duyệt và sự kiện theo giọng, trước lớp sống (chớp mắt, thở).
Mốc giây là giây toàn phim, lấy theo mốc từng từ của giọng đọc. Đổi giọng thì phải soát lại.
Vật và đèn thêm cho một cảnh được ẩn ở mọi cảnh khác (an_them).
"""
import math

import bpy
from mathutils import Vector

import nen
import tap2_chung as chung
from dien_xuat import NEN, dat_dang

CANH_V2 = ("C01", "C04", "C06", "C07", "C10", "C16", "C18", "C19", "C20", "C25")
THEM = {}                                    # mã cảnh -> vật/đèn chỉ hiện ở cảnh đó
NHO = {}


# ------------------------------------------------------------ tiện ích
def doan(t, a, b):
    return min(1.0, max(0.0, (t - a) / max(b - a, 1e-6)))


def em(t, a, b):
    x = doan(t, a, b)
    return x * x * (3 - 2 * x)


def lay(arm):
    """Dáng đang đặt (độ) của mọi xương."""
    return {pb.name: tuple(math.degrees(v) for v in pb.rotation_euler) for pb in arm.pose.bones}


def tron(a, b, e):
    """Trộn hai dáng (độ); xương không ghi thì lấy dáng nền NEN."""
    ra = {}
    for k in set(a) | set(b):
        p, q = a.get(k, NEN.get(k, (0, 0, 0))), b.get(k, NEN.get(k, (0, 0, 0)))
        ra[k] = tuple(p[i] + (q[i] - p[i]) * e for i in range(3))
    return ra


def ghi(a, **xuong):
    """Bản sao dáng a, ghi đè vài xương (tên dùng _ thay dấu chấm: tay_tren_R)."""
    ra = dict(a)
    for k, v in xuong.items():
        ra[k[:-2] + "." + k[-1] if k[-2:] in ("_R", "_L") else k] = v
    return ra


def duoi(arm, ben):
    bpy.context.view_layer.update()
    return arm.matrix_world @ arm.pose.bones["tay_duoi." + ben].tail


def goc_gan(a, b, e):
    """Nội suy góc (rad) theo đường ngắn nhất."""
    return a + math.atan2(math.sin(b - a), math.cos(b - a)) * e


def may(vt, dich, lens):
    cam = nen.SC.camera
    cam.location = vt
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y")
    cam.data.lens = lens


def den(ma, ten, kieu, mau, nang_luong, loc=(0, 0, 0), huong_toi=None, size=None):
    """Tạo (một lần) đèn riêng của cảnh `ma`; trả object để chỉnh từng khung."""
    if ten not in NHO:
        L = bpy.data.lights.new(ten, kieu)
        L.color = nen_hx(mau)
        if size and kieu == "AREA":
            L.size = size
        o = bpy.data.objects.new(ten, L)
        nen.SC.collection.objects.link(o)
        NHO[ten] = o
        THEM.setdefault(ma, []).append(o)
    o = NHO[ten]
    o.data.energy = nang_luong
    o.location = loc
    if huong_toi is not None:
        o.rotation_euler = Vector(huong_toi).normalized().to_track_quat("-Z", "Y").to_euler()
    return o


def nen_hx(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def an_them(ma):
    for k, ds in THEM.items():
        for o in ds:
            o.hide_render = o.hide_viewport = k != ma


def thanh_dat(o, p1, p2, day):
    """Đặt lại một thanh hộp (nen.thanh) nối p1 với p2."""
    a, b = Vector(p1), Vector(p2)
    d = b - a
    o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.scale = (day, day, d.length)


# ------------------------------------------------------------ tóc bạc gọn (ông nội, cụ cu5): bỏ hai tấm dẹt lộ mép, thu khối hai bên và gáy
def got_toc(arm):
    if arm.name not in NHO:
        bpy.context.view_layer.update()
        ds = []
        for o in arm.children_recursive:
            if o.type != "MESH" or not o.name.startswith("pk") or o.parent_bone != "dau":
                continue
            d = sorted(o.dimensions)
            if d[2] > 0.30:                                               # tấm mái và tấm đỉnh đầu (rộng, dẹt): để lộ tóc sợi
                ds.append(o)
            else:
                o.data = o.data.copy()
                for v in o.data.vertices:
                    v.co *= 0.82
        NHO[arm.name] = ds
    for o in NHO[arm.name]:
        o.hide_render = o.hide_viewport = True


# ------------------------------------------------------------ C01: đẩy/cẩu dứt khoát 3 giây đầu, dân làng cử động
def c01(m, c, u, t):
    s = t - c["bat_dau"]
    nhanh = 1 - (1 - doan(s, 0.0, 3.0)) ** 3                              # ease-out
    cham = em(s, 3.0, c["tg"])
    y = -6.6 + 2.4 * nhanh + 0.6 * cham
    z = 0.65 + 0.85 * nhanh + 0.40 * cham
    # v = vị trí mép dưới bảng số (tính từ trên xuống); giữ <= 0.645 để phụ đề (68,6-71,4%) không đè bảng
    v = 0.49 + 0.09 * nhanh + 0.065 * cham
    el = math.atan2(4.47 - z, m.MAT_CONG - 0.36 - y)
    nghieng = el + math.atan((v - 0.5) * 36.0 / 22.0)
    may((0.0, y, z), (0.0, y + 10.0, z + 10.0 * math.tan(nghieng)), 22)

    chap = dict(m.CHAP)
    nhin = ghi(chap, than=(3, 0, 0), dau=(26, 0, 0), tay_tren_R=(6, 0, -16), tay_duoi_R=(14, 0, 0), tay_tren_L=(6, 0, 16),
               tay_duoi_L=(14, 0, 0))
    chi = ghi(nhin, tay_tren_R=(152, 0, -14), tay_duoi_R=(8, 0, 0), dau=(24, 0, 0))
    quay_t = ghi(nhin, dau=(4, 48, 0), than=(2, 12, 0))
    quay_p = ghi(nhin, dau=(4, -48, 0), than=(2, -12, 0))
    kich = {"dan_T0": [(0.6, chap), (1.6, nhin), (3.4, nhin), (4.1, quay_t), (5.6, quay_t), (6.3, chi)],
            "dan_P0": [(1.3, chap), (2.0, nhin), (2.6, chi), (7.0, chi), (7.9, nhin)],
            "dan_T1": [(1.0, chap), (2.0, nhin), (2.4, chi), (6.5, chi), (7.4, nhin)],
            "dan_P1": [(2.3, chap), (3.0, nhin), (3.3, nhin), (3.9, quay_p), (5.8, quay_p), (6.5, nhin)],
            "dan_T2": [(3.2, chap), (4.1, nhin), (5.0, quay_t), (6.6, quay_t), (7.4, chi)],
            "dan_P2": [(3.6, chap), (4.6, nhin), (6.0, chi)]}
    if "c01_huong" not in NHO:
        NHO["c01_huong"] = {k: n.goc.rotation_euler.z for k, n in m.NV.items() if k.startswith("dan_")}
    for ten, n in m.NV.items():
        if not ten.startswith("dan_"):
            continue
        ks = kich.get(ten)
        rot, dung = chap, 0.0
        if ks:
            rot = ks[0][1]
            for (t0, a), (t1, b) in zip(ks, ks[1:]):
                if s >= t0:
                    rot = tron(a, b, em(s, t0, t1))
            dung = em(s, ks[0][0], ks[1][0])
        dat_dang(n.goc, rot)
        h0 = NHO["c01_huong"][ten]                                        # đứng thẳng dậy thì xoay một phần về phía tháp
        n.goc.rotation_euler.z = goc_gan(h0, nen.heading_tu(-n.goc.location.x, m.TY - n.goc.location.y), 0.45 * dung)
    got_toc(m.NV["cu"].goc)


# ------------------------------------------------------------ C04: ông cúi xuống dúi kính lúp, Dương ngả người đón
def c04(m, c, u, t):
    cu, du = m.NV["cu"].goc, m.NV["duong"].goc
    got_toc(cu)
    if "c04" not in NHO:
        d1 = {"than": (7, 0, 0), "tay_tren.R": (50, 0, -14), "tay_duoi.R": (46, 0, 0), "dau": (-6, 0, 0)}
        h_d = chung.diem_duoi(du, "R", chung.goc_hop(d1))
        kq = []
        for ben, con in (("R", "tay_tren.L"), ("L", "tay_tren.R")):
            r0 = {"than": (-11, 0, 0), "dau": (-14, 40, 0), con: (4, 0, 18 if con.endswith("L") else -18)}
            sol, sai = chung.giai_tay(cu, ben, chung.goc_hop(r0), h_d + Vector((-0.17, 0.0, -0.02)))
            r0.update(sol)
            kq.append((sai, ben, r0))
        sai, ben, o1 = min(kq, key=lambda k: k[0])
        print("C04 v2 ong tay %s sai %.3f m" % (ben, sai), flush=True)
        NHO["c04"] = (ben, d1, o1)
    ben, d1, o1 = NHO["c04"]
    z = -18 if ben == "R" else 18
    d0 = {"than": (-2, 0, 0), "dau": (-4, 0, 0), "tay_tren.R": (6, 0, -10), "tay_duoi.R": (12, 0, 0)}
    o0 = ghi(o1, than=(2, 0, 0), dau=(-2, 18, 0))
    o0["tay_tren." + ben], o0["tay_duoi." + ben] = (16, 0, z * 0.6), (92, 0, 0)          # cầm kính sát bụng
    oc = ghi(o0, than=(-17, 0, 0), dau=(-20, 36, 0))                                     # cúi xuống
    rot_o = tron(tron(o0, oc, em(t, 24.9, 25.7)), o1, em(t, 25.8, 26.6))
    rot_d = tron(d0, d1, em(t, 25.7, 26.6))
    dat_dang(du, rot_d)
    dat_dang(cu, rot_o)
    h_o, h_d = duoi(cu, ben), duoi(du, "R")
    m.KL_GOC.location = h_o.lerp(h_d, em(t, 26.35, 26.9)) + Vector((0.0, 0.0, 0.24))


# ------------------------------------------------------------ C06: ánh vàng bùng trên bảng số/đỉnh tháp, hắt xuống quảng trường
def c06(m, c, u, t, cong):
    du = m.NV["duong"].goc
    got_toc(m.NV["cu"].goc)
    bung = em(t, 39.36, 40.45)
    nhip = 1.0 + 0.12 * math.sin(2 * math.pi * 1.4 * t) * bung
    den("C06", "v2_bang", "POINT", "#FFB000", 450.0 * bung * nhip, (0.0, m.MAT_CONG - 2.2, 6.0))
    den("C06", "v2_san", "AREA", "#FFA800", 2300.0 * bung * nhip, (0.0, 9.0, 11.0), huong_toi=(0.0, -0.45, -1.0), size=6.0)
    den("C06", "v2_dinh", "POINT", "#FFB400", 17000.0 * bung * nhip, (0.0, m.TY - 7.5, 26.0))
    if "c06_dome" not in NHO:
        NHO["c06_dome"] = [o for o in bpy.data.objects
                           if o.type == "MESH" and abs(o.location.z - 27.95) < 0.01 and o.scale.x > 10]
    for o in NHO["c06_dome"]:
        b = o.material_slots[0].material.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Strength"].default_value = 1.3 + 1.6 * bung
    if t >= 39.36:
        flash = max(0.0, 1.0 - (t - 39.36) / 0.6)
        m.BANG_SO.data.materials[0] = nen.mat(m.hx(m.SO_SANG), rough=0.5, emit=round(3.4 - 1.2 * bung + 2.0 * flash, 1))
    nga = em(t, 39.5, 40.6)
    cong(du, "dau", 24.0 * nga)
    cong(du, "than", 4.0 * nga, 0.0, 6.0 * em(t, 40.2, 41.2))
    cong(du, "tay_tren.R", 0.0, 0.0, -8.0 * nga)


def c06_tra(m):
    for o in NHO.get("c06_dome", []):
        o.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.3


# ------------------------------------------------------------ C07: đèn chập chờn, dân quay nhìn; Dương hạ kính, xoay người đi về tháp
NHAY = (1.0, 0.04, 0.85, 0.05, 0.06, 1.0, 0.35, 1.0, 0.03, 0.7, 1.0, 0.05, 0.9, 0.1, 1.0, 1.0, 0.04, 0.5, 0.05, 1.0)


def c07(m, c, u, t, cong, buoc_di):
    if "c07_den" not in NHO:
        truoc, n0 = set(bpy.data.objects), len(m.LAMP)
        m.den_cot(-1.9, 10.6)
        m.den_cot(3.5, 11.6)
        THEM.setdefault("C07", []).extend(o for o in bpy.data.objects if o not in truoc)
        NHO["c07_den"] = m.LAMP[n0:]
        del m.LAMP[n0:]                                                   # không để preset các cảnh khác đụng tới
    chap = 44.0 <= t <= 47.3
    for i, (bong, ld) in enumerate(NHO["c07_den"] + [m.LAMP[2], m.LAMP[3], m.LAMP[4]]):
        k = 1.0
        if chap:
            k = NHAY[(int(t * 11) + i * 7) % len(NHAY)]
        ld.energy = 750.0 * k
        bong.material_slots[0].material = nen.mat(m.hx("#FFD479"), rough=0.4, emit=round(0.15 + 3.2 * k, 2))
    if chap:                                                              # cả phố tối/sáng theo đèn
        k = NHAY[int(t * 11) % len(NHAY)]
        for L in m.DEN["nang"]:
            L.energy *= 0.25 + 0.75 * k
    nhin, xon = em(t, 44.5, 45.3), em(t, 46.6, 47.2) * (1 - em(t, 50.0, 50.8))
    for j, ten in enumerate(m.DAN_C07):
        arm = m.NV[ten].goc
        x, y = arm.location.x, arm.location.y
        lx, ly = (-1.9, 10.6) if j % 2 == 0 else (3.5, 11.6)
        e = nhin * (1 - 0.6 * em(t, 46.8 + 0.2 * j, 47.6 + 0.2 * j))
        arm.rotation_euler.z = goc_gan(arm.rotation_euler.z, nen.heading_tu(lx - x, ly - y), 0.85 * e)
        cong(arm, "dau", 16.0 * e, 14.0 * math.sin(2 * math.pi * 0.8 * t + j * 1.7) * xon)
        cong(arm, "tay_tren.R", (22.0 * math.sin(2 * math.pi * 1.1 * t + j * 2.3)) * xon)
        cong(arm, "tay_tren.L", (18.0 * math.sin(2 * math.pi * 0.9 * t + j)) * xon)

    du = m.NV["duong"].goc
    ha, xoay, di = em(t, 50.0, 50.8), em(t, 50.8, 51.6), doan(t, 51.45, c["ket_thuc"])
    rot = lay(du)
    dat_dang(du, tron(rot, ghi(rot, tay_tren_R=(5, 0, -12), tay_duoi_R=(24, 0, 0), dau=(2, 0, 0)), ha))
    dich = nen.heading_tu(0.35, 1.0)
    du.rotation_euler.z = goc_gan(du.rotation_euler.z, dich, xoay)
    du.location = (du.location.x + 0.45 * di, du.location.y + 1.30 * di, 0.0)
    if di > 0:
        s = math.sin(2 * math.pi * 1.6 * (t - 51.45))
        cong(du, "dui.R", 26.0 * s)
        cong(du, "dui.L", -26.0 * s)
        cong(du, "cang.R", -18.0 * max(0.0, -s))
        cong(du, "cang.L", -18.0 * max(0.0, s))
        cong(du, "tay_tren.L", 18.0 * s)
    m.KL_GOC.location = duoi(du, "R") + Vector((0.0, 0.0, 0.24))


# ------------------------------------------------------------ C10: bàn tay hạ xuống chạm khuy, máy đẩy về vết trầy
def c10(m, c, u, t):
    du = m.NV["duong"].goc
    ab = m.th(49) + math.radians(2.5)
    b = Vector((4.05 * math.cos(ab), 4.05 * math.sin(ab), m.z_bac(49)))
    rh = Vector((math.cos(ab), math.sin(ab), 0.0))
    if "c10" not in NHO:
        ben = next(o.name.split(".")[0][4] for o in du.children_recursive
                   if o.type == "MESH" and o.name.split(".")[0] in ("tay_R", "tay_L") and not o.hide_render)
        nen_ = lay(du)
        ds = []
        dich = (-rh * 0.20 + Vector((0, 0, 0.46)), -rh * 0.09 + Vector((0, 0, 0.13)), -rh * 0.10 + Vector((0, 0, 0.22)))
        for off in dich:
            sol, sai = chung.giai_tay(du, ben, nen_, b + off)
            print("C10 v2 tay %s sai %.3f m" % (ben, sai), flush=True)
            r = dict(nen_)
            r.update(sol)
            ds.append(r)
        NHO["c10"] = (ben, ds, dich)
    ben, (cao, cham, nhac), dich = NHO["c10"]
    ha, nang = em(t, 63.8, 66.4), em(t, 67.3, 68.1)
    rot = tron(tron(cao, cham, ha), nhac, nang)
    dat_dang(du, rot)
    bpy.context.view_layer.update()
    muc = b + dich[0].lerp(dich[1], ha).lerp(dich[2], nang)
    du.location = Vector(du.location) + (muc - duoi(du, ben))
    bpy.context.view_layer.update()
    cam = nen.SC.camera
    cam0 = Vector(cam.location)
    f = Vector((math.cos(ab), math.sin(ab), 0.0))
    tam0 = b + Vector((0.0, 0.0, 0.01)) + f * 0.10
    a2 = m.th(49) + math.radians(4.5)
    vet = Vector((4.45 * math.cos(a2), 4.45 * math.sin(a2), m.z_bac(49)))
    day = em(t, 67.4, 70.3)
    creep = 0.05 * doan(t, c["bat_dau"], 67.4)
    may(cam0.lerp(tam0, creep).lerp(vet, 0.20 * day), tam0.lerp(vet, 0.70 * day), cam.data.lens)


# ------------------------------------------------------------ C16: cụ già quay tay quay đúng vòng tròn, bỏ tấm kính chắn đầu
def c16(m, c, u, t):
    L = m.LONG[5]
    e = m.NV["cu5"].goc
    got_toc(e)
    if "c16" not in NHO:
        an = []
        for o in bpy.data.objects:
            if o.type == "MESH" and any((o.location - L["p"](0, 1.6, z)).length < 0.05 for z in (1.7, 3.4)):
                an.append(o)
        for dr in (-1.6, 1.6):
            an += [o for o in bpy.data.objects if o.type == "MESH" and (o.location - L["p"](dr, 1.6, 1.7)).length < 0.05]
        nan_ = []
        for i in range(2):
            o = nen.thanh("v2_nan", (0, 0, 0), (0, 0, 1), 0.035, m.hx("#B8963F"))
            nan_.append(o)
            THEM.setdefault("C16", []).append(o)
        e.location = L["p"](0.04, 0.0, 0.1)
        goc_rot = [{"than": (-22 + 5 * math.sin(k * math.pi / 8), 0, 0), "dau": (14, 0, 0)} for k in range(16)]
        dich = [L["p"](0.52 + 0.22 * math.cos(k * math.pi / 8), 0.22, 1.0 + 0.22 * math.sin(k * math.pi / 8)) for k in range(16)]
        tot = None
        for ben in ("R", "L"):
            kq = [chung.giai_tay(e, ben, chung.goc_hop(goc_rot[k]), dich[k]) for k in range(16)]
            lon = max(s for _, s in kq)
            print("C16 v2 tay %s sai lon nhat %.3f m" % (ben, lon), flush=True)
            if tot is None or lon < tot[0]:
                tot = (lon, ben, [dict(g, **s) for g, (s, _) in zip(goc_rot, kq)])
        NHO["c16"] = (an, nan_, tot[2])
    an, nan_, ds = NHO["c16"]
    for o in an:
        o.hide_render = o.hide_viewport = True
    tgt = L["p"](0.25, 0.0, 1.30)
    may(L["p"](1.12 - 0.12 * u, 2.55, 2.05), tgt, 36)
    m.DEN["face"].data.energy *= 0.6
    nen.SC.view_settings.exposure = -0.15
    m.DEN["face"].location = L["p"](1.1, 2.3, 2.2)
    m.DEN["face"].rotation_euler = (tgt - m.DEN["face"].location).to_track_quat("-Z", "Y").to_euler()
    psi = -2 * math.pi * 0.7 * (t - c["bat_dau"])
    e.location = L["p"](0.04, 0.0, 0.1)
    q = (psi / (2 * math.pi) * 16) % 16
    k = int(q)
    rot = tron(ds[k], ds[(k + 1) % 16], q - k)
    f = Vector((-math.sin(e.rotation_euler.z), math.cos(e.rotation_euler.z), 0.0))
    ve_may = L["p"](1.0, 2.55, 2.0) - e.location
    ben_may = 1.0 if f.x * ve_may.y - f.y * ve_may.x > 0 else -1.0                # máy ở bên trái (+) hay phải (-) cụ
    rot["dau"] = (8, 38 * ben_may, 0)
    dat_dang(e, rot)
    tam = L["p"](0.52, 0.34, 1.0)
    vong = lambda a: L["p"](0.52 + 0.28 * math.cos(a), 0.34, 1.0 + 0.28 * math.sin(a))
    L["grip"].location = L["p"](0.52 + 0.24 * math.cos(psi), 0.26, 1.0 + 0.24 * math.sin(psi))
    for i, o in enumerate(nan_):
        a = psi + i * math.pi / 2
        thanh_dat(o, vong(a), tam * 2 - vong(a), 0.04)


def c16_tra():
    if "c16" in NHO:
        for o in NHO["c16"][0]:
            o.hide_render = o.hide_viewport = False


# ------------------------------------------------------------ C18: bớt cháy áo Thị trưởng, vai ông có nhịp thở
def c18(m, c, u, t, cong):
    for o in m.DEN["phu"]:
        o.data.energy *= {"thau_kinh": 0.50, "chinh_tren": 0.45}.get(o.name, 1.0)
    m.DEN["face"].data.energy *= 0.6
    nen.SC.view_settings.exposure = -0.12
    for ds in m.TRAM["que_ds"].values():                                # cần cầu dao ngoài khung: ẩn để vai ông không xuyên cần
        for o in ds:
            o.hide_render = o.hide_viewport = True
    ong = m.NV["ong"].goc
    got_toc(ong)
    s = math.sin(2 * math.pi * 0.42 * t)
    cong(ong, "than", 0.6 * s, 3.5 * math.sin(2 * math.pi * 0.17 * t))
    cong(ong, "dau", 3.0 * s, 4.0 * math.sin(2 * math.pi * 0.23 * t))


# ------------------------------------------------------------ C19: nhìn khe cửa, lùi máy, nắm cần và kéo sập đúng tiếng "Rầm"
T_KEO, T_RAM = 123.78, 124.18


def c19(m, c, u, t):
    ong = m.NV["ong"].goc
    got_toc(ong)
    g = m.TRAM["goc"]
    if "c19" not in NHO:
        que = nen.thanh("v2_que", (0, 0, 0), (0, 0, 1), 0.11, m.hx("#8A5530"), cha=g)
        nam = m.khoi((0, 0, 0), (0.50, 0.10, 0.10), "#B8963F", cha=g, rough=0.4)
        THEM.setdefault("C19", []).extend((que, nam))
        truc = Vector((1.05, 0.30, 0.50))
        dai, a_len, a_xuong = 1.22, math.radians(31), math.radians(8)
        cb = lambda k: truc + Vector((-dai * math.cos(a_len + (a_xuong - a_len) * k), 0.0,
                                      dai * math.sin(a_len + (a_xuong - a_len) * k)))
        f, r = m.co_so(m.CD["hg"])
        cua = m.W(0.0, -15.5, 1.5) - m.CD["o"]
        yaw = -58 if f.x * cua.y - f.y * cua.x > 0 else 58
        dang = []
        for k, than in ((0.0, -10), (1.0, -34)):
            rot = {"than": (than, 0, 0), "dau": (6, yaw, 0)}
            p = cb(k)
            for ben, dx in (("R", 1.0), ("L", -1.0)):
                sol, sai = chung.giai_tay(ong, ben, chung.goc_hop(rot), m.tram_the_gioi(dx * 0.2, p.y, p.z))
                rot.update(sol)
                print("C19 v2 k=%.0f tay %s sai %.3f m" % (k, ben, sai), flush=True)
            dang.append(rot)
        NHO["c19"] = (que, nam, truc, cb, dang, yaw)
    que, nam, truc, cb, dang, yaw = NHO["c19"]
    for ds in m.TRAM["que_ds"].values():
        for o in ds:
            o.hide_render = o.hide_viewport = True
    k = doan(t, T_KEO, T_RAM) ** 2
    p = cb(k)
    thanh_dat(que, truc, p, 0.11)
    nam.location = p
    rot = tron(dang[0], dang[1], k)
    ve = em(t, 122.45, 123.2)                                             # quay đầu khỏi khe cửa về phía cần
    rot["dau"] = (6 + 2 * ve, yaw * (1 - 0.62 * ve), 0)
    dat_dang(ong, rot)
    bpy.context.view_layer.update()
    O = m.CD["o"]
    f, r = m.co_so(m.CD["hg"])
    n = chung.diem_xuong(ong, "dau", chung.goc_hop(dang[0]), dau=True)
    gan = (n + f * 2.0 - r * 0.45 + Vector((0, 0, 0.12)), n + f * 0.15 + Vector((0, 0, 0.06)), 45.0)
    xa = (O + f * 3.3 - r * 0.7 + Vector((0, 0, 1.85)), O + r * 0.10 + Vector((0, 0, 0.82)), 28.0)
    e = em(t, 121.5, 122.9)
    vt, tam, lens = gan[0].lerp(xa[0], e), gan[1].lerp(xa[1], e), gan[2] + (xa[2] - gan[2]) * e
    rung = max(0.0, 1.0 - (t - T_RAM) / 0.3) if t >= T_RAM else 0.0
    lac = Vector((0, 0, 0.045 * rung * math.sin(t * 90)))
    may(vt + lac, tam + lac * 2, lens)
    den("C19", "v2_toe", "POINT", "#FF7A3C", 420.0 * rung, tuple(m.tram_the_gioi(p.x, p.y - 0.4, p.z + 0.1)))
    if t > 122.0:
        m.DEN["face"].location = vt + Vector((0, 0, 0.35))


# ------------------------------------------------------------ C20: viền sáng cho tháp tối, bảng số tụt nhanh 126,2 -> 127,0
def c20(m, c, u, t):
    sang = 1.0 if t >= c["su_kien"].get("tat_den", c["bat_dau"]) else 0.3
    den("C20", "v2_vien_sau", "SUN", "#8FB0FF", 2.2 * sang, (0, 0, 30), huong_toi=(0.85, -0.35, -0.40))
    den("C20", "v2_vien_trai", "SUN", "#5C78D8", 0.55 * sang, (0, 0, 30), huong_toi=(-0.75, 0.55, -0.35))
    nut = nen.SC.world.node_tree.nodes.get("Background")
    if nut is not None:
        NHO.setdefault("c20_troi", (nut, nut.inputs["Strength"].default_value))
        nut.inputs["Strength"].default_value = NHO["c20_troi"][1] * 1.7
    so = int(round(1000 * (1 - em(t, 126.2, 127.0))))
    m.h1.BANG_SO.data.body = str(so)
    m.h1.BANG_SO.data.materials[0] = nen.mat(m.hx(m.h1.SO_SANG), rough=0.5, emit=2.4)
    e = em(t, 125.55, 126.3)                                              # đẩy vào bảng số để đọc rõ cú tụt
    may((0.0, -7.0 + 1.6 * doan(t, c["bat_dau"], c["ket_thuc"]), 1.4),
        Vector((0.0, 22.0, 14.0)).lerp(Vector((0.0, 13.2, 6.9)), e), 20 + 22 * e)


def c20_tra():
    if "c20_troi" in NHO:
        nut, goc = NHO["c20_troi"]
        nut.inputs["Strength"].default_value = goc


# ------------------------------------------------------------ C25: chạy sát ông, đặt kính vào tay, ông xoa đầu, cùng ngước lên
def c25(m, c, u, t, cong):
    du, ong = m.NV["duong"].goc, m.NV["ong"].goc
    got_toc(ong)
    d1, o1 = lay(du), lay(ong)                                            # dáng trao kính đã duyệt
    h_du, h_ong = duoi(du, "R"), {b: duoi(ong, b) for b in "RL"}
    giu = min("RL", key=lambda b: (h_ong[b] - h_du).length)
    d0 = ghi(d1, tay_tren_R=(14, 0, -12), tay_duoi_R=(78, 0, 0), than=(-3, 0, 0), dau=(0, -30, 0))
    o0 = dict(o1)
    o0["tay_tren." + giu], o0["tay_duoi." + giu] = (6, 0, -18 if giu == "R" else 18), (10, 0, 0)
    o0["dau"] = (2, 20, 0)
    dat_tay = em(t, 159.55, 160.6)
    rot_d, rot_o = tron(d0, d1, dat_tay), tron(o0, o1, em(t, 159.8, 160.7))

    den_noi = em(t, 158.1, 159.35)
    x0, x1 = -1.02, du.location.x
    du.location.x = x0 + (x1 - x0) * den_noi
    du.rotation_euler.z = goc_gan(nen.heading_tu(1.0, -0.35), du.rotation_euler.z, em(t, 158.9, 159.5))

    tha = em(t, 161.55, 162.1)                                            # Dương rút tay về, cúi đầu cho ông xoa
    rot_d = tron(rot_d, ghi(rot_d, tay_tren_R=(8, 0, -14), tay_duoi_R=(16, 0, 0), dau=(-24, -18, 0), than=(-22, 0, 0)), tha)
    xd = em(t, 161.85, 162.35) * (1 - em(t, 163.15, 163.75))              # ông đưa tay lên xoa đầu
    ngoc = em(t, 163.2, 164.2)
    rot_d = tron(rot_d, ghi(rot_d, dau=(17, -14, 0), than=(2, 0, 0)), ngoc)
    ong.location.x -= 0.10 * em(t, 161.6, 162.2)
    if xd > 0:
        if "c25" not in NHO:
            dd = ghi(d1, tay_tren_R=(8, 0, -14), tay_duoi_R=(16, 0, 0), dau=(-24, -18, 0), than=(-22, 0, 0))
            giu_x = du.location.x, ong.location.x
            du.location.x, ong.location.x = x1, giu_x[1] if t >= 162.2 else o_x(m)
            dinh = chung.diem_xuong(du, "dau", chung.goc_hop(dd), dau=False)
            nen_o = ghi(o1, than=(-4, 0, -10 if giu == "R" else 10), dau=(2, 36, 0))
            muc = dinh + Vector((0.16, -0.08, -0.04))
            sol, sai = chung.giai_tay(ong, giu, chung.goc_hop(nen_o), muc)
            lech = muc - chung.diem_duoi(ong, giu, chung.goc_hop(dict(nen_o, **sol)))     # phần tay chưa với tới: nhích cả người
            du.location.x, ong.location.x = giu_x
            print("C25 v2 xoa dau lech con lai (x, y, z) %s" % (tuple(round(v, 3) for v in lech),), flush=True)
            NHO["c25_lech"] = Vector((lech.x, lech.y, 0.0))
            nen_o.update(sol)
            print("C25 v2 xoa dau tay %s sai %.3f m" % (giu, sai), flush=True)
            NHO["c25"] = nen_o
        rot_o = tron(rot_o, NHO["c25"], xd)
        ong.location = Vector(ong.location) + NHO["c25_lech"] * xd
    rot_o = tron(rot_o, ghi(rot_o, dau=(18, 14, 0)), ngoc)
    ha_tay = em(t, 163.2, 163.9)                                          # xoa xong ông buông tay xuống
    if ha_tay > 0:
        nghi = dict(rot_o)
        nghi["tay_tren." + giu], nghi["tay_duoi." + giu] = (8, 0, -18 if giu == "R" else 18), (14, 0, 0)
        rot_o = tron(rot_o, nghi, ha_tay)
    dat_dang(du, rot_d)
    dat_dang(ong, rot_o)
    if xd > 0.9:
        cong(ong, "tay_duoi." + giu, 9.0 * math.sin(2 * math.pi * 2.0 * t))
    if 0.0 < den_noi < 1.0:
        s = math.sin(2 * math.pi * 2.2 * t)
        cong(du, "dui.R", 30.0 * s)
        cong(du, "dui.L", -30.0 * s)
        cong(du, "cang.R", -22.0 * max(0.0, -s))
        cong(du, "cang.L", -22.0 * max(0.0, s))
    hg = ong.rotation_euler.z
    nguc = Vector(ong.location) + Vector((-math.sin(hg), math.cos(hg), 0.0)) * 0.30 + Vector((0.0, 0.0, 1.02))
    kinh = duoi(du, "R").lerp(duoi(ong, giu), em(t, 160.95, 161.45)) + Vector((0.0, 0.0, 0.24))
    m.h1.KL_GOC.location = kinh.lerp(nguc, em(t, 161.55, 162.0))                  # ông cất kính vào trước ngực áo


def o_x(m):
    """Vị trí x của ông trong lúc xoa đầu (đã nhích lại gần 0,10 m)."""
    return 0.30


# ------------------------------------------------------------ cửa vào
def tra_canh(ma, m, hoi):
    """Gọi đầu mỗi khung, trước khi đặt pose: trả lại những gì cảnh khác đã đổi."""
    an_them(ma)
    if ma != "C06":
        c06_tra(m)
    if ma != "C16":
        c16_tra()
    if ma != "C20":
        c20_tra()


def sua(ma, m, c, u, t, cong, buoc_di):
    if ma == "C01":
        c01(m, c, u, t)
    elif ma == "C04":
        c04(m, c, u, t)
    elif ma == "C06":
        c06(m, c, u, t, cong)
    elif ma == "C07":
        c07(m, c, u, t, cong, buoc_di)
    elif ma == "C10":
        c10(m, c, u, t)
    elif ma == "C16":
        c16(m, c, u, t)
    elif ma == "C18":
        c18(m, c, u, t, cong)
    elif ma == "C19":
        c19(m, c, u, t)
    elif ma == "C20":
        c20(m, c, u, t)
    elif ma == "C25":
        c25(m, c, u, t, cong)
    elif ma in ("C24", "C26") and "ong" in m.NV:
        got_toc(m.NV["ong"].goc)
    bpy.context.view_layer.update()
