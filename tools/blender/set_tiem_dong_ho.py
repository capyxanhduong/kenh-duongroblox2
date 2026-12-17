"""Bối cảnh tiệm đồng hồ + 2 nhân vật + 10 máy Cam_S01..Cam_S10, lưu thành .blend (mở GUI chỉnh máy được).

blender -b --factory-startup --python-exit-code 1 -P set_tiem_dong_ho.py -- [--ra <file.blend>] [--cutlist <file.json>] [--ghi-de]
Không ghi đè .blend đã có (giữ góc máy chủ sở hữu đã chỉnh) trừ khi có --ghi-de.
"""
import argparse
import math
import os
import random
import sys

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import anh_sang_ro as AS
import bien_hieu
import chinh_rig_ro
import goc_pho_ro as pho
import nen
import render_cutlist

RA_MAC_DINH = os.path.abspath(os.path.join(D, "..", "..", "..", "kenh-duongroblox2-out", "benchmark-15s", "tiem_dong_ho.blend"))
TUONG, TUONG_DAM, GO, GO_DAM, VIEN = "#F2E3C2", "#E3CC9F", "#B97B41", "#7E4E2A", "#FFF8EA"
QUAY_CAO = 0.82
MAN = (-0.02, 0.05)                  # màn hình LED trên quầy (x, y)
rnd = random.Random(5)

# (vị trí, điểm nhìn, tiêu cự): khung ĐẦU của mỗi shot
MAY = {
    "Cam_S01": ((0.22, -0.45, 1.72), (0.0, -4.2, 1.40), 26),
    "Cam_S02": ((-0.92, -1.20, 1.76), (-1.02, 2.2, 1.90), 65),
    "Cam_S03": ((1.55, -2.20, 1.90), (-0.12, 0.60, 1.24), 40),
    "Cam_S04": ((0.42, 1.05, 1.50), (0.02, -0.80, 1.34), 55),
    "Cam_S05": ((1.35, -1.55, 2.75), (0.20, -0.14, 0.91), 52),
    "Cam_S06": ((0.36, -1.45, 1.36), (0.0, 0.80, 1.30), 55),
    "Cam_S07": ((0.18, -2.22, 1.30), (-0.02, 0.05, 0.89), 70),
    "Cam_S08": ((-0.30, 0.95, 1.50), (0.0, -0.82, 1.34), 60),
    "Cam_S09": ((3.48, -0.68, 1.00), (0.0, 0.10, 1.16), 28),
    "Cam_S10": ((0.44, 0.70, 1.02), (0.10, -0.78, 1.32), 45),
}


def hop(ten, loc, size, mau, rot=(0, 0, 0), kind="cube", rough=0.55, emit=0.0):
    return nen.vat(ten, kind, loc, size, rot, rgb=pho.hx(mau), rough=rough, emit=emit)


def dong_ho_khoi(ten, x, y, z, to, mau):
    """Đồng hồ để kệ: thân khối, mặt tròn trắng quay về -Y, hai kim."""
    hop(ten, (x, y, z), (0.30 * to, 0.16, 0.34 * to), mau)
    hop(ten + "_mat", (x, y - 0.085, z + 0.02), (0.22 * to, 0.012, 0.22 * to), "#FFF8E7", rot=(0, 0, 0))
    for so, goc, dai in ((1, -1.05, 0.075), (2, 1.05, 0.095)):       # kim chỉ 10:10
        hop(ten + "_kim%d" % so, (x + math.sin(goc) * dai * to / 2, y - 0.095, z + 0.02 + math.cos(goc) * dai * to / 2),
            (0.016, 0.006, dai * to), "#2A2118", rot=(0, goc, 0))


def phong():
    # sàn ván + phố ngoài (tên bắt đầu "san"/"nen": được đứng lên)
    for i in range(24):
        x = -3.6 + 0.15 + i * 0.30
        hop("san_van", (x, -0.9, -0.06), (0.292, 6.6, 0.12), ("#C99257", "#BD864D", "#D29C60")[i % 3], rough=0.6)
    hop("nen_via_he", (0, -5.4, -0.075), (14, 2.4, 0.12), "#D9CBAA", rough=0.8)
    hop("nen_duong", (0, -8.6, -0.12), (30, 4.0, 0.12), "#7A7D84", rough=0.8)
    hop("nen_xa", (0, -13.0, -0.10), (30, 4.8, 0.12), "#CDBF9F", rough=0.8)
    # tường sau và hai tường hông
    hop("tuong_sau", (0, 2.36, 3.3), (7.4, 0.18, 6.6), TUONG)
    hop("tuong_sau_chan", (0, 2.25, 0.45), (7.2, 0.05, 0.9), TUONG_DAM)
    hop("tuong_sau_chi", (0, 2.23, 0.93), (7.2, 0.07, 0.07), GO_DAM)
    for s in (-1, 1):
        hop("tuong_hong", (s * 3.69, -0.9, 3.3), (0.18, 6.7, 6.6), TUONG)
        hop("tuong_hong_chan", (s * 3.58, -0.9, 0.45), (0.05, 6.6, 0.9), TUONG_DAM)
    # mặt tiền kính ở y = -4.2: bệ thấp, khung đứng, đà ngang; cửa mở ở giữa
    for s in (-1, 1):
        hop("tuong_be", (s * 2.15, -4.2, 0.36), (2.9, 0.20, 0.72), GO)
        hop("cua_be_tren", (s * 2.15, -4.2, 0.74), (2.95, 0.26, 0.08), VIEN)
        for x in (0.70, 2.15, 3.55):
            hop("cua_khung", (s * x, -4.2, 1.50 if x > 0.8 else 1.50), (0.10, 0.14, 3.0), VIEN)
    hop("cua_da_cua", (0, -4.2, 2.18), (1.5, 0.14, 0.09), VIEN)
    hop("cua_da_tren", (0, -4.2, 2.96), (7.4, 0.24, 0.24), GO_DAM)
    hop("tuong_tren", (0, -4.2, 3.35), (7.4, 0.20, 0.56), TUONG)
    # nhà bên kia đường
    for i, mau in enumerate(("#E8B98A", "#A9C8C0", "#F1DC9B", "#D9A0A0", "#B7C5E0", "#E8CDA0")):
        x = -7.5 + i * 3.0
        cao = 2.6 + (i * 7 % 4) * 0.45
        hop("nha_xa", (x, -14.6, cao / 2), (2.8, 1.0, cao), mau, rough=0.7)
        hop("nha_xa_mai", (x, -14.55, cao + 0.12), (3.0, 1.2, 0.24), "#A9604E")
        for z in (0.9, 2.0):
            for dx in (-0.65, 0.65):
                if z < cao - 0.4:
                    hop("nha_xa_cua", (x + dx, -14.08, z), (0.62, 0.08, 0.74), "#5F93B8", rough=0.3)
    for x in (-3.6, 3.3):
        pho.cay_diu(x, -11.8, 0.85)
    # kệ gỗ trên tường sau (bên phải) và hai tường hông, đầy đồng hồ khối
    mau = ("#8A4B2A", "#2F6E73", "#B8452F", "#3F5C86", "#C98A2E")
    for k, z in enumerate((1.30, 1.92, 2.54)):
        hop("ke_go_sau", (1.65, 2.13, z), (2.3, 0.30, 0.06), GO)
        for i in range(4):
            dong_ho_khoi("ke_dh_sau", 0.85 + i * 0.55, 2.11, z + 0.03 + 0.17 * (0.8 + (i + k) % 3 * 0.12),
                         0.8 + (i + k) % 3 * 0.12, mau[(i + 2 * k) % 5])
        for s in (-1, 1):
            hop("ke_go_hong", (s * 3.43, -1.5, z), (0.34, 3.0, 0.06), GO)
            for i in range(5):
                hop("ke_dh_hong", (s * 3.43, -2.7 + i * 0.58, z + 0.18), (0.20, 0.26, 0.28 + 0.04 * ((i + k) % 3)), mau[(i + k) % 5])
                hop("ke_dh_hong_mat", (s * 3.325, -2.7 + i * 0.58, z + 0.19), (0.012, 0.17, 0.17), "#FFF8E7")
    # đồng hồ quả lắc đứng góc trái
    hop("ke_qua_lac", (-2.35, 2.05, 1.05), (0.46, 0.34, 2.1), GO_DAM)
    hop("ke_qua_lac_mat", (-2.35, 1.86, 1.72), (0.34, 0.03, 0.34), "#FFF8E7")
    hop("ke_qua_lac_qua", (-2.35, 1.86, 0.95), (0.14, 0.03, 0.14), "#E8B53C", rough=0.3)
    # đồng hồ treo tường 11:58
    hop("treo_dh_vien", (-1.02, 2.255, 2.12), (0.66, 0.66, 0.04), GO_DAM, rot=(math.pi / 2, 0, 0), kind="cyl")
    bien_hieu.tam("dong_ho_mat", bien_hieu.dam_bao("dong_ho", gio=11, phut=58), (-1.02, 2.225, 2.12), (0.64, 0.64), trong_suot=True)
    hop("ke_go_duoi_dh", (-1.02, 2.14, 1.30), (0.95, 0.26, 0.05), GO)
    for i, m in enumerate(("#2F6E73", "#B8452F", "#C98A2E")):
        dong_ho_khoi("ke_dh_duoi", -1.32 + i * 0.30, 2.12, 1.47, 0.8, m)
    # quầy gỗ 2,4 x 0,7 m giữa hai người
    hop("quay_than", (0, 0, (QUAY_CAO - 0.07) / 2), (2.30, 0.60, QUAY_CAO - 0.07), GO)
    for i in range(-3, 4):
        hop("quay_nep", (i * 0.32, -0.31, 0.39), (0.05, 0.02, 0.66), GO_DAM)
        hop("quay_nep_sau", (i * 0.32, 0.31, 0.39), (0.05, 0.02, 0.66), GO_DAM)
    hop("quay_mat_go", (0, 0, QUAY_CAO - 0.035), (2.40, 0.70, 0.07), "#D9A462", rough=0.4)
    # hộp đồng hồ gỗ nhỏ
    hop("quay_hop_go", (0.36, -0.03, QUAY_CAO + 0.04), (0.20, 0.15, 0.08), GO_DAM, rot=(0, 0, 0.15))
    hop("quay_hop_nap", (0.36, -0.03, QUAY_CAO + 0.088), (0.21, 0.16, 0.018), "#C98A45", rot=(0, 0, 0.15))
    hop("quay_hop_khoa", (0.348, -0.11, QUAY_CAO + 0.06), (0.035, 0.012, 0.035), "#F2C23A", rot=(0, 0, 0.15), rough=0.3)
    # biển hiệu hai mặt treo ngoài kính
    anh = bien_hieu.dam_bao("bien", chu="TIỆM ĐỒNG HỒ", nen="#1F4E5F", mau="#FFF3D6", vien="#E8B53C")
    hop("cua_bien_nen", (0, -4.46, 2.50), (1.36, 0.05, 0.37), GO_DAM)
    bien_hieu.tam("bien_truoc", anh, (0, -4.425, 2.50), (1.30, 0.295), xoay_z=math.pi)     # đọc từ trong tiệm (+Y)
    bien_hieu.tam("bien_sau", anh, (0, -4.495, 2.50), (1.30, 0.295))                       # đọc từ ngoài phố (-Y)
    for s in (-1, 1):
        hop("cua_bien_day", (s * 0.6, -4.46, 2.80), (0.025, 0.025, 0.18), "#3A4048")


def man_hinh():
    x, y = MAN
    z = QUAY_CAO + 0.155
    hop("quay_man_de", (x, y, QUAY_CAO + 0.012), (0.20, 0.12, 0.024), "#3A4048")
    hop("quay_man_co", (x, y, QUAY_CAO + 0.04), (0.06, 0.04, 0.06), "#3A4048")
    hop("quay_man_vo", (x, y, z), (0.46, 0.07, 0.25), "#22262E", rough=0.35)
    xanh = bien_hieu.dam_bao("led", chu="00:02:00", nen="#07140C", mau="#3BFF7A", vien="#12301C")
    do = bien_hieu.dam_bao("led", chu="QUÁ HẠN!", nen="#8E0B0B", mau="#FFF4D2", vien="#FF2A1F")
    for ten, dy, xoay in (("led_truoc", -0.037, 0.0), ("led_sau", 0.037, math.pi)):
        for hau, anh in (("", xanh), ("_do", do)):
            o = bien_hieu.tam(ten + hau, anh, (x, y + dy, z), (0.42, 0.21), xoay_z=xoay, phat_sang=2.2)
            o.hide_render = o.hide_viewport = hau == "_do"
    L = bpy.data.lights.new("den_do", "POINT")
    L.color, L.energy, L.shadow_soft_size = (1.0, 0.05, 0.03), 0.0, 0.12
    den = bpy.data.objects.new("den_do", L)
    nen.SC.collection.objects.link(den)
    den.location = (x + 0.30, y - 0.16, z + 0.12)
    for i in range(6):
        o = nen.vat("hat_do_%d" % i, "cau", (x + (i - 2.5) * 0.075, y - 0.08, z + 0.14), (0.034, 0.034, 0.034),
                    rgb=pho.hx("#FF2A1F"), rough=0.4, emit=3.0)
        o.hide_render = o.hide_viewport = True


def nhan_vat():
    duong = pho.goi_nguoi((0, -0.86, 0), 0.0, "duong_dung", 7, 1, 1.75, ten="Duong", la_duong=True, kieu_toc="rig",
                          mau_toc="#D8381E", ao_mau="#2B5EA7", tay_mau="#2B5EA7", quan_mau="#282D38", giay_mau="#F0F0EE",
                          hoa="ao_khoac_mo", bang_hoa=dict(trong="#F2EFE9", dai="#282D38", bien=0))
    chu = pho.goi_nguoi((0, 0.86, 0), math.pi, "duong_dung", 7, 1, 1.78, ten="chu_tiem", kieu_toc="ngan", mau_toc="#4A4D56",
                        ao_mau="#EDE6D6", quan_mau="#3A2F2A", giay_mau="#5A3A24",
                        phu_kien=(("tap_de", "#6E482E"), ("kinh_gong",)))
    for arm, vai, ma in ((duong, "duong", "duong"), (chu, "chu_tiem", "thay")):
        chinh_rig_ro.ap_dung_ty_le_ro(arm)
        arm["vai"], arm["ma"] = vai, ma


def den():
    AS.ap_dung("NGAY_SANG", cuong_do=0.9, goc_nang=(28, 44))
    for ten, vt, huong, mau, w, co in (("den_tran", (0.0, -0.8, 3.2), (0, 0.15, -1), "#FFEBCB", 75, 3.2),
                                       ("den_mat_khach", (1.0, 1.5, 2.2), (-0.45, -1.0, -0.4), "#FFF1DC", 22, 1.2),
                                       ("den_mat_chu", (-1.0, -2.0, 2.2), (0.35, 1.0, -0.3), "#FFF1DC", 30, 1.4)):
        L = bpy.data.lights.new(ten, "AREA")
        L.color, L.energy, L.size = pho.hx(mau), w, co
        L.use_shadow = ten == "den_tran"
        o = bpy.data.objects.new(ten, L)
        nen.SC.collection.objects.link(o)
        o.location = vt
        o.rotation_euler = Vector(huong).normalized().to_track_quat("-Z", "Y").to_euler()


def may_quay():
    col = bpy.data.collections.new("Cameras")
    nen.SC.collection.children.link(col)
    for ten, (vt, dich, lens) in MAY.items():
        cd = bpy.data.cameras.new(ten)
        cd.sensor_fit = "VERTICAL"
        cd.sensor_height = 36.0
        cd.lens = lens
        cd.clip_start = 0.05
        cd.dof.use_dof = False
        o = bpy.data.objects.new(ten, cd)
        col.objects.link(o)
        o.location = vt
        o.rotation_euler = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y").to_euler()
    nen.SC.camera = bpy.data.objects["Cam_S01"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ra", default=RA_MAC_DINH)
    p.add_argument("--cutlist", default=os.path.join(D, "cutlist_test_15s.json"))
    p.add_argument("--ghi-de", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    ra = os.path.abspath(a.ra)
    if os.path.exists(ra) and not a.ghi_de:
        raise SystemExit("đã có %s (có thể chứa góc máy đã chỉnh). Thêm --ghi-de nếu muốn dựng lại." % ra)
    nen.khoi_tao()
    phong()
    man_hinh()
    nhan_vat()
    den()
    may_quay()
    AS.cau_hinh_render((540, 960), 16, exposure=0.34)
    # gài sẵn diễn xuất lên timeline + đánh dấu máy theo shot: mở GUI kéo timeline là thấy đúng từng cảnh (máy KHÔNG bị keyframe)
    render_cutlist.gai_timeline(a.cutlist)
    os.makedirs(os.path.dirname(ra), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=ra)
    print("DA_LUU", ra)


if __name__ == "__main__":
    main()
