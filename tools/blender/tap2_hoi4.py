"""Tập 2 "Tháp Ánh Sáng Của Người Bất Tử": Hồi 4, quảng trường lúc bình minh (quang_truong_binh_minh) và cụm C21–C26.
Tái dùng bối cảnh quảng trường + Tháp Ánh Sáng của tap2_hoi1 (hàm dựng); tháp tắt hẳn phát sáng và sẫm đen.
Ánh sáng: anh_sang_ro "DEM_XANH" (C21, tắt sạch đèn đỉnh tháp và đèn đường) và "BINH_MINH" (C22–C26).

blender -b --factory-startup --python-exit-code 1 -P tap2_hoi4.py -- --ra <thư mục> \
        [--canh C21,...,C26] [--u 0,1] [--res 540x960] [--mau 16] [--kiem] [--luu-blend] [--luoi] [--cam x,y,z,tx,ty,tz,lens]
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import anh_sang_ro as AS
import check_intersect
import check_safe_frame
import dang_duong
import goc_pho_ro as pho
import lookdev_ro
import nen
import tap2_chung as chung
import tap2_hoi1 as h1
import tap2_hoi2 as h2
import tap2_hoi3 as h3
from dien_xuat import dat_dang, dat_mat, dien

hx = pho.hx
khoi = h2.khoi
dat_vi_tri, tail_tay, cam_nhin, huong = h2.dat_vi_tri, h2.tail_tay, h2.cam_nhin, h2.huong
rnd = random.Random(21)

NV = {}
DEN = {}
WORLD = {}
SAO = []
EXT = []
N_DAN = 14                          # dân làng dùng trong Hồi 4 (tap2_chung.TRANG_PHUC dan0..dan13)
CUONG_TRANG = 1.0                   # nhân mọi đèn BINH_MINH (chỉnh nhanh)


# ------------------------------------------------------------ tháp sẫm đen, tắt phát sáng
def lam_toi_vat_lieu(vat_thap, vat_khac, k=0.30):
    """Nhân màu của vật liệu chỉ dùng cho tháp với k (sẫm đen). Vật liệu dùng chung với vật khác thì giữ nguyên."""
    dung_khac = {s.material for o in vat_khac if o.type in ("MESH", "FONT", "CURVE") for s in o.material_slots if s.material}
    xong = set()
    for o in vat_thap:
        if o.type not in ("MESH", "FONT", "CURVE"):
            continue
        for s in o.material_slots:
            m = s.material
            if not m or m in xong or m in dung_khac or not m.use_nodes:
                continue
            xong.add(m)
            b = m.node_tree.nodes.get("Principled BSDF")
            if b is None:
                continue
            b.inputs["Emission Strength"].default_value = 0.0
            ci = b.inputs["Base Color"]
            if ci.links:
                src = ci.links[0].from_socket
                mx = m.node_tree.nodes.new("ShaderNodeMix")
                mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
                mx.inputs[0].default_value = 1.0
                mx.inputs[7].default_value = (k, k, k * 1.15, 1.0)
                m.node_tree.links.new(src, mx.inputs[6])
                m.node_tree.links.new(mx.outputs[2], ci)
            else:
                c = ci.default_value
                ci.default_value = (c[0] * k, c[1] * k, c[2] * k * 1.15, 1.0)


def tat_phat_sang_ngoai(vat_ngoai, bo_qua):
    """Tắt hẳn Emission mọi vật liệu của cảnh ngoài (cửa sổ, đèn cột, đỉnh tháp, hạt trên cùng), trừ bảng số."""
    ms = set()
    for o in vat_ngoai:
        if o.type not in ("MESH", "FONT", "CURVE") or o in bo_qua:
            continue
        for s in o.material_slots:
            m = s.material
            if m and m.use_nodes:
                b = m.node_tree.nodes.get("Principled BSDF")
                if b is not None and b.inputs["Emission Strength"].default_value > 0.0:
                    ms.add(m)
    for m in ms:
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
    for bong, ld in h1.LAMP:
        ld.energy = 0.0


def dat_bang_so(chu, sang):
    h1.BANG_SO.data.body = chu
    h1.BANG_SO.data.materials[0] = nen.mat(hx(h1.SO_SANG), rough=0.5, emit=sang)


# ------------------------------------------------------------ hai cánh cửa đá mở tung sang hai bên cổng
CUA_RONG = []


def tao_cua_mo():
    """Hai cánh cửa đá mở tung áp sát mặt trước hai trụ cổng (đọc rõ từ chính diện), tấm đá sẫm, nẹp sắt, đinh tán đồng."""
    y = h1.MAT_CONG - 1.06
    for s_ in (-1, 1):
        cx = s_ * 1.90
        CUA_RONG.append(khoi((cx, y, 1.6), (1.24, 0.2, 3.2), "#3A4458", rough=0.75))
        for z in (0.55, 1.6, 2.65):
            CUA_RONG.append(khoi((cx, y - 0.11, z), (1.12, 0.07, 0.16), "#20242C", rough=0.5))
        for z in (0.55, 2.65):
            for dx in (-0.4, 0.0, 0.4):
                CUA_RONG.append(khoi((cx + dx, y - 0.16, z), (0.10, 0.05, 0.10), "#B8963F", rough=0.4))
        CUA_RONG.append(khoi((cx - s_ * 0.30, y - 0.14, 1.55), (0.16, 0.07, 0.30), "#B8963F", rough=0.4))


def dat_cua(mo):
    """mo = 0: cổng đóng (hai cánh gốc); mo > 0: hai cánh cửa mở tung sang hai bên."""
    h1.dat_cua(0.0 if mo <= 0 else 1.0)
    for o in h1.CUA:
        o.hide_render = o.hide_viewport = mo > 0
    for o in CUA_RONG:
        o.hide_render = o.hide_viewport = mo <= 0


def lam_diu_kinh():
    """Kính lúp đồng nứt như C04: mặt kính xanh nhạt #B8D8E8, mờ nhẹ, không loá trắng (giảm phản chiếu, tăng nhám)."""
    for o in h1.KL_VAT:
        if o.type != "MESH" or not o.material_slots:
            continue
        m = o.material_slots[0].material
        b = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
        if b is None:
            continue
        if "kinh_lup_kinh" in o.name:
            b.inputs["Roughness"].default_value = 0.40
            b.inputs["Specular IOR Level"].default_value = 0.10
            b.inputs["Alpha"].default_value = 0.55
        elif "kinh_lup_vien" in o.name or "kinh_lup_can" in o.name:
            b.inputs["Roughness"].default_value = 0.60
            b.inputs["Specular IOR Level"].default_value = 0.20


# ------------------------------------------------------------ sao trời
def tao_sao(n=260):
    for i in range(n):
        az = rnd.uniform(0, 2 * math.pi)
        el = math.radians(rnd.uniform(28, 86))
        r = 220.0
        p = Vector((r * math.cos(el) * math.cos(az), r * math.cos(el) * math.sin(az) + 8.0, r * math.sin(el)))
        s = rnd.uniform(0.9, 1.7)
        o = khoi(tuple(p), (s, s, s), "#EAF1FF", kind="cau", emit=rnd.uniform(5.0, 9.0), rough=0.5)
        SAO.append(o)


# ------------------------------------------------------------ ánh sáng
def anh_sang():
    sc = nen.SC
    truoc = set(bpy.data.objects)
    AS.ap_dung("DEM_XANH", cuong_do=1.0, troi_cuong=1.0, tam=(0.0, 4.0, 0.0), scene=sc)
    WORLD["dem"] = sc.world
    dem = [o for o in bpy.data.objects if o not in truoc and o.type == "LIGHT"]
    truoc = set(bpy.data.objects)
    AS.ap_dung("BINH_MINH", cuong_do=CUONG_TRANG, troi_cuong=1.0, tam=(0.0, 4.0, 0.0), scene=sc)
    WORLD["sang"] = sc.world
    sang = [o for o in bpy.data.objects if o not in truoc and o.type == "LIGHT"]
    L = bpy.data.lights.new("mat_ngoai", "AREA")                       # bù sáng ấm cho khuôn mặt ở cận cảnh
    L.color, L.energy, L.shape, L.size, L.size_y = hx("#FFE2C0"), 300.0, "RECTANGLE", 1.6, 1.6
    o = bpy.data.objects.new("mat_ngoai", L)
    sc.collection.objects.link(o)
    for o_ in dem + sang:
        o_.data["e0"] = o_.data.energy
    L["e0"] = 300.0
    DEN.update(dem=dem, sang=sang, bu=o)


def dat_den(ma, cam, muc_tieu, dem_k=1.0, sang_k=1.0, bu=0.0):
    toi = ma == "C21"
    for o in DEN["dem"]:
        o.data.energy = o.data["e0"] * (dem_k if toi else 0.0)
    for o in DEN["sang"]:
        o.data.energy = 0.0 if toi else o.data["e0"] * sang_k
    DEN["bu"].data.energy = DEN["bu"].data["e0"] * bu
    DEN["bu"].location = Vector(cam) + Vector((0.0, 0.0, 0.3))
    DEN["bu"].rotation_euler = huong(Vector(muc_tieu) - DEN["bu"].location)
    sc = nen.SC
    sc.world = WORLD["dem"] if toi else WORLD["sang"]
    sc.view_settings.exposure = 0.0


# ------------------------------------------------------------ nhân vật
def tao_nguoi():
    """Dàn nhân vật Hồi 4 dựng mới hoàn toàn (tap2_chung.TRANG_PHUC): Dương, ông nội, 3 cụ già mỗi cụ một màu, 14 dân làng."""
    NV["duong"] = chung.nguoi("duong", (0.0, -60.0, 0.0), 0.0, "duong_dung")
    dien(NV["duong"].goc, "duong", "binh_thuong")
    NV["ong"] = chung.nguoi("ong_noi", (0.0, -60.0, 0.0), 0.0, "duong_di_bo")
    dien(NV["ong"].goc, "ong_cu", "binh_thuong", giu_dang=True)
    for i in range(3):
        NV["cu%d" % i] = chung.nguoi("cu%d" % i, (0.0, -60.0, 0.0), 0.0, "duong_di_bo")
        dien(NV["cu%d" % i].goc, NV["cu%d" % i].ma, "binh_thuong", giu_dang=True)
    for k in range(N_DAN):
        n = chung.nguoi("dan%d" % k, (0.0, -60.0, 0.0), 0.0, "duong_dung", cao=chung.TRANG_PHUC["dan%d" % k]["cao"] * rnd.uniform(0.97, 1.03))
        dien(n.goc, n.ma, "binh_thuong")
        NV["dan%d" % k] = n
    lookdev_ro.min_nhua([n.goc for n in NV.values()])


def hien_nv(ds):
    for k, n in NV.items():
        h2.hien(n.goc, k in ds)


def tay_dua(arm, nam, rot, muc):
    """Giải tay `nam` ('R'/'L') chạm điểm `muc`; trả sai lệch (m) và cập nhật dáng."""
    sol, sai = chung.giai_tay(arm, nam, chung.goc_hop(rot), muc)
    rot.update(sol)
    return sai


# ------------------------------------------------------------ các cảnh
def pose_c21(u):
    """Số tụt về 0: quảng trường tối mờ, bảng số "0" yếu ớt, dân làng ôm nhau hoảng hốt cùng ngước lên trời."""
    cum = [(-3.6, 4.2), (-2.75, 4.0), (-1.1, 6.2), (-0.25, 6.4), (1.6, 4.6), (2.45, 4.4),
           (3.9, 7.2), (4.75, 7.0), (-4.2, 8.0), (-3.35, 8.3), (0.6, 9.2), (1.45, 9.0)]
    ch = {"tay_tren.R": (55, 0, -35), "tay_duoi.R": (75, 0, 0), "tay_tren.L": (55, 0, 35), "tay_duoi.L": (75, 0, 0),
          "dau": (30, 0, 0), "than": (-4, 0, 0)}
    for i, (x, y) in enumerate(cum):
        n = NV["dan%d" % i]
        dat_vi_tri(n.goc, (x, y, 0.0), math.pi + rnd.uniform(-0.18, 0.18))
        dien(n.goc, n.ma, "hoang" if i % 2 else "ngac_nhien")
        dat_dang(n.goc, ch)
    dat_bang_so("0", 0.15)
    dat_cua(0.0)
    cam = Vector((0.0, -1.6, 1.4))
    cam_nhin(cam, (0.2, 10.0, 3.0), 22)
    return dict(cam=cam, tgt=Vector((0, 5, 1.5)), dem_k=0.45)


def pose_c22(u):
    """Bầu trời sao và bình minh thật: ngước cao qua mái nhà, trời cam hồng ấm, sao ở phần trời cao."""
    dat_bang_so("0", 0.0)
    dat_cua(0.0)
    cam = Vector((-2.5, 1.0, 1.2))
    cam_nhin(cam, (0.4, 9.0, 7.0), 16)
    return dict(cam=cam, tgt=Vector((0.4, 9, 12)))


def pose_c23(u):
    """Dân làng vỡ òa: trung cận ba khuôn mặt ngỡ ngàng hạnh phúc dưới nắng sớm."""
    ds = (("dan0", "vui", -0.62, 4.0, -6), ("dan1", "cuoi_tit", 0.0, 3.8, 0), ("dan6", "vui", 0.62, 4.1, 6))
    for ten, mat, x, y, ng in ds:
        n = NV[ten]
        dat_vi_tri(n.goc, (x, y, 0.0), math.pi + math.radians(ng) * 0.2)
        dien(n.goc, n.ma, "cuoi_lon")
        dat_mat(n.goc, n.ma, mat)
        dat_dang(n.goc, {"dau": (-2, ng, 0), "than": (2, 0, 0), "tay_tren.R": (14, 0, -22), "tay_tren.L": (14, 0, 22)})
    dat_bang_so("0", 0.0)
    dat_cua(0.0)
    cam = Vector((0.0, -0.20, 1.55))                                   # lùi máy ~10% (3,8 m -> 4,2 m) để hai người rìa không bị cắt mặt
    cam_nhin(cam, (0.0, 4.0, 1.5), 42)
    return dict(cam=cam, tgt=Vector((0, 4, 1.55)), bu=0.9)


def pose_c24(u):
    """Cổng mở đoàn tụ (đối xứng C06): hai cánh cửa đá mở tung, ông nội cùng các cụ già bước ra, dân làng chạy ùa lên."""
    chay = [(-3.8, 5.5), (-2.5, 7.0), (-1.9, 5.6), (1.9, 7.5), (2.7, 5.8), (3.9, 7.2), (-3.0, 9.0), (2.4, 9.2)]   # chừa khoảng giữa cho ông và các cụ
    for i, (x, y) in enumerate(chay):
        n = NV["dan%d" % i]
        y2 = y + 0.5 * u
        dat_vi_tri(n.goc, (x, y2, 0.0), 0.0 + rnd.uniform(-0.12, 0.12))
        dien(n.goc, n.ma, "cuoi_lon")
        dat_dang(n.goc, {"than": (-14, 0, 0), "tay_tren.R": (-40, 0, -10), "tay_tren.L": (45, 0, 10), "dui.R": (30, 0, 0),
                         "cang.R": (-35, 0, 0), "dui.L": (-18, 0, 0), "dau": (6, 0, 0)})
    dat_vi_tri(NV["ong"].goc, (0.0, 10.4 - 0.4 * u, 0.0), math.pi)
    dien(NV["ong"].goc, "ong_cu", "cuoi_nua", giu_dang=True)
    for i, (x, y) in enumerate(((-1.15, 11.1), (1.15, 11.2), (0.1, 11.15))):
        dat_vi_tri(NV["cu%d" % i].goc, (x, y - 0.4 * u, 0.0), math.pi + (0.08 if i == 1 else -0.06))
        dien(NV["cu%d" % i].goc, NV["cu%d" % i].ma, "cuoi_nua", giu_dang=True)
    dat_bang_so("0", 0.0)
    dat_cua(1.0)
    cam = Vector((0.0, 1.8, 1.1))
    cam_nhin(cam, (0.0, 13.0, 2.6), 24)
    return dict(cam=cam, tgt=Vector((0, 10, 1.4)))


def pose_c25(u):
    """Trao lại kính lúp (đối xứng C04–C05): hai ông cháu quay 3/4 về phía máy dưới nắng sớm; Dương cười hạnh phúc đặt kính vào tay ông."""
    du, ong = NV["duong"].goc, NV["ong"].goc
    dat_vi_tri(du, (-0.40, 5.5, 0.0), nen.heading_tu(1.0, -0.9))
    dat_vi_tri(ong, (0.40, 5.5, 0.0), nen.heading_tu(-1.0, -0.9))
    dat_mat(du, "duong", "cuoi_tit")
    dien(ong, "ong_cu", "cuoi_nua")
    rot_d = {"than": (-8, 0, 0), "dau": (0, -42, 0)}                 # đầu quay vào nhau (3/4 về máy), tóc đỏ không che mặt
    rot_o = {"than": (-6, 0, 0), "dau": (4, 42, 0)}
    dat_dang(du, rot_d)
    dat_dang(ong, rot_o)
    bpy.context.view_layer.update()
    H = Vector((0.0, 5.0, 1.0))
    sai_d = tay_dua(du, "R", rot_d, H)
    dat_dang(du, rot_d)
    bpy.context.view_layer.update()
    h_d = tail_tay(du, "tay_duoi.R")
    best = None
    for ben in ("R", "L"):
        r0 = dict(rot_o)
        sol, sai = chung.giai_tay(ong, ben, chung.goc_hop(r0), h_d + Vector((0.07, 0.0, -0.05)))
        if best is None or sai < best[0]:
            best = (sai, ben, sol)
    rot_o.update(best[2])
    dat_dang(ong, rot_o)
    print("C25 tay Duong sai %.3f m, tay ong %s sai %.3f m" % (sai_d, best[1], best[0]), flush=True)
    bpy.context.view_layer.update()
    h1.KL_GOC.location = tail_tay(du, "tay_duoi.R") + Vector((0.0, 0.0, 0.24))
    for o in h1.KL_VAT:
        o.hide_render = o.hide_viewport = False
    dat_bang_so("0", 0.0)
    dat_cua(1.0)
    cam = Vector((0.0, 1.3, 1.5))
    cam_nhin(cam, (0.0, 5.5, 1.42), 40)
    return dict(cam=cam, tgt=Vector((0, 5.5, 1.5)), bu=0.9)


def pose_c26(u):
    """Cảnh kết đóng vòng (đối xứng ngược C01): lùi rộng, nâng cao; hai ông cháu nắm tay giữa quảng trường đông vui; tháp tối đen nhỏ phía sau."""
    du, ong = NV["duong"].goc, NV["ong"].goc
    dat_vi_tri(du, (0.55, -1.0, 0.0), math.pi)
    dat_vi_tri(ong, (-0.55, -1.0, 0.0), math.pi)
    dat_mat(du, "duong", "cuoi_tit")
    dien(ong, "ong_cu", "cuoi_nua")
    rot_d, rot_o = {"than": (0, 0, 0)}, {"than": (0, 0, 0)}
    dat_dang(du, rot_d)
    dat_dang(ong, rot_o)
    bpy.context.view_layer.update()
    P = Vector((0.0, -1.1, 0.85))
    s1 = tay_dua(du, "R", rot_d, P + Vector((0.03, 0, 0)))
    s2 = tay_dua(ong, "L", rot_o, P - Vector((0.03, 0, 0)))
    dat_dang(du, rot_d)
    dat_dang(ong, rot_o)
    print("C26 tay nam sai %.3f / %.3f m" % (s1, s2), flush=True)
    vong = []
    for i in range(12):
        a = math.radians(15 + i * (150.0 / 11))                                   # nửa vòng phía sau hai ông cháu
        r = 3.4 + 0.5 * (i % 2)
        vong.append((r * math.cos(a), -1.0 + r * math.sin(a)))
    for i, (x, y) in enumerate(vong):
        n = NV["dan%d" % i]
        dat_vi_tri(n.goc, (x, y, 0.0), math.pi + rnd.uniform(-0.25, 0.25))
        dien(n.goc, n.ma, "cuoi_lon")
        dat_dang(n.goc, {"tay_tren.R": (165, 0, -12), "tay_tren.L": (165, 0, 12), "tay_duoi.R": (6, 0, 0), "tay_duoi.L": (6, 0, 0),
                         "dau": (10, 0, 0), "than": (2, 0, 0)})
    dat_bang_so("0", 0.0)
    dat_cua(1.0)
    cam = Vector((0.0, -14.0, 9.0))
    cam_nhin(cam, (0.0, 10.0, 8.0), 18)
    return dict(cam=cam, tgt=Vector((0, -1, 1.5)))


LUOI_U = {"C21": 0.5, "C22": 0.5, "C23": 0.5, "C24": 0.5, "C25": 0.5, "C26": 0.5}
DAN_C21 = tuple("dan%d" % i for i in range(12))
CANH = {
    "C21": dict(ten="C21_so_ve_0", pose=pose_c21, hien=DAN_C21, mat=False, sao=False, ghi="Số tụt về 0, dân làng ôm nhau ngước lên"),
    "C22": dict(ten="C22_binh_minh_sao", pose=pose_c22, hien=(), mat=False, sao=True, ghi="Bầu trời sao và bình minh thật"),
    "C23": dict(ten="C23_dan_lang_vo_oa", pose=pose_c23, hien=("dan0", "dan1", "dan6"), mat=True, sao=False, ghi="Ba khuôn mặt hạnh phúc dưới nắng"),
    "C24": dict(ten="C24_cong_mo_doan_tu", pose=pose_c24, hien=("ong", "cu0", "cu1", "cu2") + tuple("dan%d" % i for i in range(8)),
                mat=False, sao=False, ghi="Cổng mở, ông nội và các cụ bước ra, dân làng chạy ùa"),
    "C25": dict(ten="C25_trao_kinh_lup", pose=pose_c25, hien=("duong", "ong"), mat=True, sao=False, ghi="Dương trao lại kính lúp cho ông"),
    "C26": dict(ten="C26_ket_dong_vong", pose=pose_c26, hien=("duong", "ong") + tuple("dan%d" % i for i in range(12)),
                mat=False, sao=False, ghi="Hai ông cháu nắm tay, tháp tối đen nhỏ phía sau"),
}


def dat_trang_thai(ma, u):
    c = CANH[ma]
    hien_nv(c["hien"])
    for o in SAO:
        o.hide_render = o.hide_viewport = not c["sao"]
    for o in h1.KL_VAT:
        o.hide_render = o.hide_viewport = True
    kq = c["pose"](u)
    dat_den(ma, kq["cam"], kq["tgt"], kq.get("dem_k", 1.0), kq.get("sang_k", 1.0), kq.get("bu", 0.0))
    bpy.context.view_layer.update()


def kiem_canh(ma, ds_u, bo):
    sc = nen.SC
    c = CANH[ma]
    cam = sc.camera
    kq = {"giao_cat": [], "khung": []}
    nguoi = {k: n for k, n in NV.items() if k in c["hien"]}
    for u in ds_u:
        dat_trang_thai(ma, u)
        gc = bo.kiem_khung(nguoi, cam=cam)
        if gc:
            kq["giao_cat"].append((u, [(x[0], x[1], x[2], tuple(round(v, 2) for v in bpy.data.objects[x[1]].matrix_world.translation)
                                         if x[1] in bpy.data.objects else None) for x in gc[:6]]))
        if not c["mat"]:
            continue
        for ten in ("dan1",) if ma == "C23" else ("duong",):
            n = nguoi[ten]
            r = check_safe_frame.kiem_khung_an_toan(sc, cam, nguoi, ten, ma_canh=ten, ngoai_le=set(),
                                                     cao_dau=n.cao, cao_mat=n.cao * check_safe_frame.dang_duong.TI_LE_MAT)
            if r["muc"] != "OK":
                kq["khung"].append((u, ten, r["muc"], r["ly_do"], r["head_uv"], r["face_uv"]))
    return kq


def tham_so():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--ra", required=True)
    p.add_argument("--canh", default="C21,C22,C23,C24,C25,C26")
    p.add_argument("--u", default="0,1")
    p.add_argument("--res", default="540x960")
    p.add_argument("--mau", type=int, default=16)
    p.add_argument("--kiem", action="store_true")
    p.add_argument("--luoi", action="store_true")
    p.add_argument("--cam", default="")
    p.add_argument("--luu-blend", action="store_true", dest="luu")
    return p.parse_args(a)


def ve(ra, ten):
    nen.SC.render.filepath = os.path.join(ra, ten)
    bpy.ops.render.render(write_still=True)


def main():
    a = tham_so()
    res = tuple(int(v) for v in a.res.split("x"))
    nen.khoi_tao()
    h1.mat_dat()
    h1.nha_quanh()
    truoc = set(bpy.data.objects)
    h1.thap()
    h1.cong()
    thap = [o for o in bpy.data.objects if o not in truoc]
    h1.do_vat()
    ngoai = list(bpy.data.objects)
    tat_phat_sang_ngoai(ngoai, {h1.BANG_SO})
    lam_toi_vat_lieu(thap, [o for o in ngoai if o not in set(thap)], 0.30)
    tao_sao()
    anh_sang()
    tao_nguoi()
    h1.tao_kinh_lup()
    lam_diu_kinh()
    tao_cua_mo()
    chung.tao_may("may_t2h4")
    nen.SC.camera.data.clip_start = 0.05
    AS.cau_hinh_render(res, a.mau, scene=nen.SC)
    nen.SC.frame_set(7)
    os.makedirs(a.ra, exist_ok=True)
    if a.luu:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.ra, "quang_truong_binh_minh.blend"), copy=True)
    ds_canh = [x for x in a.canh.split(",") if x]
    ds_u = [float(x) for x in a.u.split(",") if x]
    if a.kiem:
        bo = check_intersect.BoKiemGiaoCat(nen.SC)
        kq = {}
        for ma in ds_canh:
            kq[ma] = kiem_canh(ma, sorted(set(ds_u + [0.0, 0.5, 1.0])), bo)
            print("KIEM", ma, "giao_cat=%d" % len(kq[ma]["giao_cat"]), "khung=%d" % len(kq[ma]["khung"]), flush=True)
            for loai in ("giao_cat", "khung"):
                for it in kq[ma][loai]:
                    print("   ", loai, it, flush=True)
        with open(os.path.join(a.ra, "kiem-t2-hoi4.json"), "w", encoding="utf-8") as f:
            json.dump(kq, f, ensure_ascii=False, indent=1, default=str)
        return
    if a.luoi:
        for ma in ds_canh:
            dat_trang_thai(ma, LUOI_U[ma])
            if a.cam:
                v = [float(x) for x in a.cam.split(",")]
                cam_nhin(v[0:3], v[3:6], v[6])
            ve(a.ra, "luoi_%s" % ma)
            print("ANH", ma, LUOI_U[ma], flush=True)
        return
    for ma in ds_canh:
        for u in ds_u:
            dat_trang_thai(ma, u)
            ve(a.ra, "%s_u%.2f" % (CANH[ma]["ten"], u))
            print("ANH", ma, u, flush=True)


if __name__ == "__main__":
    main()
