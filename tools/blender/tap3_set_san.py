"""Tập 3 "Điểm May Mắn 01", SET 3: SÂN CHƠI KHU PHỐ (tap3_san.blend).
Sân ngoài trời 28 x 22 m, kín bốn phía bằng dãy nhà phố (hậu cảnh y = 0, hai bên x = ±14) + hàng rào gỗ; thảm cao su xanh có cụm
cầu trượt và xích đu khối gọn, ghế đá, cây xanh, dây đèn; góc phải-sau là khu rào chắn thi công nhỏ (biển KHU VỰC ĐANG THI CÔNG).
Biển SÂN CHƠI KHU PHỐ treo giữa tường hậu cảnh. Quy ước hướng: y = 0 là tường sau, máy ở y âm nhìn về +Y; người quay mặt về máy là heading ≈ π.

blender -b --factory-startup --python-exit-code 1 -P tap3_set_san.py -- [--ra <.blend>] [--luoi <ảnh.jpg>] [--ghi-de] [--khong-render] [--cam Cam_Test_02]
Không ghi đè .blend đã có (giữ góc máy chủ sở hữu đã chỉnh) trừ khi có --ghi-de.
Ánh sáng NGAY_SANG (anh_sang_ro, AgX Punchy khoá cứng); cảnh bằng do_canh_hien_dai + vat_lieu_ro; biển/LED bằng tap3_dao_cu; người bằng tap3_chung.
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
import check_safe_frame
import chinh_rig_ro
import do_canh_hien_dai as DCH
import lookdev_ro
import nen
import tap3_chung as chung
import tap3_dao_cu as DC
import tap3_set_pho as SP                      # dùng lại go/son/hop/dinh_dau/MA_GHEP (module chỉ chạy dựng khi gọi main)
import vat_lieu_ro as VL
import ve_trang_phuc
from dien_xuat import dien

OUT = r"C:\Projects\kenh-duongroblox2-out\tap3-diem-may-man"
XW, Y_TRUOC = 14.0, -24.0                      # mặt tường hai bên (x = ±14), mép trước sân
PI2 = math.pi / 2
hop, go, son = SP.hop, SP.go, SP.son
_m = DCH._m
_vat, _bo, _goc = DCH._vat, DCH._bo, DCH._goc

TRU_CAU = (-8.2, -5.2)                         # chân tháp cầu trượt
XICH_DU = (1.2, -4.6)                          # giữa khung xích đu
CT = (11.0, -8.0)                              # giữa mép trước khu thi công (rào + biển)

# (tên máy: (vị trí, điểm nhìn, tiêu cự mm, [người cần kiểm khung an toàn]))
MAY = {
    "Cam_Test_01": ((7.0, -20.5, 2.0), (-3.2, -5.0, 1.3), 20, ["duong"]),                 # toàn cảnh sân: cầu trượt, xích đu, góc thi công, biển sân
    "Cam_Test_02": ((-4.05, -12.8, 1.3), (-4.05, -9.3, 1.45), 30, ["be_na", "duong"]),     # trung cận khu vui chơi: Bé Na và Dương
    "Cam_Test_03": ((CT[0], -13.4, 1.4), (CT[0], CT[1], 1.7), 28, []),                  # cận góc rào thi công + biển cảnh báo
    "Cam_Test_04": ((-2.5, -13.0, 0.28), (-2.5, -9.5, 1.2), 26, ["duong", "minh"]),       # góc thấp Dương và Minh kiểu Rô
}


def nhin(vt, dich):
    """heading (rad) để đứng ở vt nhìn về điểm dich (0 = +Y, quay quanh Z)."""
    return math.atan2(-(dich[0] - vt[0]), dich[1] - vt[1])


# ------------------------------------------------------------ nền sân, thảm, lối đi
def nen_san():
    s = (110, 90, 0.4)
    hop("nen_dat", (0, -10, -0.5), s, _m(VL.da_cong_trinh, mau="#B9B4A6", mau2="#9A9588", bump=0.1, ti_le=tuple(v * 0.3 for v in s)))
    s = (2 * XW + 1.0, -Y_TRUOC, 0.2)
    hop("nen_san", (0, Y_TRUOC / 2, -0.12), s, _m(VL.da_lat, mau="#EBDDB6", mau2="#DCCB9E", vua="#B6A47A", bump=0.14, ti_le=tuple(v * 0.5 for v in s)))
    s = (15.0, 14.0, 0.2)                                                            # thảm cao su khu vui chơi
    hop("tham_cao_su", (-3.5, -9.0, -0.1), s, _m(VL.da_lat, mau="#3E9BE0", mau2="#2F86CC", vua="#2A6FAE", bump=0.1, ti_le=tuple(v * 0.7 for v in s)))
    s = (7.0, 7.0, 0.2)                                                               # nền khu thi công: xi măng thô
    hop("nen_thi_cong", (11.0, -4.8, -0.1), s, _m(VL.da_cong_trinh, mau="#9C968A", mau2="#7F7A6E", bump=0.25, ti_le=tuple(v * 0.4 for v in s)))
    s = (3.0, 13.0, 0.2)                                                              # lối gạch cam từ cổng đến sân
    hop("loi_dan", (3.5, -15.0, -0.1), s, _m(VL.da_lat, mau="#E08A4F", mau2="#C97538", vua="#8E5326", bump=0.15, ti_le=tuple(v * 0.6 for v in s)))


# ------------------------------------------------------------ tường nhà bao quanh kín hậu cảnh
def tuong_nha():
    # hậu cảnh (y = 0, mặt tiền quay -Y): 4 nhà, hai nhà giữa cao 3 tầng chừa dải biển
    for i, (x0, x1, tang, mau, kieu, cua) in enumerate((
            (-14.0, -7.0, 2, "#F9D3A8", "gach", "#7C3A16"), (-7.0, 0.0, 3, "#BFE3D6", "da", "#C2410C"),
            (0.0, 7.0, 3, "#FBE79A", "da", "#1D4ED8"), (7.0, 14.0, 2, "#F4C7C3", "gach", "#2E7D8C"))):
        DCH.nha_pho("hau%d" % i, ((x0 + x1) / 2, 0.0, 0), x1 - x0, 7.0, tang, mau, kieu, cua_mau=cua)
    # hai bên: mặt tiền quay vào sân (trái xoay +90°, phải xoay -90°)
    trai = ((-24.0, -17.0, 2, "#E9A56B", "gach", "#F4EFE4"), (-17.0, -9.0, 3, "#BBD9F0", "da", "#2E7D8C"), (-9.0, 0.0, 2, "#F6E7C1", "da", "#C2410C"))
    phai = ((-24.0, -15.0, 3, "#F6E7C1", "da", "#7C3A16"), (-15.0, -9.0, 2, "#BFE3D6", "gach", "#C2410C"), (-9.0, 0.0, 3, "#F9D3A8", "da", "#1D4ED8"))
    for s, ds, tien in ((-1, trai, "t"), (1, phai, "p")):
        for i, (y0, y1, tang, mau, kieu, cua) in enumerate(ds):
            DCH.nha_pho("%s%d" % (tien, i), (s * XW, (y0 + y1) / 2, 0), y1 - y0, 7.0, tang, mau, kieu, xoay_z=-s * PI2, cua_mau=cua)
    # tường chắn đầu sân phía sau lưng máy (không lộ khoảng trống khi máy quay lùi)
    sz = (2 * XW + 14.0, 0.4, 5.0)
    hop("nen_rao_truoc", (0, Y_TRUOC - 7.0, 2.5), sz, _m(VL.da_cong_trinh, mau="#E9DFC9", mau2="#CFC3A8", bump=0.1, ti_le=sz))
    # biển sân chơi treo giữa tường sau (dải trống giữa cửa sổ tầng 1 và tầng 2)
    DC.bien_boi_canh("cot_bien_san", "SÂN CHƠI KHU PHỐ", (0.0, -0.2, 3.35), co=(7.2, 1.15))
    kl = _m(VL.ong_kim_loai, mau="#3A3F4A")
    for sx in (-1, 1):
        hop("cot_bien_san_tru", (sx * 3.55, -0.12, 3.35), (0.10, 0.10, 1.35), kl)


def rao_go(x0, y0, x1, y1, cao=0.95):
    """Hàng rào gỗ chunky: hai thanh ngang + cọc đứng cách 0,3 m."""
    g = go("#D8A85F")
    dx, dy = x1 - x0, y1 - y0
    dai = math.hypot(dx, dy)
    n = max(1, int(dai / 0.3))
    ang = math.atan2(dy, dx)
    for z in (0.3, 0.72):
        hop("rao_ngang", ((x0 + x1) / 2, (y0 + y1) / 2, z), (dai, 0.06, 0.09), g, rot=(0, 0, ang))
    for i in range(n + 1):
        t = i / n
        hop("rao_coc", (x0 + dx * t, y0 + dy * t, cao / 2), (0.11, 0.07, cao), g, rot=(0, 0, ang))


# ------------------------------------------------------------ sân chơi
def cum_cau_truot():
    g = _goc("cau_truot", (TRU_CAU[0], TRU_CAU[1], 0.0), 0.0)
    do_, vang, xanh = "#E8412F", "#FFC72C", "#2E7DD1"
    kl = _m(VL.ong_kim_loai, mau=do_)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _vat("ct_tru", (sx * 0.62, sy * 0.62, 1.05), (0.12, 0.12, 2.1), kl, cha=g)
    _vat("ct_san", (0, 0, 1.45), (1.4, 1.4, 0.10), _m(VL.van_go, mau="#F2B01E", mau2="#C4880E", ti_le=(1, 1, 1)), cha=g)
    for sx in (-1, 1):                                                           # lan can ba mặt tháp (chừa mặt +X cho máng trượt, mặt -Y cho thang)
        _vat("ct_lancan", (sx * 0.62, 0, 1.85), (0.07, 1.2, 0.5), _m(VL.da_cong_trinh, mau=xanh, mau2=DCH.toi(xanh, 0.85), bump=0.04, ti_le=(1, 1, 1)), cha=g)
    _vat("ct_lancan", (0, 0.62, 1.85), (1.2, 0.07, 0.5), _m(VL.da_cong_trinh, mau=xanh, mau2=DCH.toi(xanh, 0.85), bump=0.04, ti_le=(1, 1, 1)), cha=g)
    _vat("ct_mai", (0, 0, 2.38), (1.9, 1.9, 0.55), _m(VL.da_cong_trinh, mau=do_, mau2=DCH.toi(do_, 0.85), bump=0.04, ti_le=(1, 1, 1)), kind="pyr", cha=g)
    th = math.atan2(1.35, 2.4)                                                   # máng trượt dốc về +X
    dai = math.hypot(2.4, 1.35)
    cam = _m(VL.da_cong_trinh, mau="#FF8A2B", mau2="#E5701A", bump=0.03, ti_le=(1, 1, 1))
    _vat("ct_mang", (0.7 + 1.2, 0, 0.775), (dai, 0.86, 0.06), cam, rot=(0, th, 0), cha=g)
    for sy in (-1, 1):
        _vat("ct_mang_vien", (1.9, sy * 0.46, 0.89), (dai, 0.06, 0.18), _m(VL.da_cong_trinh, mau=vang, mau2="#E5AC12", bump=0.03, ti_le=(1, 1, 1)), rot=(0, th, 0), cha=g)
    for i in range(6):                                                           # thang bên mặt -Y
        _vat("ct_nac", (0.0, -0.74, 0.18 + i * 0.24), (0.8, 0.06, 0.07), _m(VL.ong_kim_loai, mau="#E5E7EB"), cha=g)
    for sx in (-1, 1):
        _vat("ct_thang_chan", (sx * 0.42, -0.74, 0.7), (0.07, 0.07, 1.45), kl, cha=g)
    return g


def cum_xich_du():
    g = _goc("xich_du", (XICH_DU[0], XICH_DU[1], 0.0), 0.0)
    kl = _m(VL.ong_kim_loai, mau="#2E7DD1")
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = nen.thanh("xd_chan", (sx * 1.55, 0, 2.35), (sx * 1.55, sy * 0.95, 0.0), 0.12, (0.3, 0.3, 0.3), cha=g)
            o.material_slots[0].material = kl
    _vat("xd_xa", (0, 0, 2.35), (0.14, 0.14, 3.3), _m(VL.ong_kim_loai, mau="#E8412F"), rot=(0, PI2, 0), kind="cyl", cha=g)
    day = _m(VL.ong_kim_loai, mau="#9AA3AE")
    for x, mau in ((-0.65, "#FFC72C"), (0.65, "#2BB673")):
        for dx in (-0.22, 0.22):
            _vat("xd_xich", (x + dx, 0, 1.45), (0.03, 0.03, 1.9), day, cha=g)
        _vat("xd_ghe", (x, 0, 0.5), (0.55, 0.22, 0.06), _m(VL.da_cong_trinh, mau=mau, mau2=DCH.toi(mau, 0.85), bump=0.04, ti_le=(1, 1, 1)), cha=g)
    return g


def ghe_da(x, y, xoay_z=0.0):
    """Ghế đá công viên: hai chân đá khối, mặt ván gỗ, tựa lưng ván. Mặt ngồi quay -Y ở xoay 0."""
    g = _goc("ghe_da", (x, y, 0.0), xoay_z)
    da = _m(VL.da_cong_trinh, mau="#B7B2A6", mau2="#8F8A7E", bump=0.2, ti_le=(0.6, 0.5, 0.5))
    wood = go("#B9763B")
    for sx in (-1, 1):
        _vat("ghe_chan", (sx * 0.78, 0, 0.23), (0.16, 0.50, 0.46), da, cha=g)
        _vat("ghe_tay", (sx * 0.78, 0.2, 0.62), (0.16, 0.10, 0.38), da, cha=g)
    for dy in (-0.14, 0.14):
        _vat("ghe_van", (0, dy, 0.49), (1.8, 0.24, 0.07), wood, cha=g)
    for dz in (0.72, 0.9):
        _vat("ghe_tua", (0, 0.22, dz), (1.8, 0.06, 0.15), wood, cha=g)
    return g


def bui_cay(x, y, dai=2.0, cao=0.8):
    _bo("bui_cay", (x, y, cao / 2), (dai, 0.9, cao), _m(VL.da_cong_trinh, mau="#3FA62E", mau2="#2D8A20", bump=0.06, ti_le=(1.6, 1, 1)), 0.25)


def do_san():
    cum_cau_truot()
    cum_xich_du()
    ghe_da(-11.8, -13.0, xoay_z=PI2)                                              # sát rào trái, quay mặt vào sân
    ghe_da(5.0, -6.3, xoay_z=0.0)                                                 # quay -Y, lưng dựa tường sau, phía xích đu
    ghe_da(-3.8, -1.6, xoay_z=0.0)
    for x, y, to in ((-12.2, -7.0, 0.95), (-12.4, -18.0, 0.9), (12.3, -17.0, 0.9), (12.4, -21.0, 0.85), (-6.5, -1.6, 0.8), (8.8, -1.6, 0.8), (-8.8, -15.6, 1.0), (9.0, -16.6, 1.0)):
        DCH.cay_pho(x, y, to)
    for x in (-12.0, -9.5, -7.0, 2.0, 4.5, 7.0):
        bui_cay(x, -0.9)
    for x, y, h in ((-13.0, -3.2, "#F2557A"), (-13.0, -10.0, "#FFD54A"), (-1.0, -23.0, "#F2557A")):
        DCH.cum_do_via_he((x, y, 0), "chau_cay", mau=h)
    for x, y, h in ((-4.5, -15.2, "#FF8A3D"), (-1.5, -15.2, "#F2557A"), (7.0, -18.0, "#FFD54A")):
        DCH.cum_do_via_he((x, y, 0), "chau_cay", mau=h)
    DCH.cum_do_via_he((6.4, -3.3, 0), "thung_rac")
    DCH.cum_do_via_he((-11.4, -15.6, 0), "thung_rac")
    DCH.cum_do_via_he((9.5, -14.0, 0), "ban_ghe", mau="#F2B01E")
    rao_go(-13.3, -23.0, -13.3, -1.0)
    rao_go(13.3, -23.0, 13.3, -9.6)
    DCH.cot_den_day_den(((-12.6, -12.0), (12.6, -12.0)), z_day=4.6, mau_goc=1)
    DCH.cot_den_day_den(((-12.6, -19.0), (12.6, -19.0)), z_day=4.4, mau_goc=3)


# ------------------------------------------------------------ góc rào thi công
def tam_chan(x, y, xoay_z, doi=False):
    """Một tấm rào chắn dài 1,8 m: hai cọc kim loại + ba thanh ngang đỏ/trắng xen kẽ. Mặt rào dọc theo X ở xoay 0."""
    g = _goc("rao_chan", (x, y, 0.0), xoay_z)
    kl = _m(VL.ong_kim_loai, mau="#3A3F4A")
    do_ = _m(VL.da_cong_trinh, mau="#E3342F", mau2="#B52A26", bump=0.03, ti_le=(1, 1, 1))
    tr = _m(VL.da_cong_trinh, mau="#F8FAFC", mau2="#E2E8F0", bump=0.03, ti_le=(1, 1, 1))
    for sx in (-1, 1):
        _vat("rc_coc", (sx * 0.88, 0, 0.6), (0.09, 0.09, 1.2), kl, cha=g)
    for i, z in enumerate((0.32, 0.64, 0.96)):
        _vat("rc_thanh", (0, 0, z), (1.8, 0.05, 0.22), do_ if (i + doi) % 2 == 0 else tr, cha=g)
    return g


def non_giao_thong(x, y):
    g = _goc("non_gt", (x, y, 0.0), 0.0)
    _vat("non_de", (0, 0, 0.025), (0.42, 0.42, 0.05), _m(VL.nhua_duong, mau="#2B2B33"), cha=g)
    _vat("non_than", (0, 0, 0.30), (0.30, 0.30, 0.52), _m(VL.da_cong_trinh, mau="#FF6A13", mau2="#E0560A", bump=0.03, ti_le=(1, 1, 1)), kind="cone", cha=g)
    _vat("non_dai", (0, 0, 0.30), (0.23, 0.23, 0.08), _m(VL.da_cong_trinh, mau="#FFFFFF", mau2="#E2E8F0", bump=0.02, ti_le=(1, 1, 1)), kind="cyl", cha=g)
    return g


def goc_thi_cong():
    cx, cy = CT
    for i in range(3):                                                           # mép trước (mặt quay -Y), 3 tấm
        tam_chan(cx - 1.8 + i * 1.8, cy, 0.0, doi=i % 2)
    for i in range(3):                                                           # mép trái chạy dọc +Y (cọc cuối trùng góc trước)
        tam_chan(cx - 2.7, cy + 0.9 + i * 1.8, PI2, doi=i % 2)
    # biển cảnh báo gắn trên hai trụ cao phía sau thanh rào, mặt quay -Y
    kl = _m(VL.ong_kim_loai, mau="#3A3F4A")
    for sx in (-1, 1):
        hop("cot_bien_tc_tru", (cx + sx * 1.45, cy + 0.12, 1.6), (0.09, 0.09, 3.2 - 0.0 - 0.9), kl)
    DC.bien_boi_canh("cot_bien_thi_cong", "KHU VỰC ĐANG THI CÔNG", (cx, cy - 0.0, 1.9), co=(2.8, 0.7))
    for x, y in ((cx - 2.7, cy - 1.0), (cx, cy - 1.0), (cx + 2.7, cy - 1.0)):
        non_giao_thong(x, y)
    # vật liệu và máy: đống cát, chồng gạch, ống, bao xi măng, đèn nhấp nháy
    _bo("dong_cat", (cx + 1.0, cy + 3.4, 0.35), (2.2, 1.8, 0.7), _m(VL.da_cong_trinh, mau="#E4C27B", mau2="#C9A55D", bump=0.3, ti_le=(0.8, 0.8, 0.6)), 0.45)
    mg = _m(VL.gach, mau="#C8553D", vua="#D9CDB8", bump=0.22, ti_le=(0.9, 0.6, 0.5))
    for k in range(3):
        hop("chong_gach", (cx - 1.2, cy + 3.2, 0.22 + k * 0.44), (1.2, 0.7, 0.44), mg)
    hop("ong_be_tong", (cx + 2.3, cy + 1.2, 0.22), (2.4, 0.44, 0.44), _m(VL.ong_kim_loai, mau="#9AA3AE"), rot=(0, PI2, 0), kind="cyl")
    hop("ong_be_tong", (cx + 2.3, cy + 1.2, 0.66), (2.4, 0.44, 0.44), _m(VL.ong_kim_loai, mau="#9AA3AE"), rot=(0, PI2, 0), kind="cyl")
    DCH.cum_do_via_he((cx + 0.2, cy + 1.2, 0), "bao_bot")
    hop("van_go_chong", (cx - 1.8, cy + 1.6, 0.1), (1.6, 0.8, 0.2), go("#C98A45"))
    nen.vat("den_nhay_thi_cong", "cau", (cx - 2.2, cy - 0.35, 1.28), (0.14, 0.14, 0.14), rgb=(1.0, 0.55, 0.05), emit=4.0)


# ------------------------------------------------------------ người
def nhan_vat():
    BN, DG, MN, CT_ = (-4.8, -9.1), (-3.35, -9.6), (-1.7, -9.7), (6.2, -9.4)
    cac = {}
    ke = [
        ("be_na", BN, nhin(BN, (-1.5, -13.0)), "dung_noi", 0.7, "to_mo", {}),                  # đang hỏi, mặt hướng máy
        ("duong", DG, nhin(DG, (-3.4, -13.6)) - 0.1, "dung_noi", 0.45, "ngac_nhien", dict(phu_kien=())),
        ("minh", MN, nhin(MN, (-2.2, -13.2)) - 0.1, "dung_tho", 0.8, "quyet_tam", {}),
        ("chu_tu", CT_, nhin(CT_, (0.5, -13.5)), "dua_do_truoc", 0.6, "cuoi_nua", {}),
    ]
    for kh, vt, hg, hd, t, mat, ghi in ke:
        cac[kh] = (chung.nguoi(kh, (vt[0], vt[1], 0.0), hg, **ghi), hd, t, mat)
    lookdev_ro.min_nhua([n.goc for n, *_ in cac.values()])
    for kh, (n, hd, t, mat) in cac.items():
        dien(n.goc, n.ma, mat, giu_dang=True)
        actions_ro.ap_dang(n.goc, actions_ro.dang(hd, t))
        chinh_rig_ro.cham_dat(n.goc, 0.0)
    return {kh: v[0] for kh, v in cac.items()}


def bang_diem(nv):
    """LED 01 / 88 / 99 cách đỉnh tóc 0,34 m, mặt chính quay -Y (các máy sân), mặt sau quay +Y."""
    for kh, so in (("duong", "01"), ("minh", "88"), ("be_na", "99")):
        n = nv[kh]
        vt = (n.goc.location.x, n.goc.location.y, SP.dinh_dau(n.goc) + 0.34)
        DC.bang_diem_noi("so_led_" + kh, so, vt, xoay_z=0.0)
        DC.bang_diem_noi("so_led_" + kh + "_sau", so, vt, xoay_z=math.pi)


# ------------------------------------------------------------ máy, kiểm, render
def may_quay():
    col = bpy.data.collections.new("Cameras")
    nen.SC.collection.children.link(col)
    for ten, (vt, dich, lens, _) in MAY.items():
        cd = bpy.data.cameras.new(ten)
        cd.sensor_fit, cd.sensor_height, cd.lens = "VERTICAL", 36.0, lens
        cd.clip_start, cd.clip_end = 0.05, 200.0
        cd.dof.use_dof = False
        o = bpy.data.objects.new(ten, cd)
        col.objects.link(o)
        o.location = vt
        o.rotation_euler = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y").to_euler()
    nen.SC.camera = bpy.data.objects["Cam_Test_01"]


def kiem(nv):
    bo = check_intersect.BoKiemGiaoCat(nen.SC)
    loi = []
    for ten in MAY:
        loi += [(ten,) + tuple(map(str, x)) for x in bo.kiem_khung(dict(nv), cam=bpy.data.objects[ten])]
    kq = sorted({x[1:] for x in loi})
    print("KIEM_INTERSECT cap_loi=%d" % len(kq), flush=True)
    for x in kq[:30]:
        print("    giao", x, flush=True)
    loi_kd = 0
    for ten, (_, _, _, ai) in MAY.items():
        cam = bpy.data.objects[ten]
        for vai in ai:
            r = check_safe_frame.kiem_khung_an_toan(nen.SC, cam, nv, vai, ten, ngoai_le=None)
            print("SAFE_FRAME %s %s %s %s head=%s face=%s" % (ten, vai, r["muc"], ",".join(r["ly_do"]), r["head_uv"], r["face_uv"]), flush=True)
            loi_kd += r["muc"] == "ERROR"
    print("KIEM_SAFE_FRAME error=%d" % loi_kd, flush=True)
    return len(kq), loi_kd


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
    r = subprocess.run([ve_trang_phuc.tim_python_pillow(), "-c", SP.MA_GHEP, json.dumps([ds, ra_luoi, list(MAY)])], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError("ghép lưới lỗi: " + r.stderr[-800:])
    print("LUOI", ra_luoi, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ra", default=os.path.join(OUT, "tap3_san.blend"))
    p.add_argument("--luoi", default=os.path.join(OUT, "luoi-set-san-tap3.jpg"))
    p.add_argument("--ghi-de", action="store_true")
    p.add_argument("--khong-render", action="store_true")
    p.add_argument("--cam", default=None, help="chỉ render các máy này, không ghép lưới, không lưu .blend")
    p.add_argument("--sat", type=float, default=1.15)
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    ra = os.path.abspath(a.ra)
    if os.path.exists(ra) and not a.ghi_de and not a.cam:
        raise SystemExit("đã có %s (có thể chứa góc máy đã chỉnh). Thêm --ghi-de nếu muốn dựng lại." % ra)
    nen.khoi_tao()
    nen_san()
    tuong_nha()
    do_san()
    goc_thi_cong()
    nv = nhan_vat()
    bang_diem(nv)
    AS.ap_dung("NGAY_SANG", goc_nang=(-40, 38))
    may_quay()
    AS.cau_hinh_render((540, 960), 24, scene=nen.SC)
    for g in bpy.data.node_groups:
        for nd in g.nodes:
            if nd.bl_idname == "CompositorNodeHueSat":
                nd.inputs["Saturation"].default_value = a.sat
    nen.SC.view_layers[0].eevee.ambient_occlusion_distance = 1.0
    bpy.context.view_layer.update()
    kq, kd = kiem(nv)
    if not a.cam:
        os.makedirs(os.path.dirname(ra), exist_ok=True)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=ra)
        print("DA_LUU", ra, flush=True)
    if not a.khong_render:
        render_luoi(os.path.abspath(a.luoi), tempfile.mkdtemp(prefix="set_san_"), a.cam)
    print("TONG giao_cat=%d khung_an_toan_error=%d" % (kq, kd), flush=True)


if __name__ == "__main__":
    main()
