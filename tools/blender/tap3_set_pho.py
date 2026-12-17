"""Tập 3 "Điểm May Mắn 01", SET 1: PHỐ MAY MẮN (tap3_pho.blend). Phố dài ~35 m dọc +Y, 4 người (Dương/Minh/Bé Na/Chú Tư + LED 01/88/99), 4 máy.

blender -b --factory-startup --python-exit-code 1 -P tap3_set_pho.py -- [--ra <.blend>] [--luoi <ảnh.jpg>] [--ghi-de] [--khong-render] [--cam Cam_Test_04]
Không ghi đè .blend đã có (giữ góc máy chủ sở hữu đã chỉnh) trừ khi có --ghi-de.
Ánh sáng: anh_sang_ro.ap_dung("NGAY_SANG") (AgX Punchy khoá trong module). Cảnh: do_canh_hien_dai (vat_lieu_ro). Biển/LED: tap3_dao_cu. Người: tap3_chung.
Bố cục: lòng đường x = ±1,9; vỉa hè x = ±1,9..±4,9; mặt tiền nhà x = ±4,9; nhà chặn cuối phố y = 26.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import actions_ro
import anh_sang_ro as AS
import check_intersect
import chinh_rig_ro
import do_canh_hien_dai as DCH
import goc_pho_ro as pho
import lookdev_ro
import nen
import tap3_chung as chung
import tap3_dao_cu as DC
import vat_lieu_ro as VL
import ve_trang_phuc
from dien_xuat import dien

OUT = r"C:\Projects\kenh-duongroblox2-out\tap3-diem-may-man"
XF, HALF, Y0, Y1 = 4.9, 1.9, -9.0, 26.0
BAN_CAO = 0.82
PI2 = math.pi / 2
DUONG_Y = 13.6                            # hàng ngang của cặp Dương - Minh (đứng đối diện nhau dọc vỉa hè trái, cách 0,9 m)
TUONG_QUAY = (-3.3, 11.2)                 # tâm quầy bánh Chú Tư
QUAY_BT = (-3.75, 16.1)                   # tâm quầy Bốc Thăm
V_DUONG, V_MINH = (-3.4, DUONG_Y - 0.45), (-3.4, DUONG_Y + 0.45)

# (tên, vị trí, điểm nhìn, tiêu cự mm)
MAY = {
    "Cam_Test_01": ((0.0, -5.0, 2.1), (0.0, 20.0, 3.0), 28),
    "Cam_Test_02": ((0.9, 2.5, 1.5), (-3.0, 12.0, 2.0), 36),
    "Cam_Test_03": ((1.3, 21.8, 1.5), (-3.4, 14.9, 1.6), 32),
    "Cam_Test_04": ((2.0, DUONG_Y, 0.95), None, 35),     # đứng trên vỉa hè phải (z 0,95), ngước 5 độ, nhìn ngang sang cặp Dương 01 - Minh 88 trước mặt tiền trái
}

CAM_VANG = ("#F6E7C1", "#FBE79A", "#F9D3A8", "#E9A56B", "#BFE3D6", "#BBD9F0", "#F4C7C3")
# (y0, y1, tầng, màu tường, kiểu, màu cửa, hiên (màu1, màu2) hoặc None)
DAY_TRAI = [
    (Y0, -2.6, 2, "#F6E7C1", "da", "#2E7D8C", None), (-2.6, 2.8, 3, "#BFE3D6", "da", "#C2410C", ("#2F9E6B", "#FBF6EA")),
    (2.8, 8.2, 2, "#FBE79A", "da", "#1D4ED8", None), (8.2, 14.2, 2, "#F9D3A8", "gach", "#7C3A16", ("#F28C28", "#FBF6EA")),
    (14.2, 19.4, 3, "#BBD9F0", "da", "#2E7D8C", None), (19.4, 26.0, 2, "#E9A56B", "gach", "#F4EFE4", None)]
DAY_PHAI = [
    (Y0, -3.0, 3, "#FBE79A", "da", "#C2410C", None), (-3.0, 2.4, 2, "#F4C7C3", "da", "#2E7D8C", ("#2F6FDE", "#FBF6EA")),
    (2.4, 7.8, 3, "#E9A56B", "gach", "#1D4ED8", None), (7.8, 14.4, 2, "#F6E7C1", "da", "#7C3A16", None),
    (14.4, 20.0, 3, "#BFE3D6", "da", "#C2410C", None), (20.0, 26.0, 2, "#BBD9F0", "da", "#2E7D8C", ("#F2B01E", "#FBF6EA"))]


def go(mau="#B9763B"):
    return DCH._m(VL.van_go, mau=mau, mau2=DCH.toi(mau, 0.72), ti_le=(1, 1, 1))


def son(mau):
    return DCH._m(VL.da_cong_trinh, mau=mau, mau2=DCH.toi(mau, 0.88), bump=0.04, ti_le=(1, 1, 1))


def hop(ten, loc, size, mat, rot=(0, 0, 0), kind="cube"):
    return DCH._vat(ten, loc, size, mat, rot, kind)


# ------------------------------------------------------------ phố: đường, hai dãy nhà, cuối phố
def pho_nen_nha():
    DCH.via_he_long_duong(Y1 - Y0 + 4.0, 2 * HALF, XF - HALF, y0=Y0, qua_duong_y=3.3)
    for s, ds in ((-1, DAY_TRAI), (1, DAY_PHAI)):
        for i, (y0, y1, tang, mau, kieu, cua, hien) in enumerate(ds):
            n = "%s%d" % ("t" if s < 0 else "p", i)
            DCH.nha_pho(n, (s * XF, (y0 + y1) / 2, 0), y1 - y0, 7.0, tang, mau, kieu, xoay_z=-s * PI2, cua_mau=cua)
            if hien:
                DCH.mai_hien(n, (s * XF, (y0 + y1) / 2, 2.65), min(4.2, y1 - y0 - 1.2), 1.3, hien[0], hien[1], xoay_z=-s * PI2)
    for x0, x1, cao_t, mau, ys in ((-XF - 1.2, -1.3, 3, "#FBE79A", Y1), (-1.3, 1.9, 4, "#F4C7C3", Y1), (1.9, XF + 1.2, 3, "#BFE3D6", Y1),
                                   (-9.0, -3.0, 5, "#BBD9F0", Y1 + 5.5), (-3.0, 3.6, 6, "#F6E7C1", Y1 + 5.5), (3.6, 9.5, 4, "#E9A56B", Y1 + 5.5)):
        DCH.nha_pho("chan%d" % int(x0 * 10), ((x0 + x1) / 2, ys, 0), x1 - x0, 4.0, cao_t, mau, "gach" if cao_t == 3 else "da", cua_mau="#7C3A16")
    for s in (-1, 1):                                                                       # tường rào hai bên đầu phố: không hở khoảng không
        sz = (0.3, Y1 - Y0 + 4.0, 8.0)
        hop("nen_ranh", (s * 9.4, (Y0 + Y1) / 2, 4.0), sz, DCH._m(VL.da_cong_trinh, mau="#E9DFC9", mau2="#CFC3A8", bump=0.1, ti_le=sz))
    for x in (-3.3, 3.5):
        DCH.cay_pho(x, Y1 - 1.2, 0.8)


def pho_do_dac():
    for y in (-2.5, 6.2, 15.8, 22.0):
        DCH.cot_den_day_den(((-2.15, y), (2.15, y)), z_day=4.6, mau_goc=int(y) % 5)
    for x, y, to in ((-2.45, -3.5, 0.8), (-2.45, 2.2, 0.75), (2.45, -5.0, 0.8), (2.45, 5.7, 0.75), (2.45, 18.0, 0.8), (2.45, 24.0, 0.78)):
        DCH.cay_pho(x, y, to)
    for x, y, h in ((-4.5, -2.6, "#F2557A"), (-4.5, 2.8, "#FFD54A"), (-4.5, 19.4, "#FF8A3D"), (4.5, -3.0, "#FFD54A"), (4.5, 2.4, "#F2557A"),
                    (4.5, 7.8, "#FF8A3D"), (4.5, 14.4, "#FFFFFF"), (4.5, 20.0, "#F2557A")):
        DCH.cum_do_via_he((x, y, 0), "chau_cay", mau=h)
    DCH.cum_do_via_he((4.55, 8.9, 0), "thung_rac")
    DCH.cum_do_via_he((-4.55, 1.4, 0), "thung_rac")
    DCH.cum_do_via_he((-3.6, 4.3, 0), "ban_ghe", mau="#F2B01E")
    DCH.cum_do_via_he((-3.6, 6.7, 0), "ban_ghe", mau="#38BDF8")
    DCH.cum_do_via_he((-4.35, 8.5, 0), "bao_bot", xoay_z=0.3)
    DCH.cum_do_via_he((-4.2, 7.85, 0), "bao_bot", xoay_z=-0.4)
    # 4 biển treo vuông góc mặt tiền, mỗi biển một màu bản sắc
    for chu, s, y, nen_, mau, vien in (("CÀ PHÊ", -1, 5.45, "#3B2314", "#FFE9C7", "#C58B4A"), ("TRÀ SỮA", 1, 5.1, "#F472B6", "#FFFFFF", "#9D174D"),
                                       ("TẠP HOÁ", -1, 19.9, "#B91C1C", "#FFE8A3", "#F59E0B"), ("HIỆU SÁCH", -1, 22.9, "#166534", "#FFFBEB", "#FACC15")):
        DCH.bien_treo_vuong_goc("bt_" + chu.replace(" ", "_"), chu, (s * XF, y, 2.3), nen_, mau, vien, xoay_z=-s * PI2)


def bien_pho():
    y, z = 17.0, 6.35
    km = DCH._m(VL.ong_kim_loai, mau="#2F3B4A")
    hop("cot_dam_ngang", (0, y + 0.18, z + 0.45), (2 * XF - 0.1, 0.12, 0.12), km)
    for s in (-1, 1):
        hop("cot_dam_dau", (s * (XF - 0.2), y + 0.18, z + 0.20), (0.34, 0.20, 0.7), km)
    for dx in (-1.8, 1.8):
        hop("cot_dam_day", (dx, y + 0.12, z + 0.42), (0.04, 0.04, 0.30), km)
    DC.bien_boi_canh("cot_bien_pho", "PHỐ MAY MẮN", (0, y, z - 0.10), co=(4.6, 1.05))


# ------------------------------------------------------------ Tiệm Bánh Chú Tư + Quầy Bốc Thăm
def banh(x, y, z, loai, k):
    m = son(("#E3A04A", "#C9803A", "#F0B35E")[k % 3])
    if loai == "baguette":
        DCH._bo("ban_banh", (x, y, z + 0.06), (0.52, 0.11, 0.11), son("#D99A4E"), 0.04, rot=(0, 0, 0.35))
    elif loai == "tron":
        DCH._bo("ban_banh", (x, y, z + 0.08), (0.20, 0.20, 0.16), m, 0.07)
    elif loai == "croissant":
        DCH._bo("ban_banh", (x, y, z + 0.06), (0.22, 0.11, 0.11), son("#E9A94F"), 0.045, rot=(0, 0, 0.5))
    elif loai == "donut":
        hop("ban_banh_donut", (x, y, z + 0.035), (0.17, 0.17, 0.07), son(("#F472B6", "#7C3F1D", "#FCD34D")[k % 3]), kind="cyl")
    elif loai == "banh_kem":
        hop("ban_banh_kem", (x, y, z + 0.06), (0.26, 0.26, 0.12), son("#FBCFE8"), kind="cyl")
        hop("ban_banh_kem", (x, y, z + 0.15), (0.20, 0.20, 0.07), son("#FFFFFF"), kind="cyl")
        hop("ban_banh_kem", (x, y, z + 0.215), (0.06, 0.06, 0.06), son("#E11D48"), kind="cau")


def tiem_banh():
    xq, yq = TUONG_QUAY
    # hiên cam (mai_hien trong pho_nen_nha) rộng 4,2 m ra tới x = -3,6; biển dựng ở mép hiên, hiện trọn trong Cam_Test_02
    DC.bien_boi_canh("cot_bien_tiem_banh", "TIỆM BÁNH CHÚ TƯ", (-XF + 1.45, 11.2, 3.05), co=(3.3, 0.78), xoay_z=PI2)
    km = DCH._m(VL.ong_kim_loai, mau="#3A3F4A")
    for dy in (-1.45, 1.45):
        hop("cot_bien_tiem_banh_chan", (-XF + 1.45, 11.2 + dy, 2.62), (0.06, 0.06, 0.42), km)
    hop("ban_banh_than", (xq, yq, (BAN_CAO - 0.06) / 2), (0.62, 2.2, BAN_CAO - 0.06), go("#B9763B"))
    hop("ban_banh_chan", (xq, yq, 0.05), (0.68, 2.26, 0.10), go("#7E4E2A"))
    hop("ban_banh_mat", (xq, yq, BAN_CAO - 0.03), (0.70, 2.30, 0.06), son("#FFF4DE"))
    hop("ban_banh_ke", (xq, yq, BAN_CAO + 0.34), (0.56, 2.1, 0.03), son("#FFF4DE"))
    for sx in (-1, 1):
        for sy in (-1, 1):
            hop("ban_banh_cot", (xq + sx * 0.31, yq + sy * 1.07, BAN_CAO + 0.30), (0.035, 0.035, 0.60), go("#7E4E2A"))
    hop("ban_banh_nap", (xq, yq, BAN_CAO + 0.61), (0.70, 2.28, 0.035), go("#7E4E2A"))
    hop("ban_banh_kinh_truoc", (xq + 0.31, yq, BAN_CAO + 0.30), (0.012, 2.1, 0.55), DCH._m(VL.kinh_bong, mau="#CFEFFF", alpha=0.2))
    for i in range(10):
        y = yq - 0.98 + i * 0.218
        banh(xq - 0.10, y, BAN_CAO, ("tron", "croissant", "donut", "tron", "donut")[i % 5], i)
        banh(xq + 0.12, y + 0.05, BAN_CAO, ("donut", "tron", "croissant", "donut", "tron")[i % 5], i + 1)
    for i in range(3):
        banh(xq - 0.10, yq - 0.70 + i * 0.70, BAN_CAO + 0.345, "banh_kem", 0)
        banh(xq + 0.12, yq - 0.35 + i * 0.70, BAN_CAO + 0.345, "baguette", 0)
    hop("ban_banh_thung", (-3.7, 9.2, 0.18), (0.55, 0.45, 0.36), go("#C98A45"))
    DCH._bo("ban_banh", (-3.7, 9.2, 0.46), (0.40, 0.30, 0.22), son("#E3A04A"), 0.08)


def quay_boc_tham():
    xq, yq = QUAY_BT
    do, vang = son("#D62828"), go("#E5B52E")
    hop("ban_bt_khan", (xq, yq, (BAN_CAO - 0.07) / 2), (0.74, 2.64, BAN_CAO - 0.07), do)
    hop("ban_bt_via_duoi", (xq + 0.375, yq, 0.10), (0.02, 2.66, 0.20), vang)
    hop("ban_bt_via_giua", (xq + 0.375, yq, 0.45), (0.02, 2.66, 0.07), vang)
    hop("ban_bt_mat", (xq, yq, BAN_CAO - 0.035), (0.82, 2.72, 0.07), vang)
    for i in range(8):
        hop("ban_bt_co", (xq + 0.375, yq - 1.05 + i * 0.30, 0.62), (0.02, 0.16, 0.16), (vang, son("#FFFFFF"))[i % 2], rot=(math.pi / 4, 0, 0))
    for sy in (-1, 1):
        hop("cot_bt_tru", (xq - 0.20, yq + sy * 1.65, 1.75), (0.09, 0.09, 3.5), go("#8A5530"), kind="cyl")
    hop("cot_bt_dam", (xq - 0.20, yq, 3.52), (0.09, 3.4, 0.09), go("#8A5530"))
    DC.bien_boi_canh("cot_bien_boc_tham", "BỐC THĂM TRÚNG LỚN", (xq + 0.15, yq, 3.0), co=(2.7, 0.64), xoay_z=PI2)
    DC.hop_boc_tham("hop_boc_tham", (xq + 0.10, yq - 0.45, BAN_CAO + 0.003), xoay_z=PI2)


# ------------------------------------------------------------ nhân vật + bảng LED
def nhan_vat():
    cac = {}
    ke = [("duong", (V_DUONG[0], V_DUONG[1], 0.0), -0.55, "dung_noi", 0.45, "cuoi_nua", dict(phu_kien=())),
          ("minh", (V_MINH[0], V_MINH[1], 0.0), math.pi + 0.55, "dung_tho", 0.8, "quyet_tam", {}),
          ("be_na", (-2.60, 15.7, 0.0), -PI2 - 0.5, "chi_tay", 0.6, "chao", {}),
          ("chu_tu", (-4.15, TUONG_QUAY[1] - 0.1, 0.0), -PI2 - 0.55, "dua_do_truoc", 0.6, "cuoi_nua", {})]
    for kh, vt, hg, hd, t, mat, ghi in ke:
        cac[kh] = (chung.nguoi(kh, vt, hg, **ghi), hd, t, mat)
    lookdev_ro.min_nhua([n.goc for n, *_ in cac.values()])
    for kh, (n, hd, t, mat) in cac.items():
        dien(n.goc, n.ma, mat, giu_dang=True)
        actions_ro.ap_dang(n.goc, actions_ro.dang(hd, t))
        chinh_rig_ro.cham_dat(n.goc, 0.0)
    return {kh: v[0] for kh, v in cac.items()}


def dinh_dau(arm):
    dg = bpy.context.evaluated_depsgraph_get()
    zs = []
    for o in lookdev_ro.luoi_cua(arm):
        if o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        zs += [(ev.matrix_world @ v.co).z for v in me.vertices]
        ev.to_mesh_clear()
    return max(zs)


def bang_diem(nv):
    for kh, so in (("duong", "01"), ("minh", "88"), ("be_na", "99")):
        n = nv[kh]
        vt = (n.goc.location.x, n.goc.location.y, dinh_dau(n.goc) + 0.34)
        z0 = 0.87 if kh != "be_na" else math.atan2(0.0 - vt[0], -(5.0 - vt[1]))    # 01/88 xoay về phía máy Cam_02 và Cam_04
        DC.bang_diem_noi("so_led_" + kh, so, vt, xoay_z=z0)
        DC.bang_diem_noi("so_led_" + kh + "_sau", so, vt, xoay_z=z0 + math.pi)


# ------------------------------------------------------------ ánh sáng, máy, render
def den():
    """NGAY_SANG khoá cứng trong anh_sang_ro (nắng #FFF1D8 4,5, ambient 0,45, fill 0,25): không chỉnh ở đây trừ hướng nắng."""
    AS.ap_dung("NGAY_SANG", goc_nang=(-40, 38))


def may_quay():
    col = bpy.data.collections.new("Cameras")
    nen.SC.collection.children.link(col)
    for ten, (vt, dich, lens) in MAY.items():
        if dich is None:                                          # máy vỉa hè ngước 5 độ, ngắm điểm giữa Dương và Minh
            mx, my = (V_DUONG[0] + V_MINH[0]) / 2, DUONG_Y
            d = math.hypot(mx - vt[0], my - vt[1])
            dich = (mx, my, vt[2] + d * math.tan(math.radians(5.0)))
        cd = bpy.data.cameras.new(ten)
        cd.sensor_fit, cd.sensor_height, cd.lens = "VERTICAL", 36.0, lens
        cd.clip_start, cd.clip_end = 0.05, 200.0
        cd.dof.use_dof = False
        o = bpy.data.objects.new(ten, cd)
        col.objects.link(o)
        o.location = vt
        o.rotation_euler = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y").to_euler()
    nen.SC.camera = bpy.data.objects["Cam_Test_01"]


def cau_hinh(sat):
    AS.cau_hinh_render((540, 960), 24, scene=nen.SC)        # AgX + AgX - Punchy đã khoá trong module
    for g in bpy.data.node_groups:
        for nd in g.nodes:
            if nd.bl_idname == "CompositorNodeHueSat":
                nd.inputs["Saturation"].default_value = sat
    nen.SC.view_layers[0].eevee.ambient_occlusion_distance = 1.0
    print("VIEW %s look=%s exposure=%.2f" % (nen.SC.view_settings.view_transform, nen.SC.view_settings.look, nen.SC.view_settings.exposure), flush=True)


def kiem_giao(nv):
    bo = check_intersect.BoKiemGiaoCat(nen.SC)
    loi = []
    for ten in MAY:
        loi += [(ten,) + tuple(map(str, x)) for x in bo.kiem_khung(dict(nv), cam=bpy.data.objects[ten])]
    kq = sorted({x[1:] for x in loi})
    print("KIEM_INTERSECT cap_loi=%d" % len(kq), flush=True)
    for x in kq[:20]:
        print("    giao", x, flush=True)
    return kq


MA_GHEP = r'''
import json, sys
from PIL import Image, ImageDraw, ImageFont
ds, ra, nhan = json.loads(sys.argv[1])
anh = [Image.open(p).convert("RGB") for p in ds]
w, h = anh[0].size
luoi = Image.new("RGB", (w * 2, h * 2), (20, 20, 24))
f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34)
for i, (im, ten) in enumerate(zip(anh, nhan)):
    x, y = (i % 2) * w, (i // 2) * h
    luoi.paste(im, (x, y))
    d = ImageDraw.Draw(luoi)
    d.rectangle((x + 10, y + 10, x + 10 + 18 * len(ten) + 20, y + 58), fill=(10, 10, 14))
    d.text((x + 20, y + 14), ten, fill=(255, 255, 255), font=f)
luoi.save(ra, quality=93)
'''


def render_luoi(ra_luoi, thu_muc, chi_cam=None):
    sc = nen.SC
    sc.render.image_settings.file_format = "PNG"
    ds = []
    for ten in (chi_cam.split(",") if chi_cam else MAY):
        sc.camera = bpy.data.objects[ten]
        sc.render.filepath = os.path.join(thu_muc, ten + ".png")
        bpy.ops.render.render(write_still=True)
        ds.append(sc.render.filepath)
        print("RENDER", sc.render.filepath, flush=True)
    if chi_cam:
        return
    r = subprocess.run([ve_trang_phuc.tim_python_pillow(), "-c", MA_GHEP, json.dumps([ds, ra_luoi, list(MAY)])], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError("ghép lưới lỗi: " + r.stderr[-800:])
    print("LUOI", ra_luoi, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ra", default=os.path.join(OUT, "tap3_pho.blend"))
    p.add_argument("--luoi", default=os.path.join(OUT, "luoi-set-pho-tap3.jpg"))
    p.add_argument("--ghi-de", action="store_true")
    p.add_argument("--khong-render", action="store_true")
    p.add_argument("--cam", default=None, help="chỉ render các máy này (cách nhau dấu phẩy), không ghép lưới, không lưu .blend")
    p.add_argument("--sat", type=float, default=1.15)
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    ra = os.path.abspath(a.ra)
    if os.path.exists(ra) and not a.ghi_de and not a.cam:
        raise SystemExit("đã có %s (có thể chứa góc máy đã chỉnh). Thêm --ghi-de nếu muốn dựng lại." % ra)
    nen.khoi_tao()
    pho_nen_nha()
    pho_do_dac()
    bien_pho()
    tiem_banh()
    quay_boc_tham()
    nv = nhan_vat()
    bang_diem(nv)
    den()
    may_quay()
    cau_hinh(a.sat)
    bpy.context.view_layer.update()
    kq = kiem_giao(nv)
    if not a.cam:
        os.makedirs(os.path.dirname(ra), exist_ok=True)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=ra)
        print("DA_LUU", ra, flush=True)
    if not a.khong_render:
        render_luoi(os.path.abspath(a.luoi), tempfile.mkdtemp(prefix="set_pho_"), a.cam)
    print("TONG giao_cat=%d" % len(kq), flush=True)


if __name__ == "__main__":
    main()
