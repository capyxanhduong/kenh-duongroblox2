"""Tập 2 "Tháp Ánh Sáng Của Người Bất Tử": Hồi 2, lòng tháp đá (long_thap_da) và cụm C08–C13.
Dựng theo Bảng Đạo Diễn 8 cột của tập; Dương theo chuan-duong.md (tạo hình Tập 2: tóc đỏ, áo xanh rêu, quần tối, giày nâu kín, khăn vàng nghệ).
Ánh sáng: anh_sang_ro "HAM_LANH". Vật liệu môi trường: vat_lieu_ro.

blender -b --factory-startup --python-exit-code 1 -P tap2_hoi2.py -- --ra <thư mục> \
        [--canh C08,...,C13] [--u 0,1] [--res 540x960] [--mau 16] [--kiem] [--luu-blend] [--luoi]

  --luoi      mỗi cảnh một ảnh ở u trong LUOI_U, tên luoi_<mã>.png; C13 render hai lớp (luoi_C13_a/_b.png + c13_mask.json)
              để ghep_hoi2.py ghép (vòng kính lúp làm dịu ánh lóa)
  --kiem      check_intersect (BVH) + check_safe_frame (vùng an toàn 9:16) từng cảnh -> kiem-t2-hoi2.json
  --luu-blend lưu long_thap_da.blend (cảnh dùng chung Hồi 2)
Hình học (mét): lòng tháp tròn bán kính trong 4,6, tường dày 1,3, cao 30; cầu thang đá xoắn ốc rộng 2,2 (r 2,4–4,6), 120 bậc cao 0,22,
mỗi bậc quay 15°; bậc 50 (k = 49) ở góc 180°, xa tấm tường có khe/cửa, bậc 0 ở góc 165° (bậc 119 ở 150°, 8 bậc chiếu nghỉ tới góc 270° ngay dưới cửa); khe thông gió 0,9 x 1,15 ở chân tháp (góc 270°); cửa thép cao 2,6 ở đỉnh (góc 270°, z 26,4–29).
"""
import argparse
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Quaternion, Vector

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
import vat_lieu_ro as VL
from dien_xuat import dat_dang, dat_mat, dien

hx = pho.hx

# ------------------------------------------------------------ hằng
R_TRONG, DAY_TUONG, H = 4.6, 1.3, 30.0
K_BAC, K_PL, D_TH, RISE, TH0 = 120, 8, math.radians(15), 0.22, math.radians(165)
Y_CUA = -5.15                      # mặt phẳng giữa tường ở phía cửa (góc 270°)
Z_CUA0, Z_CUA1 = 26.4, 29.0        # cửa thép ở đỉnh cầu thang
AO_DUONG, QUAN_DUONG, GIAY_DUONG, KHAN_DUONG = "#4B6B38", "#2A2F3E", "#4A3326", "#D9A93A"
KHUY, KHUY_VIEN = "#8A6238", "#2A1A0E"          # khuy áo nâu giống khuy áo ông nội ở C04
KINH, DONG = "#B8D8E8", "#B8963F"
CUONG_DO = 0.45                     # nhân mọi đèn của preset (chỉnh nhanh)
TROI_CUONG = 1.0
NV = {}
DEN = {}
MAY = []                            # cỗ máy khổng lồ sau cửa (chỉ hiện ở C12, C13)
KL_GOC, KL_VAT = None, []
CUA = []                            # hai cánh cửa thép (empty bản lề)
SONG = []                           # chấn song sắt ngoài cửa (ẩn ở C13 để nhìn rõ cỗ máy)
BANG_NEN = None                     # tấm nền sáng sau cửa / ngoài chân tháp
TRAY = []


def khoi(loc, size, mau, rot=(0, 0, 0), rough=0.6, emit=0.0, kind="cube", alpha=1.0, cha=None):
    return nen.vat("k", kind, loc, size, rot, rgb=hx(mau), rough=rough, emit=emit, alpha=alpha, cha=cha)


_VLC = {}


def vl(o, ham, *a, ti=1.0, **kw):
    """Gắn vật liệu thủ tục vat_lieu_ro lên vật o (tỷ lệ = kích thước thật x ti; cùng loại/cỡ dùng chung một vật liệu)."""
    t3 = tuple(ti) if isinstance(ti, (tuple, list)) else (ti,) * 3
    s3 = tuple(round(abs(v) * k, 2) for v, k in zip(o.scale, t3))
    key = (ham.__name__, a, tuple(sorted(kw.items())), s3)
    if key not in _VLC:
        _VLC[key] = ham(*a, ti_le=s3, **kw)
    o.material_slots[0].material = _VLC[key]
    return o


def ease(u):
    return u * u * (3 - 2 * u)


def th(k):
    return TH0 + k * D_TH


def z_bac(k):
    """Cao độ mặt bậc k (bậc 120 trở đi là chiếu nghỉ phẳng trước cửa)."""
    return (min(k, K_BAC - 1) + 1) * RISE


def vt_bac(k, r=3.5):
    a = th(k)
    return Vector((r * math.cos(a), r * math.sin(a), z_bac(k)))


# ------------------------------------------------------------ lòng tháp
def tuong_thap():
    for i in range(36):
        if i in (26, 27, 28):
            continue                                                   # ba đoạn quanh góc 270° thay bằng tấm có khe và cửa
        a = math.radians(10 * i)
        rm = R_TRONG + DAY_TUONG / 2
        o = khoi((rm * math.cos(a), rm * math.sin(a), H / 2), (DAY_TUONG, 1.05, H), "#4A566B", rot=(0, 0, a), rough=0.85)
        vl(o, VL.da_cong_trinh, "#566277", "#2C3547", ti=0.4)
    y0, y1 = -5.85, -4.45
    yc, dy = (y0 + y1) / 2, y1 - y0

    def tam(x0, x1, z0, z1):
        o = khoi(((x0 + x1) / 2, yc, (z0 + z1) / 2), (x1 - x0, dy, z1 - z0), "#4A566B", rough=0.85)
        vl(o, VL.da_cong_trinh, "#566277", "#2C3547", ti=0.4)
    tam(-1.45, -0.45, 0.0, 1.15)                                       # chân tháp: khe thông gió rộng 0,9, cao 1,15
    tam(0.45, 1.45, 0.0, 1.15)
    tam(-1.45, 1.45, 1.15, Z_CUA0)
    tam(-1.45, -0.85, Z_CUA0, Z_CUA1)                                  # đỉnh: ô cửa rộng 1,7
    tam(0.85, 1.45, Z_CUA0, Z_CUA1)
    tam(-1.45, 1.45, Z_CUA1, H)
    for s in (-1, 1):                                                  # viền đá sáng quanh khe và cửa
        khoi((s * 0.49, y0 + 0.05, 0.58), (0.08, 0.12, 1.15), "#7D8A9E", rough=0.7)
        khoi((s * 0.89, y0 + 0.05, (Z_CUA0 + Z_CUA1) / 2), (0.10, 0.12, Z_CUA1 - Z_CUA0), "#7D8A9E", rough=0.7)
    khoi((0, y0 + 0.05, 1.19), (1.0, 0.12, 0.08), "#7D8A9E", rough=0.7)
    khoi((0, y0 + 0.05, Z_CUA1 + 0.05), (1.8, 0.12, 0.10), "#7D8A9E", rough=0.7)
    for z in (5.0, 9.0, 14.5, 19.5, 24.5):                                  # gờ đá chạy quanh lòng tháp: cho thấy độ cao khi ngước nhìn
        for i in range(36):
            if i in (26, 27, 28):
                continue
            a = math.radians(10 * i)
            khoi(((R_TRONG - 0.06) * math.cos(a), (R_TRONG - 0.06) * math.sin(a), z), (0.22, 1.05, 0.24), "#3A4558",
                 rot=(0, 0, a), rough=0.85)


def cau_thang():
    for k in range(K_BAC + K_PL):
        a = th(k)
        r = 3.5
        o = khoi((r * math.cos(a), r * math.sin(a), z_bac(k) - 0.25), (2.2, 1.22, 0.5), "#5A667B", rot=(0, 0, a), rough=0.85)
        vl(o, VL.da_cong_trinh, "#6B778C", "#3A4558", ti=0.5)


def san_ngoai():
    san = khoi((0, 0, -0.06), (9.8, 9.8, 0.12), "#3A4358", kind="cyl", rough=0.8)
    vl(san, VL.gach, "#46506A", "#1E2430", ti=1.0)                                      # sàn gạch cũ lạnh trong lòng tháp
    kh = khoi((0, -2, -0.30), (140, 140, 0.5), "#7D8A9E", rough=0.85)                  # sân đá ngoài chân tháp
    vl(kh, VL.da_lat, "#7D8A9E", "#536073", ti=0.12)
    tr = khoi((0, 0, H + 0.25), (13.0, 13.0, 0.5), "#2C3547", kind="cyl", rough=0.9)   # trần
    vl(tr, VL.da_cong_trinh, "#3A4558", "#1E2430", ti=0.3)


THEP = None


def cua_thep():
    global THEP
    THEP = VL.ong_kim_loai("#343B4A")
    """Hai cánh cửa thép tối ở đỉnh cầu thang. Mỗi cánh là empty bản lề; dat_cua(độ mở) xoay hai cánh ra ngoài."""
    for s in (-1, 1):
        e = nen.khop("canh_cua", loc=(s * 0.85, Y_CUA, Z_CUA0))
        dx = 0.425 * (1 if s < 0 else -1)                              # cánh trái mở về +x cục bộ, cánh phải về -x
        tam = khoi((dx, 0, 1.3), (0.85, 0.12, 2.6), "#343B4A", rough=0.4, cha=e)
        tam.material_slots[0].material = THEP
        for z in (0.55, 1.3, 2.05):
            khoi((dx, -0.07, z), (0.78, 0.04, 0.12), "#4A5568", rough=0.35, cha=e)
        for z in (0.3, 2.3):
            for ddx in (-0.25, 0.0, 0.25):
                khoi((dx + ddx, -0.08, z), (0.06, 0.04, 0.06), DONG, rough=0.35, cha=e)
        CUA.append((e, s))
    for i in range(7):                                                 # chấn song sắt phía ngoài: đổ bóng sọc lên tường khi có luồng sáng
        SONG.append(khoi((-0.75 + i * 0.25, -5.78, (Z_CUA0 + Z_CUA1) / 2), (0.07, 0.07, Z_CUA1 - Z_CUA0), "#1E232C", rough=0.5))


def dat_cua(do):
    a = math.radians(do)
    for e, s in CUA:
        e.rotation_euler = (0, 0, -a if s < 0 else a)


def nen_sang():
    global BANG_NEN
    BANG_NEN = khoi((0, -45, 25), (200, 0.5, 130), "#FFC259", emit=2.2, rough=0.5)


def dat_nen_sang(mau, manh):
    BANG_NEN.material_slots[0].material = nen.mat(hx(mau), rough=0.5, emit=manh)


def may_khong_lo():
    mau = "#2A3550"

    def m(o):
        MAY.append(o)
        return o
    m(khoi((-9.2, -26, 29.5), (15, 15, 2.4), mau, kind="cyl", rot=(math.pi / 2, 0, 0), rough=0.5))        # bánh răng lớn
    m(khoi((-9.2, -24.6, 29.5), (11, 11, 0.5), "#273044", kind="cyl", rot=(math.pi / 2, 0, 0), rough=0.5))
    for k in range(24):
        a = k * math.pi / 12
        m(khoi((-9.2 + 8.2 * math.cos(a), -26, 29.5 + 8.2 * math.sin(a)), (1.6, 2.4, 1.9), mau, rot=(0, -a, 0), rough=0.5))
    m(khoi((8, -25, 21), (9, 9, 2.4), mau, kind="cyl", rot=(math.pi / 2, 0, 0), rough=0.5))             # bánh răng phụ
    for k in range(16):
        a = k * math.pi / 8
        m(khoi((8 + 4.9 * math.cos(a), -25, 21 + 4.9 * math.sin(a)), (1.2, 2.4, 1.4), mau, rot=(0, -a, 0), rough=0.5))
    m(khoi((-13, -24, 30), (1.8, 1.8, 40), "#232B3B", kind="cyl", rough=0.5))                          # ống dẫn
    m(khoi((14, -30, 34), (8, 8, 12), "#232B3B", kind="cyl", rough=0.5))                               # bình chứa
    m(khoi((0, -23, 38), (34, 1.4, 1.6), "#232B3B", rough=0.5))
    m(khoi((0, -23, 18), (34, 1.4, 1.6), "#232B3B", rough=0.5))
    for k in range(10):                                                                                 # đèn hổ phách trên thân máy
        a = k * math.pi / 5 + 0.3
        m(khoi((-9.2 + 5.0 * math.cos(a), -24.4, 29.5 + 5.0 * math.sin(a)), (0.5, 0.3, 0.5), "#FFB347", emit=2.5, rough=0.4))


# ------------------------------------------------------------ kính lúp đồng nứt (cùng kiểu C04, C07 Hồi 1; vành làm rỗng để nhìn xuyên qua)
def tao_kinh_lup():
    global KL_GOC, KL_VAT
    KL_GOC = nen.khop("kinh_lup_goc")
    KL_VAT = [KL_GOC]
    KL_VAT.append(nen.vat("kinh_lup_kinh", "cyl", (0, -0.002, 0), (0.16, 0.16, 0.006), (math.pi / 2, 0, 0),
                          rgb=hx(KINH), rough=0.05, alpha=0.4, cha=KL_GOC))
    for p1, p2 in (((0.045, -0.008, 0.050), (0.012, -0.008, 0.016)), ((0.032, -0.008, 0.034), (0.055, -0.008, 0.012))):
        KL_VAT.append(nen.thanh("kinh_lup_nut", p1, p2, 0.004, hx("#2B2A2E"), cha=KL_GOC))
    KL_VAT.append(nen.thanh("kinh_lup_can", (0.0, 0.0, -0.095), (0.0, 0.0, -0.26), 0.035, hx(DONG), cha=KL_GOC))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.088, minor_radius=0.011, major_segments=48, minor_segments=10,
                                     location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
    vong = bpy.context.active_object                                      # vành rỗng: nhìn xuyên qua kính được từ cả hai phía
    vong.name = "kinh_lup_vanh"
    vong.data.materials.append(nen.mat(hx("#D99A3C"), rough=0.3, emit=0.5))        # đồng vàng sáng
    vong.parent = KL_GOC
    KL_VAT.append(vong)


def hien_kl(bat):
    for o in KL_VAT:
        o.hide_render = o.hide_viewport = not bat


# ------------------------------------------------------------ manh mối bậc 50 (C10)
def manh_moi():
    """Khuy áo nâu (viền tối + mặt nâu + hai lỗ chỉ) nằm sát vệt trầy trắng dọc mép tường trên bậc 50 (k = 49)."""
    k = 49
    a = th(k) + math.radians(2.5)
    zt = z_bac(k)
    b = Vector((4.05 * math.cos(a), 4.05 * math.sin(a), zt))
    TRAY.append(khoi(tuple(b + Vector((0, 0, 0.007))), (0.135, 0.135, 0.014), KHUY_VIEN, kind="cyl", rough=0.5))
    TRAY.append(khoi(tuple(b + Vector((0, 0, 0.02))), (0.105, 0.105, 0.016), KHUY, kind="cyl", rough=0.5))
    for dx in (-0.016, 0.016):
        TRAY.append(khoi(tuple(b + Vector((dx * math.cos(a + math.pi / 2), dx * math.sin(a + math.pi / 2), 0.030))),
                         (0.014, 0.014, 0.006), KHUY_VIEN, kind="cyl", rough=0.5))
    a49 = math.degrees(th(k))
    for r, a0, a1, w in ((4.50, a49 - 8, a49 + 11, 0.020), (4.40, a49 - 4, a49 + 4, 0.014), (4.33, a49 - 2, a49 + 2, 0.010)):    # vệt trầy xước trắng dọc mép tường
        pts = []
        for i in range(7):
            aa = math.radians(a0 + (a1 - a0) * i / 6)
            rr = r + (0.012 if i % 2 else -0.012)
            pts.append(Vector((rr * math.cos(aa), rr * math.sin(aa), zt + 0.008)))
        for p, q in zip(pts, pts[1:]):
            TRAY.append(nen.thanh("tray", tuple(p), tuple(q), w, hx("#F4F1E8")))
    return b


# ------------------------------------------------------------ ánh sáng HAM_LANH
def anh_sang():
    DEN.update(AS.ap_dung("HAM_LANH", cuong_do=CUONG_DO, troi_cuong=TROI_CUONG, tam=(0.0, 0.0, 0.0), scene=nen.SC))
    DEN["obj"] = {o.name: o for o in bpy.data.objects if o.type == "LIGHT"}
    for L in DEN["vung"]:
        L.size = L.size_y = 3.2                                       # vùng sáng trần thu nhỏ cho vừa lòng tháp
    sun = bpy.data.lights.new("nang_ngoai", "SUN")                    # ánh vàng ngoài chân tháp (chỉ C08)
    sun.color, sun.energy, sun.angle = hx("#FFC070"), 0.0, math.radians(2.0)
    o = bpy.data.objects.new("nang_ngoai", sun)
    nen.SC.collection.objects.link(o)
    o.rotation_euler = Vector((0.0, 1.0, -0.30)).normalized().to_track_quat("-Z", "Y").to_euler()
    DEN["sun"] = sun
    dc = bpy.data.lights.new("den_cua", "AREA")                       # luồng sáng sau cửa thép
    dc.color, dc.energy, dc.shape, dc.size, dc.size_y = hx("#FFE2A0"), 0.0, "RECTANGLE", 1.2, 2.6
    o = bpy.data.objects.new("den_cua", dc)
    nen.SC.collection.objects.link(o)
    o.location = (0.0, -8.0, 27.7)
    o.rotation_euler = Vector((0.0, 1.0, -0.02)).normalized().to_track_quat("-Z", "Y").to_euler()
    DEN["cua"] = dc


def huong(v):
    return Vector(v).normalized().to_track_quat("-Z", "Y").to_euler()


def dat_den(zc, cam, muc_tieu, mat_w=None, gian=1.0):
    """Đặt đèn quanh cao độ zc của cảnh: vùng sáng trần cao hơn 7 m (kẹp dưới trần), điểm lạnh giữa lòng tháp, Face Fill theo máy quay."""
    ob = DEN["obj"]
    ob["vung_0"].location = (0.0, 0.0, min(zc + 7.0, 27.0))
    ob["vung_0"].rotation_euler = (0, 0, 0)
    ob["vung_1"].location = (0.0, 0.0, min(zc + 4.0, 25.5))
    ob["vung_1"].rotation_euler = (0, 0, 0)
    ob["diem_0"].location = (0.0, 0.0, min(zc + 3.0, 26.0))
    ob["diem_1"].location = (0.0, 0.0, zc - 1.0)
    for L in DEN["vung"] + DEN["diem"]:
        if "e0" not in L:
            L["e0"] = L.energy
        L.energy = L["e0"] * gian
    ff = ob["face_fill"]
    c = Vector(cam)
    ff.location = c + Vector((0.0, 0.0, 0.35))
    ff.rotation_euler = huong(Vector(muc_tieu) - ff.location)
    if "e0" not in DEN["face"]:
        DEN["face"]["e0"] = DEN["face"].energy
    DEN["face"].energy = DEN["face"]["e0"] * (mat_w if mat_w is not None else 1.0)


# ------------------------------------------------------------ nhân vật
def duong_moi():
    duong = pho.goi_duong((0.0, -7.0, 0.0), 0.0, "duong_dung", 7, 1, dang_duong.CAO_DUONG, "thun_do_soc",
                          kieu_toc="rig", ao_mau=AO_DUONG, quan_mau=QUAN_DUONG, giay_mau=GIAY_DUONG,
                          phu_kien=(("khan_co", KHAN_DUONG),))
    dien(duong, "duong", "binh_thuong")
    NV["duong"] = chung.Nv(duong, dang_duong.CAO_DUONG, "duong")
    lookdev_ro.min_nhua([duong])


def hien(arm, bat):
    for o in lookdev_ro.luoi_cua(arm):
        o.hide_render = o.hide_viewport = not bat


def dat_vi_tri(arm, vt, hg):
    arm.location = vt
    arm.rotation_euler = (0, 0, hg)


def tail_tay(arm, ten):
    return arm.matrix_world @ arm.pose.bones[ten].tail


def cam_nhin(vt, dich, lens, roll=0.0):
    cam = nen.SC.camera
    cam.location = vt
    cam.rotation_mode = "QUATERNION"
    q = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), math.radians(roll))
    cam.rotation_quaternion = q
    cam.data.lens = lens
    return cam


def huong_dong(v):
    return nen.heading_tu(v[0], v[1])


# ------------------------------------------------------------ các cảnh
def pose_c08(u):
    """Lẻn vào khe thông gió: máy ở trong khe nhìn ra (khung trong khung), Dương cúi gập chui từ ánh vàng ngoài vào bóng tối lạnh."""
    du = NV["duong"].goc
    y = -7.8 + 0.8 * ease(u)                                   # đứng ngoài miệng khe, cúi dần để chui vào (không để vai xuyên mép khe)
    dat_vi_tri(du, (0.0, y, 0.0), 0.0)
    dat_mat(du, "duong", "ngai")
    dat_dang(du, {"than": (-82, 0, 0), "dau": (58, 0, 0), "tay_tren.R": (-18, 0, -6), "tay_tren.L": (-18, 0, 6)})
    cam = (0.0, -4.62, 0.48)
    tg = (0.0, -9.0, 0.78)
    cam_nhin(cam, tg, 19)
    dat_den(0.8, cam, (0.0, y, 1.0), mat_w=1.6)


def pose_c09(u):
    """Góc thấp cực đại từ sàn lòng tháp ngước lên cầu thang xoắn ốc; Dương đứng bậc dưới cùng ngước nhìn, mặt ngạc nhiên."""
    du = NV["duong"].goc
    p = Vector((3.5 * math.cos(math.radians(160)), 3.5 * math.sin(math.radians(160)), z_bac(0) + 0.035))   # phần bậc 0 chưa bị bậc 1 chồng lên
    cam = Vector((0.2, -0.9, 0.45))
    t = Vector((-math.sin(th(0)), math.cos(th(0)), 0.0))
    ve_cam = (cam - p)
    ve_cam.z = 0
    hg = huong_dong(t.normalized() * 0.25 + ve_cam.normalized() * 1.0)
    dat_vi_tri(du, tuple(p), hg)
    dat_mat(du, "duong", "ngac_nhien")
    dat_dang(du, {"dau": (6, 0, 0), "than": (2, 0, 0)})
    ngang = Vector((p.x - cam.x, p.y - cam.y, 0.0)).normalized()
    cam_nhin(cam, cam + ngang * 1.0 + Vector((0, 0, 1.05)), 17)
    dat_den(2.0, cam, (p.x, p.y, 1.4), mat_w=1.6)


def pose_c10(u):
    """Insert góc cao theo POV Dương: khuy áo nâu nằm sát vệt trầy trắng dọc mép tường đá bậc 50; Dương ngồi xổm, cúi sát, tay đưa tới chuẩn bị nhặt.
    Vị trí đứng và tay được tìm bằng FK để bàn tay dừng cách khuy ~10 cm."""
    du = NV["duong"].goc
    ab = th(49) + math.radians(2.5)
    b = Vector((4.05 * math.cos(ab), 4.05 * math.sin(ab), z_bac(49)))
    rot0 = {"than": (-80, 0, 0), "dau": (-10, 0, 0),  "dui.L": (42, 0, 0), "dui.R": (42, 0, 0), "cang.L": (-72, 0, 0), "cang.R": (-72, 0, 0)}
    du.location, du.rotation_euler = (0, 0, 0), (0, 0, 0)
    dz = 0.011 - chung.diem_xuong(du, "cang.L", chung.goc_hop(rot0)).z               # hạ gốc để bàn chân vẫn chạm bậc khi ngồi xổm
    muc_off = Vector((-math.cos(ab), -math.sin(ab), 0.0)) * 0.06 + Vector((0.0, 0.0, 0.15))      # bàn tay hơi phía trong khuy, cao hơn khuy
    tot = None
    rh = Vector((math.cos(ab), math.sin(ab), 0.0))                                       # hướng ra tường
    tg = Vector((-math.sin(ab), math.cos(ab), 0.0))
    for d in (0.30, 0.40, 0.50, 0.65, 0.80):
        for l in (-0.45, -0.30, -0.15, 0.0):                                        # Dương quỳ quay mặt ra mép tường: hai vai nằm dọc bậc, không chạm tường
            p = Vector((b.x, b.y, z_bac(49) + dz + 0.14)) - rh * d + tg * l
            f2 = Vector((b.x - p.x, b.y - p.y, 0.0)).normalized()
            dat_vi_tri(du, tuple(p), huong_dong(f2))
            for ben in ("R", "L"):
                sol, sai = chung.giai_tay(du, ben, chung.goc_hop(rot0), b + muc_off)
                if tot is None or sai < tot[0]:
                    tot = (sai, ben, sol, p.copy(), f2.copy(), 0.0)
    sai, ben, sol, p, f, _ = tot
    dat_vi_tri(du, tuple(p), huong_dong(f))
    dat_mat(du, "duong", "nghi_ngo")
    rot = dict(rot0)
    rot.update(sol)
    dat_dang(du, rot)
    bpy.context.view_layer.update()
    thuc = (tail_tay(du, "tay_duoi." + ben) - (b + muc_off)).length
    print("C10 tay %s sai lech FK %.3f m, thuc te Blender %.3f m" % (ben, sai, thuc), flush=True)
    n = chung.diem_xuong(du, "dau", chung.goc_hop(rot), dau=True)
    t = chung.diem_xuong(du, "dau", chung.goc_hop(rot), dau=False)
    for o in lookdev_ro.luoi_cua(du):                                  # POV từ mắt Dương: chỉ còn cánh tay vươn ra trong khung
        if o.name != "tay_" + ben:
            o.hide_render = o.hide_viewport = True
    ben_tay = Vector((f.y, -f.x, 0.0)) if ben == "R" else Vector((-f.y, f.x, 0.0))     # phía cánh tay vươn ra
    cam = n + (t - n) * 0.6 + f * 0.22 + Vector((0.0, 0.0, 0.34))   # mắt Dương (đầu đã ẩn), lệch khỏi phía cánh tay để thấy khuy
    cam_nhin(cam, b + Vector((0.0, 0.0, 0.01)) + f * 0.10, 30)
    dat_den(z_bac(49), cam, tuple(b), mat_w=0.6)


def pose_c11(u):
    """Dutch ~7°, bám sau vai Dương leo những bậc cuối lên cánh cửa thép khép hờ; luồng vàng gắt hắt qua khe, bóng song sắt sọc lên tường."""
    du = NV["duong"].goc
    k = 123 + min(int(u * 2.0 + 0.5), 2)
    p = vt_bac(k) + Vector((0.0, 0.0, 0.035))
    a = th(k)
    t = Vector((-math.sin(a), math.cos(a), 0.0))
    rot = {"dui.R": (32, 0, 0), "cang.R": (-40, 0, 0), "dui.L": (-14, 0, 0), "tay_tren.L": (28, 0, 4),
           "tay_tren.R": (-22, 0, -4), "than": (-8, 0, 0)}
    dat_vi_tri(du, (p.x, p.y, 0.0), huong_dong(t))
    zc = min(chung.diem_xuong(du, "cang." + b_, chung.goc_hop(rot)).z for b_ in "RL")           # bàn chân thấp nhất chạm mặt bậc
    p.z = p.z - 0.035 + (0.011 - zc) + 0.09
    dat_vi_tri(du, tuple(p), huong_dong(t))
    dat_mat(du, "duong", "quyet_tam")
    dat_dang(du, rot)
    ac = th(k) - math.radians(40)
    cam = Vector((2.7 * math.cos(ac), 2.7 * math.sin(ac), z_bac(k - 3) + 1.5))
    dau = p + Vector((0.0, 0.0, 1.5))
    muc = Vector((0.0, -4.4, 27.9)).lerp(dau, 0.5)
    cam_nhin(cam, tuple(muc), 20, roll=7.0)
    dat_den(z_bac(k), cam, tuple(dau), mat_w=1.5, gian=0.25)


def pose_c12(u):
    """POV sát khe cửa thép: ánh vàng trắng chói lóa gần như che mờ không gian bên trong."""
    cam = (0.0, -4.72, 27.72)
    cam_nhin(cam, (0.0, -9.0, 27.75), 22)
    dat_den(27.0, cam, (0.0, -6.0, 27.7), mat_w=0.0, gian=0.0)


def pose_c13(u):
    """Nhìn qua vòng kính lúp đồng nứt: khung trong khung; lớp kính xanh mờ làm dịu ánh lóa, hé lộ bóng cỗ máy khổng lồ."""
    du = NV["duong"].goc
    p = Vector((0.0, -3.0, Z_CUA0 + 0.035))
    dat_vi_tri(du, tuple(p), math.pi)
    dat_mat(du, "duong", "ngac_nhien")
    rot = {"than": (-6, 0, 0), "dau": (8, 0, 0)}
    dat_dang(du, rot)
    bpy.context.view_layer.update()
    vai = chung.diem_xuong(du, "tay_tren.R", chung.goc_hop(rot), dau=True)
    dat_vi_tri(du, (p.x - vai.x, p.y, p.z), math.pi)                           # vai thẳng trục cửa: vòng kính nhìn đúng ô cửa
    vai = chung.diem_xuong(du, "tay_tren.R", chung.goc_hop(rot), dau=True)
    muc = vai + Vector((0.0, -0.50, 0.02))
    sol, sai = chung.giai_tay(du, "R", chung.goc_hop(rot), muc)
    rot.update(sol)
    dat_dang(du, rot)
    bpy.context.view_layer.update()
    print("C13 tay sai lech %.3f m" % sai, flush=True)
    h = tail_tay(du, "tay_duoi.R")
    KL_GOC.location = h + Vector((0.0, 0.0, 0.24))
    KL_GOC.rotation_euler = (0, 0, 0)
    hien_kl(True)
    tam = Vector(KL_GOC.location)
    cam = tam + Vector((0.0, 0.46, 0.02))
    cam_nhin(cam, tam + Vector((0.0, -3.0, 0.0)), 35)
    dat_den(Z_CUA0, cam, tuple(p + Vector((0, 0, 1.4))), mat_w=0.0, gian=0.0)


LUOI_U = {"C08": 0.6, "C09": 0.5, "C10": 0.5, "C11": 0.5, "C12": 0.5, "C13": 0.5}

CANH = {
    "C08": dict(tg=6.0, ten="C08_khe_thong_gio", pose=pose_c08, hien=("duong",), mat=True, cua=0.0, may=False, kl=False,
                nen=("#FFC259", 2.2), sun=4.5, den_cua=0.0, ghi="Lẻn vào khe: máy trong khe nhìn ra, Dương cúi gập chui vào"),
    "C09": dict(tg=7.0, ten="C09_long_thap_xoan_oc", pose=pose_c09, hien=("duong",), mat=True, cua=0.0, may=False, kl=False,
                nen=("#FFC259", 2.2), sun=0.0, den_cua=0.0, ghi="Góc thấp cực đại ngước lên cầu thang xoắn ốc"),
    "C10": dict(tg=6.0, ten="C10_khuy_ao_bac_50", pose=pose_c10, hien=("duong",), mat=False, cua=0.0, may=False, kl=False,
                nen=("#FFC259", 2.2), sun=0.0, den_cua=0.0, ghi="Insert POV Dương: khuy áo nâu sát vệt trầy trắng"),
    "C11": dict(tg=7.0, ten="C11_leo_gan_dinh", pose=pose_c11, hien=("duong",), mat=False, cua=34.6, may=False, kl=False,
                nen=("#FFF0C0", 40.0), sun=0.0, den_cua=30000.0, ghi="Dutch 7°, bám sau vai leo tới cửa thép khép hờ"),
    "C12": dict(tg=4.0, ten="C12_loa_trang", pose=pose_c12, hien=(), mat=False, cua=24.0, may=False, kl=False,
                nen=("#FFF3CC", 70.0), sun=0.0, den_cua=30000.0, ghi="POV sát khe cửa: lóa vàng trắng"),
    "C13": dict(tg=6.0, ten="C13_qua_kinh_lup", pose=pose_c13, hien=("duong",), mat=False, cua=72.0, may=True, kl=True,
                nen=("#FFF3CC", 45.0), sun=0.0, den_cua=30000.0, ghi="POV qua vòng kính lúp đồng nứt: bóng cỗ máy"),
}


def dat_trang_thai(ma, u, dim=False):
    c = CANH[ma]
    for ten, n in NV.items():
        hien(n.goc, ten in c["hien"])
    hien_kl(False)
    for o in MAY:
        o.hide_render = o.hide_viewport = not c["may"]
    dat_cua(c["cua"])
    for o in SONG:
        o.hide_render = o.hide_viewport = ma == "C13"
    mau, manh = c["nen"]
    dat_nen_sang("#FFD27A" if dim else mau, 0.55 if dim else manh)
    DEN["sun"].energy = c["sun"]
    DEN["cua"].energy = 1500.0 if dim else c["den_cua"]
    c["pose"](u)
    bpy.context.view_layer.update()


def tao_may():
    cam = chung.tao_may("may_t2h2")
    cam.data.clip_start = 0.04
    return cam


# ------------------------------------------------------------ kiểm tra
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
        for ten, n in nguoi.items():
            r = check_safe_frame.kiem_khung_an_toan(sc, cam, nguoi, ten, ma_canh=ten, ngoai_le=set(),
                                                     cao_dau=n.cao, cao_mat=n.cao * check_safe_frame.dang_duong.TI_LE_MAT)
            if r["muc"] != "OK":
                kq["khung"].append((u, ten, r["muc"], r["ly_do"], r["head_uv"], r["face_uv"]))
    return kq


def vong_kinh_px(res):
    """Tâm và bán kính ngoài (pixel) của vành kính lúp trên ảnh, để ghép lớp dịu lóa."""
    sc, cam = nen.SC, nen.SC.camera
    c = Vector(KL_GOC.matrix_world.translation)
    phai = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    uv0 = world_to_camera_view(sc, cam, c)
    uv1 = world_to_camera_view(sc, cam, c + phai * 0.099)        # bán kính ngoài của vành kính lúp
    nut = []
    for p1, p2 in (((0.045, -0.008, 0.050), (0.012, -0.008, 0.016)), ((0.032, -0.008, 0.034), (0.055, -0.008, 0.012))):
        seg = []
        for q in (p1, p2):
            uv = world_to_camera_view(sc, cam, KL_GOC.matrix_world @ Vector(q))
            seg.append((uv.x * res[0], (1 - uv.y) * res[1]))
        nut.append(seg)
    return dict(cx=uv0.x * res[0], cy=(1 - uv0.y) * res[1], r=abs(uv1.x - uv0.x) * res[0], r_trong=0.77 / 0.99, nut=nut)


# ------------------------------------------------------------ chính
def tham_so():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--ra", required=True)
    p.add_argument("--canh", default="C08,C09,C10,C11,C12,C13")
    p.add_argument("--u", default="0,1")
    p.add_argument("--res", default="540x960")
    p.add_argument("--mau", type=int, default=16)
    p.add_argument("--kiem", action="store_true")
    p.add_argument("--luoi", action="store_true")
    p.add_argument("--cam", default="", help="gỡ lỗi: x,y,z,tx,ty,tz,lens đè máy quay khi --luoi")
    p.add_argument("--luu-blend", action="store_true", dest="luu")
    return p.parse_args(a)


def ve(ra, ten):
    nen.SC.render.filepath = os.path.join(ra, ten)
    bpy.ops.render.render(write_still=True)


def main():
    a = tham_so()
    res = tuple(int(v) for v in a.res.split("x"))
    nen.khoi_tao()
    san_ngoai()
    tuong_thap()
    cau_thang()
    cua_thep()
    nen_sang()
    may_khong_lo()
    manh_moi()
    anh_sang()
    duong_moi()
    tao_kinh_lup()
    tao_may()
    AS.cau_hinh_render(res, a.mau, scene=nen.SC)
    nen.SC.frame_set(7)
    os.makedirs(a.ra, exist_ok=True)
    if a.luu:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.ra, "long_thap_da.blend"), copy=True)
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
        with open(os.path.join(a.ra, "kiem-t2-hoi2.json"), "w", encoding="utf-8") as f:
            json.dump(kq, f, ensure_ascii=False, indent=1, default=str)
        return
    if a.luoi:
        for ma in ds_canh:
            u = LUOI_U[ma]
            dat_trang_thai(ma, u)
            if a.cam:
                v = [float(x) for x in a.cam.split(",")]
                cam_nhin(v[0:3], v[3:6], v[6])
            if ma == "C13":                                   # hai lớp: lóa gắt (a) và lớp dịu qua kính (b); ghép ở ghep_hoi2.py
                with open(os.path.join(a.ra, "c13_mask.json"), "w", encoding="utf-8") as f:
                    json.dump(vong_kinh_px(res), f)
                ve(a.ra, "luoi_C13_a")
                dat_trang_thai(ma, u, dim=True)
                ve(a.ra, "luoi_C13_b")
            else:
                ve(a.ra, "luoi_%s" % ma)
            print("ANH", ma, u, flush=True)
        return
    for ma in ds_canh:
        for u in ds_u:
            dat_trang_thai(ma, u)
            ve(a.ra, "%s_u%.2f" % (CANH[ma]["ten"], u))
            print("ANH", ma, u, flush=True)


if __name__ == "__main__":
    main()
