"""Tập 2 "Tháp Ánh Sáng Của Người Bất Tử": Hồi 3, phòng máy ở đỉnh tháp (dinh_thap_may) và cụm C14–C20.
Ánh sáng: anh_sang_ro "HAM_LANH" (C14–C19) và "DEM_XANH" (C20, tắt hẳn Emission đỉnh tháp và đèn đường); vật liệu: vat_lieu_ro.
Phòng máy dựng lệch ROOM (400 m theo X) để dùng chung một file với tháp ngoài trời (tái dùng hàm dựng của tap2_hoi1).

blender -b --factory-startup --python-exit-code 1 -P tap2_hoi3.py -- --ra <thư mục> \
        [--canh C14,...,C20] [--u 0,1] [--res 540x960] [--mau 16] [--kiem] [--luu-blend] [--luoi] [--cam x,y,z,tx,ty,tz,lens]

Hình học phòng (toạ độ cục bộ, mét): tường tròn bán kính trong 15, dày 1,5, cao 16; cửa thép ở hướng nam (y = -15,75), cao 3;
cỗ máy thấu kính ở tâm (tâm thấu kính z = 6,6, đường kính 8,2); 8 lồng thủy tinh ở bán kính 9,5 (góc 22,5° + 45°·k);
trạm cầu dao ở (-3,5; -6,5) quay mặt về hướng (-0,8; -0,6).
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector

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
import vat_lieu_ro as VL
from dien_xuat import dat_dang, dat_mat, dien

hx = pho.hx
khoi, vl, ease = h2.khoi, h2.vl, h2.ease
dat_vi_tri, tail_tay, cam_nhin, huong = h2.dat_vi_tri, h2.tail_tay, h2.cam_nhin, h2.huong

ROOM = Vector((400.0, 0.0, 0.0))
R_IN, T_W, H_W = 15.0, 1.5, 16.0
Y_CUA = -15.75
VANG = "#FFE066"                    # thấu kính phát sáng
TROI_XANH = "#5CC8FF"               # màn hình giả chiếu bầu trời
DEN_DO = "#FF3B30"                  # đèn báo đỏ
AO_ONG = "#6E5239"
KHUY, KHUY_VIEN = "#8A6238", "#2A1A0E"
CUONG_DO = 0.3
rnd = random.Random(7)

NV = {}
DEN = {}                            # nhóm đèn: ham (HAM_LANH), dem (DEM_XANH), phu (đèn riêng của phòng)
THEP = None
TRAM = {}                           # trạm cầu dao: goc (empty), que (các vật cần + tay nắm)
CUA = []
LONG = []                           # mỗi lồng: dict(a, c, rh, tg, elder, wheel, psi)
EXT = []                            # (vật liệu, độ phát sáng gốc) của tháp ngoài trời
WORLD = {}
CD = {"o": None, "hg": 0.0}


def W(x, y, z=0.0):
    return Vector((x, y, z)) + ROOM


def co_so(hg):
    """f = hướng nhìn, r = bên phải của nhân vật khi quay mặt theo heading hg."""
    return Vector((-math.sin(hg), math.cos(hg), 0.0)), Vector((math.cos(hg), math.sin(hg), 0.0))


def torus(loc, major, minor, rot, mau, rough=0.4, emit=0.0, seg=48):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=seg, minor_segments=10,
                                     location=tuple(loc), rotation=rot)
    o = bpy.context.active_object
    o.name = "torus"
    o.data.materials.append(nen.mat(hx(mau), rough=rough, emit=emit))
    return o


# ------------------------------------------------------------ phòng đỉnh tháp
def phong():
    global THEP
    THEP = VL.ong_kim_loai("#3A4558")
    san = khoi(W(0, 0, -0.1), (30.6, 30.6, 0.2), "#2A3346", kind="cyl", rough=0.6)
    vl(san, VL.san_thep_gan, "#222E46", "#4A5C80", ti=0.35)                              # sàn thép gân
    for i in range(36):
        if i in (26, 27, 28):
            continue
        a = math.radians(10 * i)
        rm = R_IN + T_W / 2
        o = khoi(W(rm * math.cos(a), rm * math.sin(a), H_W / 2), (T_W, 2.95, H_W), "#3A4558", rot=(0, 0, a), rough=0.85)
        vl(o, VL.da_cong_trinh, "#566277", "#2C3547", ti=0.3)
    yc, dy = (Y_CUA - 0.75 + (-15.0)) / 2 - 0.0, 1.5

    def tam(x0, x1, z0, z1):
        o = khoi(W((x0 + x1) / 2, -15.75, (z0 + z1) / 2), (x1 - x0, dy, z1 - z0), "#3A4558", rough=0.85)
        vl(o, VL.da_cong_trinh, "#566277", "#2C3547", ti=0.3)
    tam(-3.2, -0.85, 0.0, H_W)                                                             # tấm tường có cửa thép cao 3 m
    tam(0.85, 3.2, 0.0, H_W)
    tam(-0.85, 0.85, 3.0, H_W)
    for s in (-1, 1):
        khoi(W(s * 0.9, -15.02, 1.5), (0.12, 0.12, 3.0), "#7D8A9E", rough=0.7)
    khoi(W(0, -15.02, 3.05), (1.9, 0.12, 0.12), "#7D8A9E", rough=0.7)
    pl = khoi(W(0, -19.0, -0.15), (9, 6, 0.3), "#2A3346", rough=0.6)                      # chiếu nghỉ ngoài cửa
    vl(pl, VL.san_thep_gan, "#222E46", "#4A5C80", ti=0.5)
    tr = khoi(W(0, 0, H_W + 0.25), (32, 32, 0.5), "#1E232C", kind="cyl", rough=0.9)
    vl(tr, VL.da_cong_trinh, "#3A4558", "#1E2430", ti=0.2)
    for s in (-1, 1):                                                                      # cánh cửa thép: empty bản lề + tấm + nẹp
        e = nen.khop("canh_cua3", loc=tuple(W(s * 0.85, Y_CUA, 0.0)))
        dx = 0.425 * (1 if s < 0 else -1)
        tam_ = khoi((dx, 0, 1.5), (0.85, 0.12, 3.0), "#343B4A", rough=0.4, cha=e)
        tam_.material_slots[0].material = THEP
        for z in (0.6, 1.5, 2.4):
            khoi((dx, -0.07, z), (0.78, 0.04, 0.12), "#4A5568", rough=0.35, cha=e)
        CUA.append((e, s))


def dat_cua(do):
    a = math.radians(do)
    for e, s in CUA:
        e.rotation_euler = (0, 0, -a if s < 0 else a)


def may_thau_kinh():
    """Cỗ máy thấu kính kim loại đồ sộ phát sáng vàng ở tâm phòng, nhìn về hướng nam (phía cửa)."""
    base = khoi(W(0, 0.8, 0.6), (11, 6, 1.2), "#2C3547", rough=0.7)
    vl(base, VL.da_cong_trinh, "#566277", "#2C3547", ti=0.3)
    for s in (-1, 1):
        t = khoi(W(s * 4.9, 0.8, 3.7), (1.2, 1.2, 5.0), "#3A4558", kind="cyl", rough=0.4)
        t.material_slots[0].material = THEP
        khoi(W(s * 4.9, 0.8, 6.6), (1.5, 1.5, 1.5), "#B8963F", kind="cau", rough=0.35)
    torus(W(0, 0.3, 6.6), 4.35, 0.55, (math.pi / 2, 0, 0), "#B8963F", rough=0.35, seg=64)            # vành đồng
    torus(W(0, -0.1, 6.6), 3.95, 0.16, (math.pi / 2, 0, 0), "#3A4558", rough=0.4, seg=64)
    khoi(W(0, 0.1, 6.6), (8.2, 8.2, 0.3), VANG, kind="cyl", rot=(math.pi / 2, 0, 0), emit=2.6, rough=0.3)  # mặt thấu kính phát sáng
    for r_, e in ((3.0, 1.6), (1.9, 1.6), (0.8, 2.0)):
        torus(W(0, -0.14, 6.6), r_, 0.07, (math.pi / 2, 0, 0), "#C9A24A", rough=0.3, emit=e, seg=64)
    for k in range(16):                                                                              # răng cưa quanh vành
        a = k * math.pi / 8
        khoi(W(4.9 * math.cos(a), 0.3, 6.6 + 4.9 * math.sin(a)), (0.5, 0.7, 0.9), "#B8963F", rot=(0, -a, 0), rough=0.4)


def long_kinh(a_deg):
    a = math.radians(a_deg)
    rh = Vector((math.cos(a), math.sin(a), 0.0))
    tg = Vector((-math.sin(a), math.cos(a), 0.0))
    c = rh * 9.5

    def p(dr, dt, z):
        return W(c.x + rh.x * dr + tg.x * dt, c.y + rh.y * dr + tg.y * dt, z)
    khoi(p(0, 0, 0.03), (3.5, 3.5, 0.12), "#3A4558", rot=(0, 0, a), rough=0.4).material_slots[0].material = THEP
    for dr in (-1.6, 1.6):
        for dt in (-1.6, 1.6):
            khoi(p(dr, dt, 1.7), (0.14, 0.14, 3.4), "#B8963F", rough=0.4)
    for z in (3.4,):
        khoi(p(0, 1.6, z), (3.4, 0.14, 0.14), "#B8963F", rot=(0, 0, a), rough=0.4)
        khoi(p(0, -1.6, z), (3.4, 0.14, 0.14), "#B8963F", rot=(0, 0, a), rough=0.4)
        khoi(p(1.6, 0, z), (0.14, 3.4, 0.14), "#B8963F", rot=(0, 0, a), rough=0.4)
        khoi(p(-1.6, 0, z), (0.14, 3.4, 0.14), "#B8963F", rot=(0, 0, a), rough=0.4)
    for dt in (-1.6, 1.6):                                                                          # vách kính trong suốt
        g = khoi(p(0, dt, 1.7), (3.2, 0.04, 3.2), "#CFE8FF", rot=(0, 0, a), rough=0.2, alpha=0.10)
        g.visible_shadow = False
    for dr in (-1.6, 1.6):
        g = khoi(p(dr, 0, 1.7), (0.04, 3.2, 3.2), "#CFE8FF", rot=(0, 0, a), rough=0.2, alpha=0.10)
        g.visible_shadow = False
    scr = khoi(p(1.25, 0, 1.85), (0.06, 1.8, 1.05), TROI_XANH, rot=(0, 0, a), emit=2.4, rough=0.4)                    # màn hình giả bầu trời
    khoi(p(1.2, 0.35, 2.05), (0.05, 0.6, 0.22), "#FFFFFF", rot=(0, 0, a), emit=2.0, rough=0.5)
    khoi(p(1.2, -0.45, 1.65), (0.05, 0.7, 0.2), "#FFFFFF", rot=(0, 0, a), emit=2.0, rough=0.5)
    khoi(p(1.2, 0.2, 1.5), (0.05, 0.45, 0.18), "#FFFFFF", rot=(0, 0, a), emit=2.0, rough=0.5)
    cot = khoi(p(0.52, 0.34, 0.5), (0.1, 0.1, 1.0), "#3A4558", kind="cyl", rough=0.4)
    cot.material_slots[0].material = THEP
    wheel = torus(p(0.52, 0.34, 1.0), 0.28, 0.035, (math.pi / 2, 0, a), "#B8963F", rough=0.35)
    psi = rnd.uniform(0, 2 * math.pi)
    grip = p(0.52 + 0.28 * math.cos(psi), 0.34, 1.0 + 0.28 * math.sin(psi))
    khoi(tuple(grip), (0.07, 0.07, 0.22), "#8A5530", rot=(0, 0, a), rough=0.5)
    LONG.append(dict(a=a, rh=rh, tg=tg, c=c, p=p, psi=psi))


def day_cap():
    for L in LONG:
        a, b = W(0, 0.8, 1.2), W(L["c"].x, L["c"].y, 3.5)
        for k in range(10):
            t0, t1 = k / 10, (k + 1) / 10
            pts = []
            for t in (t0, t1):
                q = a.lerp(b, t)
                q.z += 3.2 * 4 * t * (1 - t)
                pts.append(q)
            nen.thanh("cap", tuple(pts[0]), tuple(pts[1]), 0.16, hx("#1B2028"))
        a2 = W(0, 0.8, 0.2)
        b2 = W(L["c"].x * 0.8, L["c"].y * 0.8, 0.2)
        nen.thanh("cap_san", tuple(a2), tuple(b2), 0.2, hx("#1B2028"))


# ------------------------------------------------------------ trạm cầu dao (cần, tay nắm, đèn báo đỏ)
def tram_cau_dao():
    O = W(0.0, -5.0, 0.0)
    hg = math.pi
    CD["o"], CD["hg"] = O, hg
    g = nen.khop("tram_cd", loc=tuple(O))
    g.rotation_euler = (0, 0, hg)
    TRAM["goc"] = g
    khoi((1.25, 0.30, 0.6), (0.4, 0.9, 1.2), "#2C3547", cha=g, rough=0.5)
    khoi((1.25, 0.30, 0.04), (0.7, 1.2, 0.1), "#1E232C", cha=g, rough=0.5)
    khoi((1.05, 0.30, 0.5), (0.2, 0.2, 0.2), "#B8963F", kind="cyl", rot=(0, math.pi / 2, 0), cha=g, rough=0.35)        # trục quay cần
    khoi((1.25, 0.05, 1.3), (0.2, 0.2, 0.16), DEN_DO, kind="cyl", cha=g, emit=5.0, rough=0.3)                          # đèn báo đỏ
    TRAM["que"] = []


def dat_tram(hg):
    """Xoay cả trạm (cần, đèn báo đỏ) quanh chỗ ông đứng theo hướng nhìn hg của cảnh."""
    CD["hg"] = hg
    TRAM["goc"].rotation_euler = (0, 0, hg)
    DEN["den_do_o"].location = tram_the_gioi(1.25, 0.05, 1.5)


def dat_cau_dao(trang_thai):
    """Cần cầu dao từ trục (1,05; 0,30; 0,50) tới tay nắm ở giữa trước bụng ông: 'len' (đang đóng) hoặc 'xuong' (kéo sập).
    Dựng sẵn cả hai trạng thái, chỉ bật/tắt hiển thị (BVH của check_intersect giữ nguyên danh sách vật)."""
    g = TRAM["goc"]
    if "que_ds" not in TRAM:
        TRAM["que_ds"], TRAM["cb_ds"] = {}, {}
        for tt, zb in (("len", 1.12), ("xuong", 0.72)):
            q, cb = (1.05, 0.30, 0.50), (0.0, 0.30, zb)
            TRAM["que_ds"][tt] = [nen.thanh("que", q, cb, 0.09, hx("#8A5530"), cha=g), khoi(cb, (0.5, 0.1, 0.1), "#B8963F", cha=g, rough=0.4)]
            TRAM["cb_ds"][tt] = cb
    for tt, ds in TRAM["que_ds"].items():
        for o in ds:
            o.hide_render = o.hide_viewport = tt != trang_thai
    TRAM["cb"] = TRAM["cb_ds"][trang_thai]


def tram_the_gioi(lx, ly, lz):
    O, hg = CD["o"], CD["hg"]
    f, r = co_so(hg)
    return O + r * lx + f * ly + Vector((0, 0, lz))


# ------------------------------------------------------------ nhân vật
def gan_xuong(arm, bone, loc, size, mau, kind="cube", rough=0.5, emit=0.0):
    """Gắn vật vào xương (toạ độ rig, đi theo dáng): cùng cách gan_khuy của tap2_hoi1."""
    o = nen.vat("gx", kind, loc, size, (0, 0, 0), rgb=hx(mau), rough=rough, emit=emit, cha=arm)
    bpy.context.view_layer.update()
    Wm = o.matrix_world.copy()
    o.parent_type, o.parent_bone = "BONE", bone
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.location, o.rotation_euler, o.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    bpy.context.view_layer.update()
    o.matrix_parent_inverse = o.matrix_world.inverted() @ Wm
    return o


def khuy_ong(arm, bo_qua=(2,)):
    """Hàng khuy tròn nâu trên ngực áo ông; bo_qua = vị trí khuy bị mất (ở Hồi 2 khuy rơi ở bậc 50)."""
    for i, z in enumerate((6.8, 7.4, 8.0, 8.6)):
        if i in bo_qua:
            continue
        gan_xuong(arm, "than", (0.0, 1.12, z), (0.46, 0.46, 0.10), KHUY_VIEN, "cyl")
        gan_xuong(arm, "than", (0.0, 1.16, z), (0.34, 0.34, 0.12), KHUY, "cyl")
    for o in lookdev_ro.luoi_cua(arm):                                      # áo nâu như C04–C06
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith(("in_than", "in_tay", "mau_3_138_31")):
                slot.link = "OBJECT"
                slot.material = nen.mat(hx(AO_ONG), rough=0.66)


def ao_choang_thi_truong(arm):
    """Áo choàng trắng viền vàng + cầu vai + huy chương: bám xương than."""
    gan_xuong(arm, "than", (0.0, -1.5, 5.8), (7.0, 0.4, 7.4), "#E4E6EE", rough=0.6)
    gan_xuong(arm, "than", (0.0, -1.7, 5.8), (7.2, 0.2, 7.6), "#D9A93A", rough=0.5)
    for s in (-1, 1):
        gan_xuong(arm, "than", (s * 3.3, 0.0, 8.85), (2.4, 2.6, 0.9), "#E4E6EE", rough=0.6)
        gan_xuong(arm, "than", (s * 3.3, 0.0, 8.5), (2.5, 2.7, 0.25), "#D9A93A", rough=0.5)
    for s_ in (-1, 1):                                                             # hai vạt áo choàng buông hai bên, viền vàng: nhìn chính diện vẫn thấy áo choàng
        gan_xuong(arm, "than", (s_ * 4.5, 0.2, 5.6), (0.6, 3.2, 6.4), "#E4E6EE", rough=0.6)
        gan_xuong(arm, "than", (s_ * 4.85, 0.2, 5.6), (0.2, 3.3, 6.5), "#D9A93A", rough=0.5)
    gan_xuong(arm, "than", (0.0, 1.2, 8.3), (3.4, 0.3, 0.5), "#D9A93A", rough=0.5)
    gan_xuong(arm, "than", (0.0, 1.25, 7.2), (0.9, 0.9, 0.16), "#D9A93A", "cyl", rough=0.3, emit=0.3)


def nguoi_moi():
    du = pho.goi_duong((0.0, -50.0, 0.0), 0.0, "duong_dung", 7, 1, dang_duong.CAO_DUONG, "thun_do_soc",
                       kieu_toc="rig", ao_mau=h2.AO_DUONG, quan_mau=h2.QUAN_DUONG, giay_mau=h2.GIAY_DUONG,
                       phu_kien=(("khan_co", h2.KHAN_DUONG),))
    dien(du, "duong", "binh_thuong")
    NV["duong"] = chung.Nv(du, dang_duong.CAO_DUONG, "duong")
    ong = pho.goi_phu("ong_cu", 1.70, tuple(W(0, -40, 0)), 0.0, "duong_dung", 0)
    dien(ong, "ong_cu", "binh_thuong")
    khuy_ong(ong)
    NV["ong"] = chung.Nv(ong, 1.70, "ong_cu")
    tt = pho.goi_phu("thay", 2.08, tuple(W(0, -40, 0)), 0.0, "duong_dung", 0)
    dien(tt, "thay", "gian")
    ao_choang_thi_truong(tt)
    NV["thitruong"] = chung.Nv(tt, 2.08, "thay")
    for i, L in enumerate(LONG):                                                      # 8 cụ già quay tay quay trong 8 lồng
        cao = 1.55 + 0.06 * (i % 3)
        e = pho.goi_phu("ong_cu", cao, tuple(L["p"](-0.1, 0.0, 0.1)), nen.heading_tu(L["rh"].x, L["rh"].y), "duong_dung", 0)
        mat_vui(e, "ong_cu")
        NV["cu%d" % i] = chung.Nv(e, cao, "ong_cu")
        L["elder"] = e
        tay_cu(i, False)
    lookdev_ro.min_nhua([n.goc for n in NV.values()])


def tay_cu(i, ap_sat):
    """Cụ già i nắm tay quay: ap_sat=True tay chạm khít tay nắm (cận cảnh C16); False tay lơ lửng cách 20 cm (nền xa, không báo giao cắt)."""
    L = LONG[i]
    e = L["elder"]
    grip = L["p"](0.52 + 0.28 * math.cos(L["psi"]), 0.34, 1.0 + 0.28 * math.sin(L["psi"]))
    if not ap_sat:
        grip = grip + Vector((0.0, 0.0, 0.20))
    rot = {"than": (-24, 0, 0), "dau": (14, 0, 0)} if i == 5 else {"than": (-14, 0, 0), "dau": (8, 0, 0)}
    dat_dang(e, rot)
    bpy.context.view_layer.update()
    best = None
    for ben in ("R", "L"):
        sol, sai = chung.giai_tay(e, ben, chung.goc_hop(rot), grip)
        if best is None or sai < best[0]:
            best = (sai, ben, sol)
    rot.update(best[2])
    dat_dang(e, rot)


def mat_vui(arm, ma):
    """Không có cảm xúc "vui" trong CAM_XUC, nhưng bảng 24 mặt có mặt "vui": đặt dáng bằng cuoi_nua rồi đổi mặt."""
    dien(arm, ma, "cuoi_nua")
    dat_mat(arm, ma, "vui")


def hien_nv(ten_ds):
    for k, n in NV.items():
        h2.hien(n.goc, k in ten_ds)


# ------------------------------------------------------------ ánh sáng và đèn
def anh_sang():
    sc = nen.SC
    truoc = set(bpy.data.objects)
    AS.ap_dung("HAM_LANH", cuong_do=CUONG_DO, troi_cuong=1.0, tam=tuple(ROOM), scene=sc)
    WORLD["ham"] = sc.world
    ham = [o for o in bpy.data.objects if o not in truoc and o.type == "LIGHT"]
    truoc = set(bpy.data.objects)
    AS.ap_dung("DEM_XANH", cuong_do=1.0, troi_cuong=1.0, tam=(0.0, 4.0, 0.0), scene=sc)
    WORLD["dem"] = sc.world
    dem = [o for o in bpy.data.objects if o not in truoc and o.type == "LIGHT"]
    phu = []

    def den(kieu, ten, mau, nang_luong, loc, h=None, size=None):
        L = bpy.data.lights.new(ten, kieu)
        L.color, L.energy = hx(mau), nang_luong
        if size:
            L.shape, L.size, L.size_y = "RECTANGLE", size[0], size[1]
        o = bpy.data.objects.new(ten, L)
        sc.collection.objects.link(o)
        o.location = loc
        if h is not None:
            o.rotation_euler = huong(h)
        L["e0"] = nang_luong
        phu.append(o)
        return o
    den("POINT", "thau_kinh", VANG, 14000.0, tuple(W(0, -2.6, 6.6)))
    den("AREA", "khoa_c14", VANG, 0.0, tuple(W(0, -13.0, 1.7)), (0, -1, -0.02), (1.2, 1.2))
    den("POINT", "den_do", DEN_DO, 140.0, tuple(W(-3.0, -5.6, 1.5)))
    den("AREA", "chinh_tren", "#CFE0FF", 9000.0, tuple(W(0, 0, 14.0)), (0, 0, -1), (6, 6))
    DEN["ham"], DEN["dem"], DEN["phu"] = ham, dem, phu
    DEN["den_do_o"] = [o for o in phu if o.name == "den_do"][0]
    for o in ham + dem:
        o.data["e0"] = o.data.energy
    ham_o = {o.name: o for o in ham}
    for o in ham:
        if o.name.startswith("vung"):
            o.data.size = o.data.size_y = 4.0
    v0 = [o for o in ham if o.name.startswith("vung")]
    v0[0].location, v0[0].rotation_euler = tuple(W(0, -3.0, 13.0)), (0, 0, 0)
    v0[1].location, v0[1].rotation_euler = tuple(W(0, -9.0, 8.0)), huong((0, 1, -0.55))
    d0 = [o for o in ham if o.name.startswith("diem")]
    d0[0].location, d0[1].location = tuple(W(0, -6.0, 7.0)), tuple(W(0, 5.0, 5.0))
    DEN["face"] = [o for o in ham if o.name == "face_fill"][0]


def dat_den(ma, cam, muc_tieu, mat_w=1.0, ham_k=1.0, khoa=0.0, loa=1.0):
    ngoai = ma == "C20"
    for o in DEN["ham"]:
        o.data.energy = 0.0 if ngoai else (o.data["e0"] * (ham_k if o.name != "face_fill" else mat_w))
    for o in DEN["dem"]:
        k = 1.0
        if ngoai:
            k = 0.06 if o.name.startswith("nang") else 0.0                                       # trăng yếu: tháp đen kịt
        o.data.energy = o.data["e0"] * k
    for o in DEN["phu"]:
        n = o.name
        base = o.data["e0"]
        o.data.energy = 0.0 if ngoai else (base * (khoa if n == "khoa_c14" else loa))
        if n == "khoa_c14":
            o.data.energy = base * khoa if not ngoai else 0.0
    sc = nen.SC
    sc.world = WORLD["dem"] if ngoai else WORLD["ham"]
    ff = DEN["face"]
    ff.location = Vector(cam) + Vector((0.0, 0.0, 0.35))
    ff.rotation_euler = huong(Vector(muc_tieu) - ff.location)
    sc.view_settings.exposure = 0.0 if ngoai else 0.1


def tat_phat_sang_ngoai(tat):
    """C20: tắt hẳn Emission của đỉnh tháp, bảng số, cửa sổ, đèn cột; trả lại nguyên trạng khi tat=False."""
    for m, e in EXT:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is not None:
            b.inputs["Emission Strength"].default_value = 0.0 if tat else e
    for bong, ld in h1.LAMP:
        ld.energy = 0.0


def thu_phat_sang_ngoai(vat_ngoai, vat_trong):
    dung_trong = {s.material for o in vat_trong if o.type == "MESH" for s in o.material_slots if s.material}
    ms = set()
    for o in vat_ngoai:
        if o.type not in ("MESH", "FONT", "CURVE"):
            continue
        for s in o.material_slots:
            m = s.material
            if m and m.use_nodes and m not in dung_trong:
                b = m.node_tree.nodes.get("Principled BSDF")
                if b is not None and b.inputs["Emission Strength"].default_value > 0.0:
                    ms.add(m)
    for m in ms:
        EXT.append((m, m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value))


# ------------------------------------------------------------ các cảnh
def pose_c14(u):
    """Cận mặt chặt Dương sau khe cửa thép: mặt hoảng sợ, chỉ thấy một dải mặt qua khe."""
    du = NV["duong"].goc
    dat_vi_tri(du, tuple(W(0.0, -16.9, 0.04)), 0.0)
    dat_mat(du, "duong", "hoang")
    dat_dang(du, {"dau": (-2, 0, 0), "than": (-4, 0, 0)})
    cam = W(0.0, -14.9, 1.52)
    cam_nhin(cam, W(0.0, -16.9, 1.52), 60)
    return dict(cam=cam, tgt=W(0, -16.9, 1.5), mat_w=1.0, ham_k=0.15, khoa=1.0, loa=0.05)


def pose_c15(u):
    """High Wide Reveal: phòng đỉnh tháp khổng lồ, thấu kính vàng ở tâm, dây cáp nối ra các lồng thủy tinh."""
    cam = W(0.0, -13.4, 12.6)
    cam_nhin(cam, W(0.0, 2.0, 3.6), 17)
    return dict(cam=cam, tgt=W(0, 0, 3), mat_w=0.0, ham_k=1.0, khoa=0.0, loa=1.0)


def pose_c16(u):
    """Trung cận một lồng thủy tinh: cụ già còng lưng quay tay quay, mặt vui nhìn màn hình giả bầu trời xanh."""
    i = 5
    L = LONG[i]
    e = L["elder"]
    cu = NV["cu%d" % i]
    mat_vui(e, "ong_cu")
    tay_cu(i, True)
    cam = L["p"](1.0, -2.7, 1.5)                                                           # nhìn nghiêng từ phía màn hình: thấy mặt cụ và màn hình xanh
    tgt = L["p"](0.0, 0.0, 1.45)
    cam_nhin(cam, tgt, 38)
    return dict(cam=cam, tgt=tgt, mat_w=0.8, ham_k=0.5, khoa=0.0, loa=1.0)


def pose_c17(u):
    """Trung cảnh hơi thấp giữa sàn thép: ông nội đứng thẳng lưng, hai tay nắm cần cầu dao, cạnh đèn báo đỏ."""
    ong = NV["ong"].goc
    dat_tram(math.pi)
    O, hg = CD["o"], CD["hg"]
    f, r = co_so(hg)
    dat_vi_tri(ong, tuple(O + Vector((0, 0, 0.04))), hg)
    dat_mat(ong, "ong_cu", "nghi_ngo")
    dat_cau_dao("len")
    rot = {"than": (0, 0, 0), "dau": (0, 0, 0)}
    for ben, dx in (("R", 1.0), ("L", -1.0)):
        tgt = tram_the_gioi(dx * 0.2, TRAM["cb"][1], TRAM["cb"][2])
        sol, sai = chung.giai_tay(ong, ben, chung.goc_hop(rot), tgt)
        rot.update(sol)
        print("C17 tay %s sai lech %.3f m" % (ben, sai), flush=True)
    dat_dang(ong, rot)
    cam = O + f * 4.0 - r * 0.5 + Vector((0, 0, 0.95))
    tgt = O + Vector((0, 0, 1.25)) + r * 0.45
    cam_nhin(cam, tgt, 28)
    return dict(cam=cam, tgt=O + Vector((0, 0, 1.5)), mat_w=0.6, ham_k=0.5, khoa=0.0, loa=0.7)


def pose_c18(u):
    """Góc thấp từ phía ông nhìn lên Thị trưởng áo choàng trắng, uy áp, giơ tay chỉ thẳng mặt ông."""
    ong, tt = NV["ong"].goc, NV["thitruong"].goc
    dat_tram(math.pi)
    O, hg = CD["o"], CD["hg"]
    f, r = co_so(hg)
    dat_vi_tri(ong, tuple(O + Vector((0, 0, 0.04))), hg)
    dat_mat(ong, "ong_cu", "nghi_ngo")
    dat_dang(ong, {"dau": (-4, 0, 0)})
    dat_cau_dao("len")
    M = O + f * 2.0
    hg_m = nen.heading_tu(-f.x, -f.y)
    dat_vi_tri(tt, tuple(M + Vector((0, 0, 0.04))), hg_m)
    dat_mat(tt, "thay", "gian")
    cam = O - r * 0.85 - f * 0.25 + Vector((0, 0, 0.8))
    muc = O + Vector((0, 0, 1.55))
    rot = {"than": (-6, 0, 0), "dau": (-8, 0, 0)}
    dat_dang(tt, rot)
    bpy.context.view_layer.update()
    vai = chung.diem_xuong(tt, "tay_tren.R", chung.goc_hop(rot), dau=True)
    d = (muc - vai).normalized()
    tgt_tay = vai + d * 0.52
    sol, sai = chung.giai_tay(tt, "R", chung.goc_hop(rot), tgt_tay)
    rot.update(sol)
    dat_dang(tt, rot)
    print("C18 tay thi truong sai lech %.3f m" % sai, flush=True)
    cam_nhin(cam, M + Vector((0, 0, 1.75)), 28)
    return dict(cam=cam, tgt=M + Vector((0, 0, 1.6)), mat_w=0.25, ham_k=0.35, khoa=0.0, loa=0.5)


def pose_c19(u):
    """Cận mặt ông nội quay đầu nhìn về phía khe cửa, mỉm cười hiền, tay kéo sập cần cầu dao xuống."""
    ong = NV["ong"].goc
    dat_tram(nen.heading_tu(0.7, -0.7))
    O, hg = CD["o"], CD["hg"]
    f, r = co_so(hg)
    dat_vi_tri(ong, tuple(O + Vector((0, 0, 0.04))), hg)
    dat_mat(ong, "ong_cu", "cuoi_nua")
    dat_cau_dao("xuong")
    cua = W(0.0, -15.5, 1.5) - O
    cua.z = 0
    trai = f.x * cua.y - f.y * cua.x > 0                                                    # cửa nằm bên trái ông?
    yaw = -58 if trai else 58
    rot = {"than": (-26, 0, 0), "dau": (6, yaw, 0)}
    for ben, dx in (("R", 1.0), ("L", -1.0)):
        tgt = tram_the_gioi(dx * 0.2, TRAM["cb"][1], TRAM["cb"][2])
        sol, sai = chung.giai_tay(ong, ben, chung.goc_hop(rot), tgt)
        rot.update(sol)
        print("C19 tay %s sai lech %.3f m" % (ben, sai), flush=True)
    dat_dang(ong, rot)
    bpy.context.view_layer.update()
    n = chung.diem_xuong(ong, "dau", chung.goc_hop(rot), dau=True)
    cam = n + f * 2.0 - r * 0.45 + Vector((0, 0, 0.12))
    cam_nhin(cam, n + f * 0.15 + Vector((0, 0, 0.06)), 45)
    return dict(cam=cam, tgt=n, mat_w=0.6, ham_k=0.5, khoa=0.0, loa=0.7)


def pose_c20(u):
    """Toàn cảnh ngoài Tháp Ánh Sáng: tắt hẳn đỉnh tháp và đèn đường, cả ngọn tháp đen kịt giữa trời đêm."""
    h1.BANG_SO.data.body = "1000"                                     # bảng số đã nhảy 999 -> 1000 từ C06 (tối mờ vì tắt điện)
    cam = Vector((0.0, -7.0, 1.4))
    cam_nhin(cam, (0.0, 22.0, 14.0), 20)
    return dict(cam=cam, tgt=Vector((0, 22, 14)), mat_w=0.0, ham_k=0.0)


LUOI_U = {"C14": 0.5, "C15": 0.5, "C16": 0.5, "C17": 0.5, "C18": 0.5, "C19": 0.5, "C20": 0.5}
VAO = ("duong", "ong", "thitruong") + tuple("cu%d" % i for i in range(8))
CANH = {
    "C14": dict(ten="C14_duong_sau_khe", pose=pose_c14, hien=("duong",), mat=True, cua=26.0, ghi="Cận mặt chặt Dương sau khe cửa thép, hoang"),
    "C15": dict(ten="C15_phong_may", pose=pose_c15, hien=tuple("cu%d" % i for i in range(8)), mat=False, cua=0.0,
                ghi="High Wide Reveal phòng thấu kính khổng lồ"),
    "C16": dict(ten="C16_cu_gia_quay_tay", pose=pose_c16, hien=tuple("cu%d" % i for i in range(8)), mat=True, cua=0.0,
                ghi="Trung cận lồng kính, cụ già quay tay quay mỉm cười"),
    "C17": dict(ten="C17_ong_noi_cau_dao", pose=pose_c17, hien=("ong",) + tuple("cu%d" % i for i in range(8)), mat=True, cua=0.0,
                ghi="Ông nội nắm cần cầu dao cạnh đèn báo đỏ"),
    "C18": dict(ten="C18_thi_truong", pose=pose_c18, hien=("ong", "thitruong") + tuple("cu%d" % i for i in range(8)), mat=True, cua=0.0,
                ghi="Thị trưởng chỉ mặt ông nội, góc thấp"),
    "C19": dict(ten="C19_ong_cuoi_keo_cau_dao", pose=pose_c19, hien=("ong",) + tuple("cu%d" % i for i in range(8)), mat=True, cua=26.0,
                ghi="Ông nội quay đầu nhìn khe cửa, mỉm cười, kéo sập cầu dao"),
    "C20": dict(ten="C20_thap_toi_den", pose=pose_c20, hien=(), mat=False, cua=0.0, ghi="Toàn cảnh tháp tối đen kịt"),
}


def dat_trang_thai(ma, u):
    c = CANH[ma]
    hien_nv(c["hien"])
    dat_cua(c["cua"])
    tat_phat_sang_ngoai(ma == "C20")
    tay_cu(5, ma == "C16")
    kq = c["pose"](u)
    dat_den(ma, kq["cam"], kq["tgt"], kq.get("mat_w", 1.0), kq.get("ham_k", 1.0), kq.get("khoa", 0.0), kq.get("loa", 1.0))
    bpy.context.view_layer.update()


def kiem_canh(ma, ds_u, bo):
    sc = nen.SC
    c = CANH[ma]
    cam = sc.camera
    kq = {"giao_cat": [], "khung": []}
    # cụ già nền (cu0..cu7) đang nắm tay quay nên luôn chạm tay nắm có chủ ý: chỉ kiểm cụ nhân vật chính của C16 (cu5)
    nguoi = {k: n for k, n in NV.items() if k in c["hien"] and (not k.startswith("cu") or (ma == "C16" and k == "cu5"))}
    for u in ds_u:
        dat_trang_thai(ma, u)
        gc = bo.kiem_khung(nguoi, cam=cam)
        if gc:
            kq["giao_cat"].append((u, [(x[0], x[1], x[2], tuple(round(v, 2) for v in bpy.data.objects[x[1]].matrix_world.translation)
                                         if x[1] in bpy.data.objects else None) for x in gc[:6]]))
        if not c["mat"]:
            continue
        ten_chinh = {"C14": "duong", "C16": "cu5", "C17": "ong", "C18": "thitruong", "C19": "ong"}.get(ma)
        for ten in ([ten_chinh] if ten_chinh else []):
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
    p.add_argument("--canh", default="C14,C15,C16,C17,C18,C19,C20")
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
    h1.mat_dat()                                                           # tháp ngoài trời (tái dùng bố cục Hồi 1)
    h1.nha_quanh()
    h1.thap()
    h1.cong()
    h1.do_vat()
    ngoai = set(bpy.data.objects)
    phong()
    may_thau_kinh()
    for k in range(8):
        long_kinh(22.5 + 45 * k)
    day_cap()
    tram_cau_dao()
    dat_cau_dao("len")
    thu_phat_sang_ngoai(list(ngoai), [o for o in bpy.data.objects if o not in ngoai])
    anh_sang()
    nguoi_moi()
    dat_tram(math.pi)
    chung.tao_may("may_t2h3")
    nen.SC.camera.data.clip_start = 0.04
    AS.cau_hinh_render(res, a.mau, scene=nen.SC)
    nen.SC.frame_set(7)
    os.makedirs(a.ra, exist_ok=True)
    if a.luu:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.ra, "dinh_thap_may.blend"), copy=True)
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
        with open(os.path.join(a.ra, "kiem-t2-hoi3.json"), "w", encoding="utf-8") as f:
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
