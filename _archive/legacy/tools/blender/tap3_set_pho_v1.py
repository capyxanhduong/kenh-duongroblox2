"""Tập 3 "Điểm May Mắn 01", SET 1: PHỐ MAY MẮN (tap3_pho.blend). Phố khép kín dài ~34 m dọc trục +Y, 4 nhân vật, 4 máy Cam_Test_01..04.

blender -b --factory-startup --python-exit-code 1 -P tap3_set_pho.py -- [--ra <file.blend>] [--luoi <ảnh.jpg>] [--ghi-de] [--khong-render]
Không ghi đè .blend đã có (giữ góc máy chủ sở hữu đã chỉnh) trừ khi có --ghi-de.
Bố cục: lòng đường x = ±1,9 m (xám, vạch trắng), vỉa hè lát gạch sáng x = 1,9..4,9 m, mặt tiền nhà x = ±4,9 m, nhà chặn cuối phố ở y = 26 m.
Đạo cụ và biển dùng thẳng tap3_dao_cu (không vẽ lại); người dựng bằng tap3_chung.nguoi. Chạy xong: kiểm xuyên vật, render 4 góc 540x960, ghép lưới 2x2, đo Lum.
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
import bien_hieu
import check_intersect
import chinh_rig_ro
import goc_pho_ro as pho
import lookdev_ro
import nen
import tap3_chung as chung
import tap3_dao_cu as DC
import vat_lieu_ro as VL
import ve_trang_phuc
from dien_xuat import dien

OUT = r"C:\Projects\kenh-duongroblox2-out\tap3-diem-may-man"
RA_MAC_DINH = os.path.join(OUT, "tap3_pho.blend")
LUOI_MAC_DINH = os.path.join(OUT, "luoi-set-pho-tap3.jpg")

XF = 4.9                     # mặt tiền nhà: x = -XF (dãy trái) và +XF (dãy phải)
LONG_DUONG = 1.9             # mép lòng đường (bó vỉa) |x|
Y0, Y1 = -9.0, 26.0          # đầu và cuối dãy nhà
BAN_CAO = 0.82               # mặt bàn / quầy

# (tên, vị trí, điểm nhìn, tiêu cự mm)
MAY = {
    "Cam_Test_01": ((0.0, -5.0, 2.1), (0.0, 20.0, 3.0), 28),
    "Cam_Test_02": ((0.9, 2.5, 1.5), (-3.0, 12.0, 2.0), 36),
    "Cam_Test_03": ((1.3, 21.8, 1.5), (-3.4, 14.9, 1.6), 32),
    "Cam_Test_04": ((-2.4, 10.2, 0.95), None, 35),          # ngay trên vỉa hè trái, nhìn dọc vỉa hè vào cặp Dương - Minh, ngước 5 độ
}
DUONG_Y = 13.2               # hàng ngang của Dương và Minh (Cam_Test_04 nhìn thẳng dọc phố)


def hop(ten, loc, size, mau, rot=(0, 0, 0), kind="cube", rough=0.5, emit=0.0, alpha=1.0):
    return nen.vat(ten, kind, loc, size, rot, rgb=pho.hx(mau), rough=rough, emit=emit, alpha=alpha)


def doi_ten(truoc, tien_to):
    """Vật do goc_pho_ro tạo (tên "k", "bo", "day"...) đổi sang tiền tố công trình: khớp ALLOW_LIST của check_intersect."""
    for o in list(bpy.data.objects):
        if o.name not in truoc:
            o.name = tien_to + "_" + o.name


def dung(tien_to, ham, *a, **k):
    truoc = {o.name for o in bpy.data.objects}
    kq = ham(*a, **k)
    doi_ten(truoc, tien_to)
    return kq


# ------------------------------------------------------------ nền phố
def nen_pho():
    dai = Y1 - Y0 + 4.0
    cy = (Y0 + Y1 + 4.0) / 2
    hop("nen_dat", (0, cy, -0.5), (90, dai + 40, 0.4), "#B9B4A6", rough=0.55)                  # đệm dưới mọi thứ, không hở khoảng không
    hop("nen_duong", (0, cy, -0.22), (2 * LONG_DUONG + 0.1, dai, 0.2), "#4B525E", rough=0.55)   # lòng đường xám, mặt z = -0.12
    for s in (-1, 1):
        hop("nen_via_he", (s * 3.65, cy, -0.1), (3.5, dai, 0.2), "#D8DEE9", rough=0.5)          # vỉa hè, mặt z = 0 (vật liệu da_lat gán ở vat_lieu_moi_truong)
        hop("nen_bo_via", (s * (LONG_DUONG + 0.07), cy, -0.005), (0.14, dai, 0.03), "#7B8494", rough=0.45)
    for i in range(14):                                                                        # vạch giữa đường (đứt), chừa chỗ vạch qua đường
        y = Y0 + 1.2 + i * 2.4
        if 1.0 < y < 5.6:
            continue
        hop("nen_vach_giua", (0, y, -0.115), (0.16, 1.3, 0.012), "#F1F5F9", rough=0.5)
    for i in range(6):                                                                         # vạch qua đường (ngựa vằn)
        hop("nen_vach_ngang", (-1.35 + i * 0.54, 3.3, -0.115), (0.34, 3.0, 0.012), "#F1F5F9", rough=0.5)
    for s in (-1, 1):
        hop("nen_vach_le", (s * (LONG_DUONG - 0.16), cy, -0.115), (0.10, dai, 0.012), "#F1F5F9", rough=0.5)


# ------------------------------------------------------------ hai dãy nhà phố
MAU_GACH_CAM = ("#D9884E", "#C97640", "#E49A5E")
DAY_TRAI = [      # (y0, y1, tầng, màu tường, kiểu, phụ, cửa, mái hiên)
    (Y0, -2.6, 2, "#F6E7C1", "phang", (), "#2E7D8C", None),
    (-2.6, 2.8, 3, "#BFE3D6", "phang", (), "#C2410C", "#2F9E6B"),
    (2.8, 8.2, 2, "#FBE79A", "phang", (), "#1D4ED8", None),
    (8.2, 14.2, 2, "#F9D3A8", "phang", (), "#7C3A16", "#F28C28"),                  # lô Tiệm Bánh Chú Tư: hiên sọc cam-kem
    (14.2, 19.4, 3, "#BBD9F0", "phang", (), "#2E7D8C", None),
    (19.4, 26.0, 2, "#E9A56B", "gach", MAU_GACH_CAM, "#F4EFE4", None),
]
DAY_PHAI = [
    (Y0, -3.0, 3, "#FBE79A", "phang", (), "#C2410C", None),
    (-3.0, 2.4, 2, "#F4C7C3", "phang", (), "#2E7D8C", "#2F6FDE"),
    (2.4, 7.8, 3, "#E9A56B", "gach", MAU_GACH_CAM, "#1D4ED8", None),
    (7.8, 14.4, 2, "#F6E7C1", "phang", (), "#7C3A16", None),                       # lô Quầy Bốc Thăm
    (14.4, 20.0, 3, "#BFE3D6", "phang", (), "#C2410C", None),
    (20.0, 26.0, 2, "#BBD9F0", "phang", (), "#2E7D8C", "#F2B01E"),
]


def hai_day_nha():
    for xf, n, ds in ((-XF, 1, DAY_TRAI), (XF, -1, DAY_PHAI)):
        for idx, (y0, y1, tang, mau, kieu, phu, cua, hien) in enumerate(ds):
            truoc = {o.name for o in bpy.data.objects}
            pho.nha(n, xf, y0, y1, tang, mau, kieu=kieu, phu=phu, cua=cua, hien=hien)
            moi = [o for o in bpy.data.objects if o.name not in truoc]
            than = max(moi, key=lambda o: o.scale.x * o.scale.y * o.scale.z)
            than["tuong_idx"] = idx
            doi_ten(truoc, "nha")


def nha_chan(x0, x1, y, cao, mau, mau_mai, so_cot):
    """Nhà chặn cuối phố (mặt tiền quay -Y): khối + gờ mái + lưới cửa kính xanh + cửa giữa."""
    rong = x1 - x0
    xc = (x0 + x1) / 2
    hop("nha_chan_than", (xc, y + 2.0, cao / 2), (rong - 0.05, 4.0, cao), mau, rough=0.5)
    hop("nha_chan_gio", (xc, y - 0.04, cao + 0.1), (rong + 0.2, 0.5, 0.22), "#F4EFE4")
    hop("nha_chan_mai", (xc, y + 2.0, cao + 0.28), (rong - 0.7, 3.0, 0.3), mau_mai)
    hop("nha_chan_chan_tang", (xc, y - 0.03, 0.4), (rong, 0.12, 0.8), "#7E746A")
    tang = max(2, int(cao // 3))
    for t in range(tang):
        z = 1.65 + t * (cao - 1.2) / tang
        for i in range(so_cot):
            x = x0 + rong * (i + 0.5) / so_cot
            if t == 0 and i == so_cot // 2:
                continue
            hop("nha_chan_kinh", (x, y - 0.01, z), (0.95, 0.04, 1.2), "#4A9BD6", rough=0.2)
            hop("nha_chan_khung", (x, y - 0.06, z), (1.15, 0.07, 0.10), "#F4EFE4")
            hop("nha_chan_khung", (x, y - 0.06, z - 0.65), (1.3, 0.14, 0.09), "#E6D8B8")
            for dx in (-0.55, 0.55):
                hop("nha_chan_khung", (x + dx, y - 0.06, z), (0.10, 0.08, 1.3), "#F4EFE4")
    xd = x0 + rong * ((so_cot // 2) + 0.5) / so_cot
    hop("nha_chan_cua", (xd, y - 0.02, 1.1), (1.1, 0.06, 2.2), "#7C3A16")
    hop("nha_chan_cua", (xd, y - 0.08, 2.35), (1.5, 0.12, 0.14), "#F4EFE4")


def cuoi_pho():
    """Hai lớp nhà chặn màu tươi + cụm cây khối: cuối phố khép kín, trên đầu là trời xanh."""
    nha_chan(-XF - 1.2, -1.3, Y1, 8.4, "#FBE79A", "#C2652F", 3)
    nha_chan(-1.3, 1.9, Y1, 10.2, "#F4C7C3", "#8A4F6B", 2)
    nha_chan(1.9, XF + 1.2, Y1, 8.0, "#BFE3D6", "#B04A3A", 3)
    for (x0, x1, cao, mau, mm) in ((-9.0, -3.0, 13.5, "#BBD9F0", "#6B7F9C"), (-3.0, 3.6, 16.0, "#F6E7C1", "#B5651D"),
                                   (3.6, 9.5, 12.5, "#E9A56B", "#8A4F6B")):
        nha_chan(x0, x1, Y1 + 5.5, cao, mau, mm, 3)
    dung("cay", pho.cay, -3.3, Y1 - 1.2, 0.8)
    dung("cay", pho.cay, 3.5, Y1 - 1.2, 0.8)
    for s in (-1, 1):                                                                          # tường rào đầu phố: nhà tiếp tục ra hai bên
        hop("nha_chan_hong", (s * 9.4, (Y0 + Y1) / 2, 4.0), (0.3, Y1 - Y0 + 4.0, 8.0), "#E9DFC9")


# ------------------------------------------------------------ cột đèn, cây, chậu hoa, dây đèn
def cot_den(x, y, huong):
    hop("cot_den_than", (x, y, 1.9), (0.13, 0.13, 3.8), "#2F3B4A", kind="cyl", rough=0.45)
    hop("cot_den_de", (x, y, 0.12), (0.30, 0.30, 0.24), "#2F3B4A", rough=0.45)
    hop("cot_den_tay", (x + huong * 0.28, y, 3.78), (0.62, 0.09, 0.09), "#2F3B4A", rough=0.45)
    hop("cot_den_dau", (x + huong * 0.58, y, 3.72), (0.34, 0.26, 0.14), "#FFF4D6", rough=0.4, emit=2.6)
    hop("cot_den_non", (x + huong * 0.58, y, 3.82), (0.40, 0.32, 0.06), "#2F3B4A", rough=0.45)


def day_den(y, z, vong, mau_goc=0):
    """Dây đèn treo ngang phố, võng giữa; bóng nhỏ phát sáng nhiều màu tươi."""
    a, b = Vector((-XF + 0.12, y, z)), Vector((XF - 0.12, y, z))
    pts = []
    so = 16
    for i in range(so + 1):
        u = i / so
        p = a.lerp(b, u)
        p.z -= vong * 4 * u * (1 - u)
        pts.append(p)
    for p, q in zip(pts, pts[1:]):
        nen.thanh("day_den_day", tuple(p), tuple(q), 0.025, pho.hx("#2A2F38"))
    mau = ("#FFD54A", "#FF8A3D", "#FF5C8A", "#5CD6FF", "#9BE564")
    for i, p in enumerate(pts[1:-1]):
        hop("day_den_bong", (p.x, p.y, p.z - 0.10), (0.15, 0.15, 0.15), mau[(i + mau_goc) % 5], kind="cau", rough=0.4, emit=4.5)
    for p in (pts[0], pts[-1]):
        hop("day_den_moc", (p.x, p.y, p.z), (0.12, 0.12, 0.12), "#2A2F38", rough=0.5)


def phu_pho():
    for x, y, h in ((-2.15, 0.6, 1), (-2.15, 5.0, 1), (-2.15, 20.5, 1), (-2.15, 24.5, 1),
                    (2.15, 1.5, -1), (2.15, 16.5, -1), (2.15, 22.0, -1)):
        cot_den(x, y, h)
    for x, y, to in ((-2.45, -3.5, 0.8), (-2.45, 2.2, 0.75), (2.45, -5.0, 0.8), (2.45, 5.7, 0.75), (2.45, 18.0, 0.8),
                     (2.45, 24.0, 0.78)):
        dung("cay", pho.cay, x, y, to)
    for x, y, hoa in ((-4.4, 5.6, "#F2557A"), (-4.5, 19.0, "#FFD54A"), (4.4, 0.6, "#FF8A3D"), (4.4, 5.0, "#F2557A"), (4.4, 17.2, "#FFD54A"),
                      (-4.4, 22.2, "#F2557A")):
        dung("cay_chau", pho.chau_cay, x, y, hoa, 1.3)
    for y, z, v, g in ((-2.5, 5.1, 0.45, 0), (6.2, 5.3, 0.5, 2), (15.8, 5.4, 0.5, 1), (22.0, 5.1, 0.45, 3)):
        day_den(y, z, v, g)


# ------------------------------------------------------------ Tiệm Bánh Chú Tư (vỉa hè trái)
TUONG_QUAY = (-3.3, 11.2)            # tâm quầy bánh (x, y); dài 2,2 m theo Y, sâu 0,6 m


def bt(*a, **k):
    return dung("ban_banh", pho.bo_tron, *a, **k)


def banh(x, y, z, loai, mau_so=0):
    """Bánh khối tươi màu trên khay (z = mặt khay)."""
    ten = "ban_banh"
    if loai == "baguette":
        bt((x, y, z + 0.06), (0.52, 0.11, 0.11), "#D99A4E", 0.04, rot=(0, 0, 0.35))
    elif loai == "tron":
        bt((x, y, z + 0.08), (0.20, 0.20, 0.16), ("#E3A04A", "#C9803A", "#F0B35E")[mau_so % 3], 0.07)
    elif loai == "croissant":
        bt((x, y, z + 0.06), (0.22, 0.11, 0.11), "#E9A94F", 0.045, rot=(0, 0, 0.5))
        bt((x - 0.07, y + 0.05, z + 0.06), (0.14, 0.10, 0.10), "#DA9440", 0.04, rot=(0, 0, -0.45))
        bt((x + 0.07, y + 0.05, z + 0.06), (0.14, 0.10, 0.10), "#DA9440", 0.04, rot=(0, 0, 1.4))
    elif loai == "donut":
        hop(ten + "_donut", (x, y, z + 0.035), (0.17, 0.17, 0.07), ("#F472B6", "#7C3F1D", "#FCD34D")[mau_so % 3], kind="cyl")
        hop(ten + "_donut_lo", (x, y, z + 0.037), (0.05, 0.05, 0.072), "#6B3A1E", kind="cyl")
    elif loai == "banh_kem":
        hop(ten + "_kem1", (x, y, z + 0.06), (0.26, 0.26, 0.12), "#FBCFE8", kind="cyl")
        hop(ten + "_kem2", (x, y, z + 0.15), (0.20, 0.20, 0.07), "#FFFFFF", kind="cyl")
        hop(ten + "_kem3", (x, y, z + 0.215), (0.06, 0.06, 0.06), "#E11D48", kind="cau", rough=0.35)
    elif loai == "cupcake":
        hop(ten + "_cup1", (x, y, z + 0.04), (0.11, 0.11, 0.08), "#7DD3FC", kind="cyl")
        hop(ten + "_cup2", (x, y, z + 0.10), (0.13, 0.13, 0.07), ("#FDE68A", "#F9A8D4", "#C4B5FD")[mau_so % 3], kind="cau", rough=0.4)


def tiem_banh():
    xq, yq = TUONG_QUAY
    # biển trên mặt tiền, quay ra phố (+X): tap3_dao_cu.bien_boi_canh, chữ đúng "TIỆM BÁNH CHÚ TƯ"
    # treo ngay trước lan can tầng 1 (lan can nhô tới x = -4,1 nên biển đặt ở x = -3,9, giá đỡ nối vào gờ sàn)
    DC.bien_boi_canh("cot_bien_tiem_banh", "TIỆM BÁNH CHÚ TƯ", (-XF + 1.0, 11.2, 3.75), co=(3.0, 0.72), xoay_z=math.pi / 2)
    for dy in (-1.1, 1.1):
        hop("cot_bien_tiem_banh_gia", (-XF + 0.97, 11.2 + dy, 3.35), (0.18, 0.06, 0.08), "#3A3F4A")
    # quầy trưng bày trước cửa sổ kính: thân gỗ + khay + khung kính
    hop("ban_banh_than", (xq, yq, (BAN_CAO - 0.06) / 2), (0.62, 2.2, BAN_CAO - 0.06), "#B9763B", rough=0.5)
    hop("ban_banh_chan", (xq, yq, 0.05), (0.68, 2.26, 0.10), "#7E4E2A", rough=0.5)
    hop("ban_banh_mat", (xq, yq, BAN_CAO - 0.03), (0.70, 2.30, 0.06), "#FFF4DE", rough=0.4)
    for ky in range(-5, 6):
        hop("ban_banh_nep", (xq + 0.315, yq + ky * 0.20, 0.38), (0.02, 0.07, 0.62), "#D4915A", rough=0.5)
    hop("ban_banh_ke", (xq, yq, BAN_CAO + 0.34), (0.56, 2.1, 0.03), "#FFF4DE", rough=0.4)          # khay tầng 2
    for sx in (-1, 1):                                                                              # khung kính trưng bày
        for sy in (-1, 1):
            hop("ban_banh_cot", (xq + sx * 0.31, yq + sy * 1.07, BAN_CAO + 0.30), (0.035, 0.035, 0.60), "#7E4E2A")
    hop("ban_banh_nap", (xq, yq, BAN_CAO + 0.61), (0.70, 2.28, 0.035), "#7E4E2A")
    hop("ban_banh_kinh_truoc", (xq + 0.31, yq, BAN_CAO + 0.30), (0.012, 2.1, 0.55), "#BFE8FF", rough=0.1, alpha=0.20)
    # bánh: tầng dưới (z = 0,83) và tầng trên (z = 1,16)
    mau = 0
    for i in range(10):
        y = yq - 0.98 + i * 0.218
        loai = ("tron", "croissant", "donut", "cupcake", "tron")[i % 5]
        banh(xq - 0.10, y, BAN_CAO, loai, i)
        banh(xq + 0.12, y + 0.05, BAN_CAO, ("donut", "cupcake", "tron", "croissant", "donut")[i % 5], i + 1)
    for i in range(3):
        banh(xq - 0.10, yq - 0.70 + i * 0.70, BAN_CAO + 0.345, "banh_kem", 0)
        banh(xq + 0.12, yq - 0.35 + i * 0.70, BAN_CAO + 0.345, "baguette", 0)
        banh(xq + 0.10, yq - 0.90 + i * 0.70, BAN_CAO + 0.345, "croissant", 0)
    # thùng bánh mì cạnh cửa
    hop("ban_banh_thung", (-3.7, 9.2, 0.18), (0.55, 0.45, 0.36), "#C98A45")
    bt((-3.7, 9.2, 0.46), (0.40, 0.30, 0.22), "#E3A04A", 0.08)
    bt((-3.62, 9.15, 0.62), (0.34, 0.12, 0.12), "#D99A4E", 0.05, rot=(0, 0, 0.5))


# ------------------------------------------------------------ Quầy Bốc Thăm (vỉa hè phải)
QUAY_BT = (-3.75, 16.1)              # tâm bàn (x, y); dài 2,6 m theo Y, sâu 0,7 m; mặt bàn quay ra phố (+X), liền kề tiệm bánh


def quay_boc_tham():
    xq, yq = QUAY_BT
    hop("ban_bt_khan", (xq, yq, (BAN_CAO - 0.07) / 2), (0.74, 2.64, BAN_CAO - 0.07), "#D62828", rough=0.5)        # khăn đỏ phủ
    hop("ban_bt_via_duoi", (xq + 0.375, yq, 0.10), (0.02, 2.66, 0.20), "#FFD43B", rough=0.5)                      # viền vàng gấu khăn
    hop("ban_bt_via_giua", (xq + 0.375, yq, 0.45), (0.02, 2.66, 0.07), "#FFD43B", rough=0.5)
    hop("ban_bt_mat", (xq, yq, BAN_CAO - 0.035), (0.82, 2.72, 0.07), "#FFD43B", rough=0.45)                       # mặt bàn vàng
    hop("ban_bt_tham", (xq, yq, BAN_CAO + 0.003), (0.62, 2.50, 0.006), "#D62828", rough=0.5)                      # khăn trải mặt
    for i in range(8):                                                                                           # tam giác cờ vàng đỏ treo mép bàn
        hop("ban_bt_co", (xq + 0.375, yq - 1.05 + i * 0.30, 0.62), (0.02, 0.16, 0.16), ("#FFD43B", "#FFFFFF")[i % 2], rot=(math.pi / 4, 0, 0))
    for sy in (-1, 1):                                                       # hai trụ và dầm nằm sau biển, trước mép sàn lan can (x = -4,04)
        hop("cot_bt_tru", (xq - 0.20, yq + sy * 1.65, 1.75), (0.09, 0.09, 3.5), "#8A5530", kind="cyl")
    hop("cot_bt_dam", (xq - 0.20, yq, 3.52), (0.09, 3.4, 0.09), "#8A5530")
    for sy in (-1, 1):
        hop("cot_bt_tay", (xq - 0.04, yq + sy * 1.0, 3.38), (0.34, 0.05, 0.05), "#8A5530")
    DC.bien_boi_canh("cot_bien_boc_tham", "BỐC THĂM TRÚNG LỚN", (xq + 0.15, yq, 3.0), co=(2.7, 0.64), xoay_z=math.pi / 2)
    # hộp bốc thăm chạm mặt bàn: tâm đáy z = BAN_CAO (đáy hộp đúng mặt bàn vàng)
    DC.hop_boc_tham("hop_boc_tham", (xq + 0.10, yq - 0.45, BAN_CAO + 0.003), xoay_z=math.pi / 2)
    for i in range(4):                                                                                           # vài tấm phiếu trên bàn
        hop("ban_bt_phieu", (xq + 0.10 - 0.07 * (i % 2), yq + 0.45 + 0.22 * i, BAN_CAO + 0.012), (0.12, 0.17, 0.012),
            ("#FFFFFF", "#FEF3C7", "#FFFFFF", "#FEF3C7")[i], rot=(0, 0, 0.3 * i - 0.4))


# ------------------------------------------------------------ biển PHỐ MAY MẮN treo cao trên trục phố
def bien_pho():
    y, z = 17.0, 6.35
    hop("cot_dam_ngang", (0, y + 0.18, z + 0.45), (2 * XF - 0.1, 0.12, 0.12), "#2F3B4A")
    for s in (-1, 1):
        hop("cot_dam_dau", (s * (XF - 0.2), y + 0.18, z + 0.20), (0.34, 0.20, 0.7), "#2F3B4A")
    for dx in (-1.8, 1.8):
        hop("cot_dam_day", (dx, y + 0.12, z + 0.42), (0.04, 0.04, 0.30), "#2F3B4A")
    DC.bien_boi_canh("cot_bien_pho", "PHỐ MAY MẮN", (0, y, z - 0.10), co=(4.6, 1.05))
    for i in range(14):                                                                                          # chuỗi đèn viền biển
        hop("day_den_bong", (-2.5 + i * (5.0 / 13), y - 0.05, z - 0.70), (0.13, 0.13, 0.13), ("#FFD54A", "#FF8A3D", "#FF5C8A")[i % 3],
            kind="cau", rough=0.4, emit=4.5)


# ------------------------------------------------------------ chi tiết đời thường: biển treo, chậu, thùng rác, bàn cà phê, điều hòa
def bien_treo(chu, xf, n, y, z, nen_, mau, vien):
    """Biển vuông góc mặt tiền, nhô ra 1,1 m: thanh sắt ngang + 2 dây xích, khung hộp, hai mặt chữ (bien_hieu.py, kiểu led 2:1)."""
    anh = bien_hieu.dam_bao("led", chu=chu, nen=nen_, mau=mau, vien=vien)
    sat = "#2A2F38"
    hop("cot_treo_neo", (xf + n * 0.07, y, z + 0.45), (0.14, 0.12, 0.14), sat)
    hop("cot_treo_tay", (xf + n * 0.57, y, z + 0.45), (1.0, 0.05, 0.05), sat)
    for dx in (0.38, 1.06):
        hop("cot_treo_xich", (xf + n * dx, y, z + 0.33), (0.025, 0.025, 0.26), "#9AA3AE")
    xc = xf + n * 0.72
    hop("cot_treo_khung", (xc, y, z), (0.86, 0.05, 0.46), vien)
    bien_hieu.tam("cot_treo_mat_truoc", anh, (xc, y - 0.0275, z), (0.78, 0.39))
    bien_hieu.tam("cot_treo_mat_sau", anh, (xc, y + 0.0275, z), (0.78, 0.39), xoay_z=math.pi)


def bon_hoa(x, y, hoa):
    hop("cay_bon", (x, y, 0.2), (0.9, 0.5, 0.4), "#C9603A")
    hop("cay_bon_vien", (x, y, 0.41), (0.96, 0.56, 0.06), "#DB7448")
    dung("cay_bon", pho.bo_tron, (x, y, 0.62), (0.80, 0.40, 0.36), "#3FA62E", 0.12)
    for dx, dy, dz in ((-0.28, -0.08, 0.84), (0.0, 0.1, 0.9), (0.27, -0.06, 0.85), (-0.1, -0.12, 0.88)):
        hop("cay_bon_hoa", (x + dx, y + dy, dz), (0.12, 0.12, 0.12), hoa, kind="cau", rough=0.45)


def thung_rac(x, y):
    hop("ban_rac_than", (x, y, 0.45), (0.46, 0.46, 0.9), "#1F9D55", kind="cyl")
    hop("ban_rac_dai", (x, y, 0.55), (0.475, 0.475, 0.10), "#F1F5F9", kind="cyl")
    hop("ban_rac_nap", (x, y, 0.94), (0.52, 0.52, 0.08), "#15803D", kind="cyl")


def ban_ca_phe(x, y, mau):
    hop("ban_cf_chan", (x, y, 0.36), (0.09, 0.09, 0.72), "#3A3F4A", kind="cyl")
    hop("ban_cf_de", (x, y, 0.03), (0.42, 0.42, 0.06), "#3A3F4A", kind="cyl")
    hop("ban_cf_mat", (x, y, 0.75), (0.72, 0.72, 0.06), mau, kind="cyl")
    hop("ban_cf_coc", (x + 0.1, y - 0.05, 0.83), (0.08, 0.08, 0.10), "#FFFFFF", kind="cyl")
    for dy in (-0.62, 0.62):
        hop("ban_cf_ghe", (x, y + dy, 0.44), (0.36, 0.36, 0.06), mau, kind="cyl")
        hop("ban_cf_ghe_chan", (x, y + dy, 0.21), (0.07, 0.07, 0.42), "#3A3F4A", kind="cyl")


def bao_bot(x, y, xoay=0.0):
    dung("ban_banh", pho.bo_tron, (x, y, 0.26), (0.40, 0.30, 0.52), "#E8DCC0", 0.12, rot=(0, 0, xoay))
    dung("ban_banh", pho.bo_tron, (x, y, 0.55), (0.22, 0.18, 0.12), "#D9CBA8", 0.05, rot=(0, 0, xoay))


def may_lanh(xf, n, y, z):
    hop("nha_dh_than", (xf + n * 0.28, y, z), (0.55, 0.60, 0.48), "#E5E7EB", rough=0.45)
    hop("nha_dh_luoi", (xf + n * 0.565, y, z), (0.36, 0.36, 0.02), "#6B7280", kind="cyl", rot=(0, math.pi / 2, 0))
    hop("nha_dh_gia", (xf + n * 0.28, y, z - 0.30), (0.45, 0.50, 0.04), "#3A3F4A")


def bon_cua_so(xf, n, y, z):
    hop("nha_bon_cs", (xf + n * 0.30, y, z), (0.24, 0.90, 0.20), "#C9603A")
    dung("nha_bon_cs", pho.bo_tron, (xf + n * 0.30, y, z + 0.17), (0.22, 0.84, 0.18), "#3FA62E", 0.08)
    for k, hoa in enumerate(("#F2557A", "#FFD54A", "#FFFFFF", "#F2557A", "#FFD54A")):
        hop("nha_bon_cs_hoa", (xf + n * 0.30, y - 0.36 + k * 0.18, z + 0.29), (0.09, 0.09, 0.09), hoa, kind="cau", rough=0.45)


def chi_tiet():
    # 4 biển treo vuông góc mặt tiền, màu bản sắc riêng (xanh viền vàng và xanh-trắng đã dành cho PHỐ MAY MẮN, tiệm bánh, bốc thăm)
    bien_treo("CÀ PHÊ", -XF, 1, 5.45, 2.3, "#3B2314", "#FFE9C7", "#C58B4A")
    bien_treo("TRÀ SỮA", XF, -1, 5.1, 2.3, "#F472B6", "#FFFFFF", "#9D174D")
    bien_treo("TẠP HOÁ", -XF, 1, 19.9, 2.3, "#B91C1C", "#FFE8A3", "#F59E0B")
    bien_treo("HIỆU SÁCH", -XF, 1, 22.9, 2.3, "#166534", "#FFFBEB", "#FACC15")
    # chậu / bồn hoa ở mép lô, thùng rác, bàn cà phê, bao bột cạnh tiệm bánh
    for x, y, hoa in ((-4.5, -2.6, "#F2557A"), (-4.5, 2.8, "#FFD54A"), (-4.5, 19.4, "#FF8A3D"), (4.5, -3.0, "#FFD54A"), (4.5, 2.4, "#F2557A"),
                      (4.5, 7.8, "#FF8A3D"), (4.5, 14.4, "#FFFFFF"), (4.5, 20.0, "#F2557A")):
        bon_hoa(x, y, hoa)
    thung_rac(4.55, 8.9)
    thung_rac(-4.55, 1.4)
    ban_ca_phe(-3.6, 4.3, "#F2B01E")
    ban_ca_phe(-3.6, 6.7, "#38BDF8")
    bao_bot(-4.35, 8.5, 0.3)
    bao_bot(-4.2, 7.85, -0.4)
    hop("ban_banh_thung2", (-3.72, 8.65, 0.18), (0.55, 0.45, 0.36), "#B07A3A")
    # bệ cửa sổ có hoa + cục nóng điều hòa trên tầng 2
    for ds, xf, n in ((DAY_TRAI, -XF, 1), (DAY_PHAI, XF, -1)):
        for i, (y0, y1, tang, *_r) in enumerate(ds):
            ly = y1 - y0
            for t in range(1, tang):
                zw = 0.15 + 2.85 * t + 1.62
                for k in range(3):
                    bon_cua_so(xf, n, y0 + ly * (k + 0.5) / 3, zw - 0.595)
                if t == 1:
                    may_lanh(xf, n, y0 + ly * ((1 + i % 2) / 3.0), zw + 0.05)


# ------------------------------------------------------------ vật liệu môi trường (vat_lieu_ro) + kính bóng
def hex_cua(o):
    """Mã hex gốc của vật (đọc từ vật liệu phẳng nen.mat đã gán)."""
    sl = o.material_slots[0].material if o.material_slots else None
    b = sl.node_tree.nodes.get("Principled BSDF") if sl and sl.use_nodes else None
    if b is None:
        return None
    c = b.inputs["Base Color"].default_value
    f = lambda v: round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
    return "#%02X%02X%02X" % (f(c[0]), f(c[1]), f(c[2]))


def trong(h, tap):
    """h có nằm trong tập mã hex `tap` (lệch tối đa 3 trên mỗi kênh vì làm tròn sRGB <-> tuyến tính)."""
    if not h:
        return False
    return any(all(abs(int(h[i:i + 2], 16) - int(t[i:i + 2], 16)) <= 3 for i in (1, 3, 5)) for t in tap)


def toi(h, k):
    return "#%02X%02X%02X" % tuple(int(int(h[i:i + 2], 16) * k) for i in (1, 3, 5))


def mat_kinh(ten, mau, trong_suot=False):
    """Kính bóng: Roughness 0,06, Specular IOR Level 0,85, Coat Weight 1,0."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    r, g, bl, _ = VL._lin(mau)
    b.inputs["Base Color"].default_value = (r, g, bl, 1.0)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["Specular IOR Level"].default_value = 0.85
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.03
    if trong_suot:
        b.inputs["Alpha"].default_value = 0.16
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m


def gan_mat(o, m):
    sl = o.material_slots[0]
    sl.link = "OBJECT"
    sl.material = m


GO_MAU = {"#8A5530", "#C98A45", "#C99257", "#BD864D", "#D29C60", "#B97B41", "#7E4E2A", "#B9763B", "#D4915A", "#B07A3A", "#D9A462", "#C98A45"}
KIM_MAU = {"#2F3B4A", "#2A2F38", "#3A3F4A", "#9AA3AE", "#3A4048", "#202429"}
KINH_MAU = {"#3F8FC4", "#4A9BD6"}
TUONG_MAU = {"#F4EFE4", "#E6D8B8", "#7E746A", "#E9DFC9"}
BO_QUA = ("cot_bien_", "cot_treo_mat", "day_den_bong", "so_led", "hop_boc", "nha_k_vet")
GACH_MAU = ("#C8553D", "#E3B04B", "#D9884E", "#B8472F", "#E9A24B", "#C8553D")        # đỏ gạch, vàng, cam


def vat_lieu_moi_truong():
    cache = {}

    def lay(khoa, tao):
        if khoa not in cache:
            cache[khoa] = tao()
        return cache[khoa]

    kinh_cs = mat_kinh("kinh_cua_so", "#1E3A5F")
    kinh_tu = mat_kinh("kinh_tu_banh", "#CFEFFF", trong_suot=True)
    dem = {"gach": 0, "tuong": 0, "da_lat": 0, "duong": 0, "go": 0, "kim_loai": 0, "kinh": 0}
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not o.material_slots or o.name.startswith(BO_QUA):
            continue
        ten = o.name
        if not ten.startswith(("nha_", "cay_", "cot_", "nen_", "ban_", "day_")):
            continue
        h = hex_cua(o)
        kt = tuple(round(v, 3) for v in o.scale)
        to = max(o.scale)
        if ten.startswith("nen_via_he"):
            gan_mat(o, lay(("dalat", kt), lambda: VL.da_lat(mau="#D8DEE9", mau2="#C5CEDB", vua="#8A95A5", bump=0.18,
                                                          ti_le=tuple(v * 0.55 for v in kt))))
            dem["da_lat"] += 1
        elif ten.startswith("nen_duong"):
            gan_mat(o, lay(("duong", kt), lambda: VL.da_cong_trinh(mau="#4B525E", mau2="#3B424E", bump=0.12, ti_le=tuple(v * 3.0 for v in kt))))
            dem["duong"] += 1
        elif ten.startswith("nen_dat"):
            gan_mat(o, lay(("dat", kt), lambda: VL.da_cong_trinh(mau="#B9B4A6", mau2="#9A9588", bump=0.1, ti_le=tuple(v * 0.3 for v in kt))))
        elif o.get("tuong_idx") is not None:                                   # thân nhà: xen kẽ gạch và tường sơn/bê tông sần
            i = o["tuong_idx"]
            if i % 2 == 0:
                mg = GACH_MAU[(i + (0 if o.location.x < 0 else 3)) % len(GACH_MAU)]
                gan_mat(o, lay(("gach", mg, kt), lambda: VL.gach(mau=mg, vua="#D9CDB8", bump=0.22, xoay=VL.MAT_YZ,
                                                                 ti_le=tuple(v * 1.5 for v in kt))))
                dem["gach"] += 1
            else:
                gan_mat(o, lay(("ct", h, kt), lambda: VL.da_cong_trinh(mau=h, mau2=toi(h, 0.86), bump=0.10, ti_le=tuple(v * 1.0 for v in kt))))
                dem["tuong"] += 1
        elif ten.startswith(("nha_chan_than", "nha_chan_hong", "nha_chan_mai")):
            gan_mat(o, lay(("ct", h, kt), lambda: VL.da_cong_trinh(mau=h, mau2=toi(h, 0.86), bump=0.10, ti_le=tuple(v * 1.0 for v in kt))))
            dem["tuong"] += 1
        elif ten.startswith("ban_banh_kinh"):
            gan_mat(o, kinh_tu)
            dem["kinh"] += 1
        elif trong(h, KINH_MAU):
            gan_mat(o, kinh_cs)
            dem["kinh"] += 1
        elif trong(h, GO_MAU):
            gan_mat(o, lay(("go", h, kt), lambda: VL.van_go(mau=h, mau2=toi(h, 0.72), ti_le=tuple(v * 1.2 for v in kt))))
            dem["go"] += 1
        elif ten.startswith(("cot_treo_", "cot_den_", "cot_dam", "day_den_day", "day_den_moc", "nha_dh_gia", "ban_cf_chan", "ban_cf_de",
                             "ban_cf_ghe_chan")) or trong(h, KIM_MAU):
            if h:
                gan_mat(o, lay(("kim", h), lambda: VL.ong_kim_loai(mau=h)))
                dem["kim_loai"] += 1
        elif trong(h, TUONG_MAU) and to >= 1.2:                                       # gờ, mái, chân tầng lớn
            gan_mat(o, lay(("ct", h, kt), lambda: VL.da_cong_trinh(mau=h, mau2=toi(h, 0.9), bump=0.08, ti_le=tuple(v * 1.0 for v in kt))))
            dem["tuong"] += 1
    print("VAT_LIEU", dem, "so_vat_lieu_moi=%d" % (len(cache) + 2), flush=True)


# ------------------------------------------------------------ nhân vật
def nhan_vat():
    cac = {}
    yD = DUONG_Y
    # (khóa, vị trí, hướng nhìn, hành động, t, mặt cảm xúc). huong: 0 nhìn +Y, -pi/2 nhìn +X, +pi/2 nhìn -X, pi nhìn -Y
    ke = [
        ("duong", (-2.2, yD, 0.0), math.pi / 2 + 0.25, "dung_noi", 0.45, "cuoi_nua", dict(phu_kien=())),        # tạm ẩn balo; đối diện Minh cách 0,9 m
        ("minh", (-3.1, yD, 0.0), -math.pi / 2 - 0.25, "dung_tho", 0.8, "quyet_tam", {}),
        ("be_na", (-2.60, 15.7, 0.0), -math.pi / 2 - 0.5, "chi_tay", 0.6, "chao", {}),
        ("chu_tu", (-4.15, TUONG_QUAY[1] - 0.1, 0.0), -math.pi / 2 - 0.55, "dua_do_truoc", 0.6, "cuoi_nua", {}),
    ]
    for kh, vt, hg, hd, t, mat, ghi in ke:
        n = chung.nguoi(kh, vt, hg, **ghi)
        cac[kh] = (n, hd, t, mat)
    lookdev_ro.min_nhua([n.goc for n, *_ in cac.values()])
    for kh, (n, hd, t, mat) in cac.items():
        dien(n.goc, n.ma, mat, giu_dang=True)
        actions_ro.ap_dang(n.goc, actions_ro.dang(hd, t))
        chinh_rig_ro.cham_dat(n.goc, 0.0)
    return {kh: v[0] for kh, v in cac.items()}


def dinh_dau(arm):
    """Cao độ đỉnh đầu/tóc (m) tính trên lưới đã evaluate."""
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
    """Bảng LED cách đỉnh tóc 0,22 m (đáy bảng). Hai mặt: mặt chính quay về phía -Y (Cam_02, Cam_04), mặt sau quay +Y (Cam_03)."""
    for kh, so in (("duong", "01"), ("minh", "88"), ("be_na", "99")):
        n = nv[kh]
        top = dinh_dau(n.goc)
        vt = (n.goc.location.x, n.goc.location.y, top + 0.22 + 0.12)
        dx, dy = 0.0 - vt[0], 5.0 - vt[1]
        z0 = math.atan2(dx, -dy)
        DC.bang_diem_noi("so_led_" + kh, so, vt, xoay_z=z0)
        DC.bang_diem_noi("so_led_" + kh + "_sau", so, vt, xoay_z=z0 + math.pi)
        print("BANG_DIEM", kh, so, "dinh toc z=%.3f" % top, "tam bang z=%.3f" % vt[2], flush=True)


# ------------------------------------------------------------ đèn, máy, render
def den():
    # nắng ấm #FFF0D4 ~4,5 W/m2 chiếu xiên ~40 độ so với trục phố (từ dãy phải), cao 38 độ: bóng sắc nét dài; bóng râm chỉ còn trời và fill xanh mát
    kq = AS.ap_dung("NGAY_SANG", cuong_do=1.0, goc_nang=(-40, 38))
    kq["nang"][0].color = pho.hx("#FFF0D4")
    kq["nang"][0].angle = math.radians(1.2)                      # bóng sắc nét
    AS.troi(nen.SC, "#5FA8EE", "#FFF3E0", 0.3, 1.0)              # ambient hạ, trung tính ấm (không ám xanh)
    for ten, vt, huong, mau, w, kich in (("fill_trai", (-0.5, 10.0, 9.0), (-0.6, 0.0, -1.0), "#FFF4E6", 320, (9.0, 30.0)),
                                         ("fill_phai", (0.5, 10.0, 9.0), (0.6, 0.0, -1.0), "#FFF1E0", 260, (9.0, 30.0)),
                                         ("fill_mat", (0.0, -3.0, 3.2), (0.0, 1.0, -0.15), "#FFF4E6", 300, (10.0, 3.0))):
        L = bpy.data.lights.new(ten, "AREA")
        L.shape, L.size, L.size_y = "RECTANGLE", kich[0], kich[1]
        L.color, L.energy = pho.hx(mau), w
        L.use_shadow = False
        o = bpy.data.objects.new(ten, L)
        nen.SC.collection.objects.link(o)
        o.location = vt
        o.rotation_euler = Vector(huong).normalized().to_track_quat("-Z", "Y").to_euler()


def may_quay():
    col = bpy.data.collections.new("Cameras")
    nen.SC.collection.children.link(col)
    for ten, (vt, dich, lens) in MAY.items():
        if dich is None:                                       # góc thấp ngang hông ngước 5 độ, nhìn dọc phố giữa Dương và Minh
            d = DUONG_Y - vt[1]
            dich = (-2.6, DUONG_Y, vt[2] + d * math.tan(math.radians(5.0)))
        cd = bpy.data.cameras.new(ten)
        cd.sensor_fit, cd.sensor_height, cd.lens = "VERTICAL", 36.0, lens
        cd.clip_start, cd.clip_end = 0.05, 200.0
        cd.dof.use_dof = False
        o = bpy.data.objects.new(ten, cd)
        col.objects.link(o)
        o.location = vt
        o.rotation_euler = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y").to_euler()
    nen.SC.camera = bpy.data.objects["Cam_Test_01"]


def cau_hinh(exposure, sat):
    AS.cau_hinh_render((540, 960), 24, exposure=exposure, scene=nen.SC)
    vs = nen.SC.view_settings
    vs.view_transform = "AgX"
    chon = None
    for ten_look in ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            vs.look = ten_look
            chon = ten_look
            break
        except TypeError:
            continue
    vs.exposure = exposure
    for gnd in bpy.data.node_groups:                                      # bỏ ám lạnh của Color Balance mặc định (Lift xanh): màu theo chuẩn, không xanh xanh
        for nd in gnd.nodes:
            if nd.bl_idname == "CompositorNodeColorBalance":
                for so in nd.inputs:
                    if so.type == "RGBA" and so.name in ("Lift", "Gamma", "Gain"):
                        so.default_value = (1.0, 1.0, 1.0, 1.0)
    nen.SC.view_layers[0].eevee.ambient_occlusion_distance = 1.0          # bóng hốc dưới chân người, gầm quầy
    for gnd in bpy.data.node_groups:                                      # Glare Fog Glow nhẹ: dây đèn, LED 01/88/99 toả sáng
        for nd in gnd.nodes:
            if nd.bl_idname == "CompositorNodeGlare":
                for k_, v_ in (("Threshold", 0.9), ("Strength", 0.7)):
                    if k_ in nd.inputs:
                        nd.inputs[k_].default_value = v_
    for g in bpy.data.node_groups:                              # AgX nén bão hoà vùng sáng: bù trong Compositor
        for nd in g.nodes:
            if nd.bl_idname == "CompositorNodeHueSat":
                nd.inputs["Saturation"].default_value = sat
    print("VIEW AgX look=%s exposure=%.2f" % (chon, exposure), flush=True)
    for m in bpy.data.materials:                                # nhựa mịn sạch: Roughness tối đa 0,55 (kính cửa sổ giữ bóng)
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes and m.node_tree else None
        if b is not None and b.inputs["Roughness"].default_value > 0.55:
            b.inputs["Roughness"].default_value = 0.55


def kiem_giao(nv):
    bo = check_intersect.BoKiemGiaoCat(nen.SC)
    loi = []
    for ten in MAY:
        cam = bpy.data.objects[ten]
        loi += [(ten,) + tuple(map(str, x)) for x in bo.kiem_khung({k: v for k, v in nv.items()}, cam=cam)]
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
try:
    f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34)
except Exception:
    f = ImageFont.load_default()
kq = {}
for i, (im, ten) in enumerate(zip(anh, nhan)):
    x, y = (i % 2) * w, (i // 2) * h
    luoi.paste(im, (x, y))
    d = ImageDraw.Draw(luoi)
    d.rectangle((x + 10, y + 10, x + 10 + 18 * len(ten) + 20, y + 58), fill=(10, 10, 14))
    d.text((x + 20, y + 14), ten, fill=(255, 255, 255), font=f)
    g = im.convert("L")
    px = list(g.getdata())
    kq[ten] = dict(lum=round(sum(px) / len(px), 1), chay=round(100.0 * sum(1 for v in px if v >= 250) / len(px), 2),
                   toi=round(100.0 * sum(1 for v in px if v <= 8) / len(px), 2))
gl = luoi.convert("L")
px = list(gl.getdata())
kq["_luoi"] = dict(lum=round(sum(px) / len(px), 1))
luoi.save(ra, quality=93)
print("LUM " + json.dumps(kq, ensure_ascii=False))
'''


def render_luoi(ra_luoi, thu_muc):
    sc = nen.SC
    sc.render.image_settings.file_format = "PNG"
    ds = []
    for ten in MAY:
        sc.camera = bpy.data.objects[ten]
        sc.render.filepath = os.path.join(thu_muc, ten + ".png")
        bpy.ops.render.render(write_still=True)
        ds.append(sc.render.filepath)
        print("RENDER", sc.render.filepath, flush=True)
    sc.camera = bpy.data.objects["Cam_Test_01"]
    r = subprocess.run([ve_trang_phuc.tim_python_pillow(), "-c", MA_GHEP, json.dumps([ds, ra_luoi, list(MAY)])],
                       capture_output=True, text=True, timeout=300)
    print(r.stdout.strip(), flush=True)
    if r.returncode != 0:
        raise RuntimeError("ghép lưới lỗi: " + r.stderr[-800:])
    print("LUOI", ra_luoi, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ra", default=RA_MAC_DINH)
    p.add_argument("--luoi", default=LUOI_MAC_DINH)
    p.add_argument("--ghi-de", action="store_true")
    p.add_argument("--khong-render", action="store_true")
    p.add_argument("--exposure", type=float, default=2.2)
    p.add_argument("--sat", type=float, default=1.2)
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    ra = os.path.abspath(a.ra)
    if os.path.exists(ra) and not a.ghi_de:
        raise SystemExit("đã có %s (có thể chứa góc máy đã chỉnh). Thêm --ghi-de nếu muốn dựng lại." % ra)
    nen.khoi_tao()
    nen_pho()
    hai_day_nha()
    cuoi_pho()
    phu_pho()
    tiem_banh()
    quay_boc_tham()
    bien_pho()
    chi_tiet()
    nv = nhan_vat()
    bang_diem(nv)
    vat_lieu_moi_truong()
    den()
    may_quay()
    cau_hinh(a.exposure, a.sat)
    bpy.context.view_layer.update()
    kq = kiem_giao(nv)
    os.makedirs(os.path.dirname(ra), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=ra)
    print("DA_LUU", ra, flush=True)
    if not a.khong_render:
        render_luoi(os.path.abspath(a.luoi), tempfile.mkdtemp(prefix="set_pho_"))
    print("TONG giao_cat=%d" % len(kq), flush=True)


if __name__ == "__main__":
    main()
