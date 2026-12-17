"""Thư viện dựng cụm cảnh phố hiện đại chuẩn Rô, dùng chung mọi tập. MỌI khối đều gán vật liệu của vat_lieu_ro (gạch, đá, gỗ, kính bóng,
nhựa đường, ống kim loại): CẤM tô màu phẳng trơn (chỉ bóng đèn phát sáng là Emission thuần).

    import do_canh_hien_dai as DC
    DC.via_he_long_duong(35, 3.8, 3.0, y0=-9)                                       # đường nhựa + vạch + bó vỉa + 2 vỉa hè đá lát (trục +Y)
    DC.nha_pho("nha1", (-4.9, 5.0, 0), 6.0, 7.0, 3, "#F6E7C1", "gach", xoay_z=math.pi / 2)   # dãy trái: mặt tiền quay +X
    DC.mai_hien("hien1", (-4.9, 5.0, 2.6), 4.0, 1.3, "#F28C28", "#FBF6EA", xoay_z=math.pi / 2)
    DC.bien_treo_vuong_goc("bt1", "CÀ PHÊ", (-4.9, 5.4, 2.3), "#3B2314", "#FFE9C7", "#C58B4A", xoay_z=math.pi / 2)
    DC.cot_den_day_den(((-2.15, 4.0), (2.15, 4.0)))
    DC.cum_do_via_he((-4.4, 5.0, 0), "chau_cay")                                   # chau_cay | thung_rac | ban_ghe | bao_bot

Hệ trục cục bộ của nhà / hiên / biển treo: mặt tiền nằm ở y = 0 và quay về -Y, bề rộng theo +X, chiều sâu về +Y. `xoay_z` quay cả cụm
quanh vi_tri: dãy nhà bên TRÁI phố (x < 0, mặt tiền quay +X) dùng xoay_z = +pi/2, bên PHẢI dùng -pi/2, nhà chặn cuối phố dùng 0.
Mọi tên bắt đầu bằng tiền tố được check_intersect cho phép (nen_, nha_, mai_, cot_, ban_, cay_).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
if D not in sys.path:
    sys.path.insert(0, D)
import bien_hieu
import goc_pho_ro as pho
import nen
import vat_lieu_ro as VL

H_TANG = 3.0                      # cao một tầng (m)
Z_SONG = -0.12                    # mặt lòng đường (vỉa hè ở z = 0)
_CACHE = {}


def _m(ham, *a, **k):
    """Vật liệu dùng chung: cùng tham số thì dùng lại một vật liệu."""
    khoa = (ham.__name__, repr(a), repr(sorted(k.items())))
    if khoa not in _CACHE:
        _CACHE[khoa] = ham(*a, **k)
    return _CACHE[khoa]


def toi(h, k):
    return "#%02X%02X%02X" % tuple(min(255, int(int(h[i:i + 2], 16) * k)) for i in (1, 3, 5))


def _goc(ten, vi_tri, xoay_z):
    e = bpy.data.objects.new(ten, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.1
    nen.SC.collection.objects.link(e)
    e.location = vi_tri
    e.rotation_euler = (0, 0, xoay_z)
    return e


def _vat(ten, loc, size, mat, rot=(0, 0, 0), kind="cube", cha=None):
    o = nen.vat(ten, kind, loc, size, rot, rgb=(0.6, 0.6, 0.6), cha=cha)
    o.material_slots[0].material = mat
    return o


def _bo(ten, loc, size, mat, r=0.1, rot=(0, 0, 0), cha=None):
    """Hộp bo tròn (tán cây, bao bột, bụi) gán vật liệu vat_lieu_ro."""
    o = pho.bo_tron(loc, size, "#FFFFFF", r, rot=rot)
    o.name = ten
    o.material_slots[0].material = mat
    if cha is not None:
        o.parent = cha
    return o


# ------------------------------------------------------------------ 1. lòng đường + vỉa hè
def via_he_long_duong(dai, rong_duong, rong_via_he, y0=0.0, qua_duong_y=None):
    """Trục phố dọc +Y từ y0 đến y0 + dai, tâm x = 0: lòng đường nhựa_duong (mặt z = -0,12), vạch kẻ trắng (giữa đứt, hai mép,
    ngựa vằn tại qua_duong_y nếu có), bó vỉa đá, hai vỉa hè da_lat rộng rong_via_he (mặt z = 0) và nền đất đệm bên dưới."""
    nua = rong_duong / 2
    cy = y0 + dai / 2
    nen_ = lambda ten, loc, size, mat: _vat(ten, loc, size, mat)
    s = (90, dai + 40, 0.4)
    nen_("nen_dat", (0, cy, -0.5), s, _m(VL.da_cong_trinh, mau="#B9B4A6", mau2="#9A9588", bump=0.1, ti_le=tuple(v * 0.3 for v in s)))
    s = (rong_duong + 0.1, dai, 0.2)
    nen_("nen_duong", (0, cy, -0.22), s, _m(VL.nhua_duong, ti_le=s))
    sk = (0.16, dai, 0.16)
    mk = _m(VL.da_cong_trinh, mau="#C9CFD8", mau2="#A8B0BD", bump=0.12, ti_le=sk)
    sv = (rong_via_he, dai, 0.2)
    mv = _m(VL.da_lat, mau="#D8DEE9", mau2="#C5CEDB", vua="#8A95A5", bump=0.18, ti_le=tuple(v * 0.6 for v in sv))
    for sg in (-1, 1):
        nen_("nen_bo_via", (sg * (nua + 0.04), cy, -0.04), sk, mk)                        # bó vỉa: cao từ -0,12 đến +0,04
        nen_("nen_via_he", (sg * (nua + 0.08 + rong_via_he / 2 - 0.08), cy, -0.1), sv, mv)
    ma_vach = _m(VL.da_cong_trinh, mau="#F1F5F9", mau2="#DDE3EC", bump=0.03, ti_le=(1, 1, 1))
    n = int(dai / 2.4)
    for i in range(n):
        y = y0 + 1.2 + i * 2.4
        if qua_duong_y is not None and abs(y - qua_duong_y) < 2.2:
            continue
        nen_("nen_vach_giua", (0, y, Z_SONG + 0.004), (0.16, 1.3, 0.012), ma_vach)
    for sg in (-1, 1):
        nen_("nen_vach_le", (sg * (nua - 0.16), cy, Z_SONG + 0.004), (0.10, dai, 0.012), ma_vach)
    if qua_duong_y is not None:
        k = int((rong_duong - 0.7) / 0.54)
        for i in range(k):
            nen_("nen_vach_ngang", (-(k - 1) * 0.27 + i * 0.54, qua_duong_y, Z_SONG + 0.004), (0.34, 3.0, 0.012), ma_vach)


# ------------------------------------------------------------------ 2. nhà phố 2-3 tầng
def nha_pho(ten, vi_tri, rong, sau, tang, mau_tuong, kieu="gach", xoay_z=0.0, cua_mau="#2E7D8C"):
    """Nhà phố `tang` tầng. vi_tri = giữa chân mặt tiền (z = 0); rong theo mặt tiền, sau = chiều sâu khối nhà.
    kieu="gach": mặt tiền ốp gạch xếp so le (vat_lieu_ro.gach); kieu khác: tường đá công trình sần (da_cong_trinh).
    Có: cửa sổ kính bóng (kinh_bong) trong khung viền, cửa đi gỗ, gờ mái, ban công ván gỗ ở tầng 2 kèm cục nóng điều hòa."""
    g = _goc("nha_" + ten, vi_tri, xoay_z)
    cao = tang * H_TANG
    s = (rong - 0.04, sau, cao)
    _vat("nha_%s_than" % ten, (0, sau / 2, cao / 2), s, _m(VL.da_cong_trinh, mau=mau_tuong, mau2=toi(mau_tuong, 0.86), bump=0.10, ti_le=s), cha=g)
    if kieu == "gach":                                           # tấm ốp gạch mặt tiền (hoa văn nằm trên mặt XZ của tấm)
        sg = (rong - 0.04, 0.05, cao)
        mg = _m(VL.gach, mau=mau_tuong, vua="#D9CDB8", bump=0.22, xoay=(-math.pi / 2, 0, 0), ti_le=tuple(v * 1.2 for v in sg))
        _vat("nha_%s_gach" % ten, (0, -0.02, cao / 2), sg, mg, cha=g)
    khung = _m(VL.da_cong_trinh, mau="#F4EFE4", mau2="#E6D8B8", bump=0.06, ti_le=(1, 1, 1))
    kinh = _m(VL.kinh_bong, mau="#3F7FBF")
    go_cua = _m(VL.van_go, mau=cua_mau, mau2=toi(cua_mau, 0.7), ti_le=(1, 1, 1))
    go_rao = _m(VL.van_go, mau="#B9763B", mau2="#7E4E2A", ti_le=(1, 1, 1))
    n = max(2, round(rong / 2.0))
    cs = lambda k: -rong / 2 + rong * (k + 0.5) / n
    for t in range(tang):                                        # cửa sổ từng tầng; tầng trệt chừa ô cho cửa đi
        zc = t * H_TANG + (1.55 if t == 0 else 1.75)
        for k in range(n):
            if t == 0 and k == n // 2:
                continue
            x = cs(k)
            _vat("nha_%s_cs_khung" % ten, (x, -0.035, zc), (1.15, 0.07, 1.42), khung, cha=g)
            _vat("nha_%s_cs_kinh" % ten, (x, -0.08, zc), (0.95, 0.04, 1.2), kinh, cha=g)
            _vat("nha_%s_cs_bec" % ten, (x, -0.09, zc - 0.74), (1.34, 0.16, 0.09), khung, cha=g)
        _vat("nha_%s_gio" % ten, (0, -0.06, (t + 1) * H_TANG - 0.12), (rong + 0.08, 0.14, 0.2), khung, cha=g)
    xd = cs(n // 2)
    _vat("nha_%s_cua_khung" % ten, (xd, -0.04, 1.1), (1.22, 0.08, 2.24), khung, cha=g)
    _vat("nha_%s_cua" % ten, (xd, -0.09, 1.05), (1.0, 0.05, 2.1), go_cua, cha=g)
    _vat("nha_%s_mai" % ten, (0, 0.05, cao + 0.13), (rong + 0.12, 0.5, 0.26), khung, cha=g)
    if tang >= 2:                                                # ban công ván gỗ ở tầng 2 + cục nóng điều hòa
        zb = H_TANG + 0.05
        _vat("nha_%s_bancong" % ten, (0, -0.37, zb), (rong - 0.3, 0.74, 0.1), go_rao, cha=g)
        _vat("nha_%s_rao_tay" % ten, (0, -0.72, zb + 0.95), (rong - 0.3, 0.06, 0.07), go_rao, cha=g)
        for i in range(max(2, int((rong - 0.3) / 0.5)) + 1):
            x = -(rong - 0.3) / 2 + i * (rong - 0.3) / max(2, int((rong - 0.3) / 0.5))
            _vat("nha_%s_rao_cot" % ten, (x, -0.72, zb + 0.5), (0.05, 0.05, 0.9), go_rao, cha=g)
        xa = rong / 2 - 0.75
        _vat("nha_%s_dh" % ten, (xa, -0.3, zb + 0.30), (0.62, 0.40, 0.5), _m(VL.ong_kim_loai, mau="#E5E7EB"), cha=g)
        _vat("nha_%s_dh_luoi" % ten, (xa, -0.505, zb + 0.30), (0.36, 0.36, 0.02), _m(VL.ong_kim_loai, mau="#6B7280"),
             rot=(math.pi / 2, 0, 0), kind="cyl", cha=g)
    return g


# ------------------------------------------------------------------ 3. mái hiên sọc
def mai_hien(ten, vi_tri, rong, sau, mau1, mau2, xoay_z=0.0, doc=0.32):
    """Mái hiên vải sọc xen hai màu, nhô ra sau (m) từ mặt tiền, dốc xuống `doc` m ở mép ngoài; khung ống kim loại (hai tay đỡ + thanh mép).
    vi_tri = điểm giữa chân hiên sát tường (z = cao mép trong)."""
    g = _goc("mai_" + ten, vi_tri, xoay_z)
    th = math.atan2(doc, sau)
    dai = math.hypot(sau, doc)
    n = max(4, int(rong / 0.25))
    w = rong / n
    mv = (_m(VL.da_cong_trinh, mau=mau1, mau2=toi(mau1, 0.88), bump=0.05, ti_le=(1, 1, 1)),
          _m(VL.da_cong_trinh, mau=mau2, mau2=toi(mau2, 0.9), bump=0.05, ti_le=(1, 1, 1)))
    for i in range(n):
        x = -rong / 2 + w * (i + 0.5)
        _vat("mai_%s_soc" % ten, (x, -sau / 2, -doc / 2), (w, dai, 0.04), mv[i % 2], rot=(th, 0, 0), cha=g)
        _vat("mai_%s_ria" % ten, (x, -sau - 0.01, -doc - 0.10), (w, 0.03, 0.2), mv[(i + 1) % 2], cha=g)
    kl = _m(VL.ong_kim_loai, mau="#3A3F4A")
    _vat("mai_%s_thanh" % ten, (0, -sau, -doc - 0.215), (rong, 0.05, 0.05), kl, cha=g)
    for sx in (-1, 1):
        x = sx * (rong / 2 - 0.12)
        o = nen.thanh("mai_%s_tay" % ten, (x, -0.02, -0.1), (x, -sau + 0.04, -doc - 0.18), 0.045, (0.3, 0.3, 0.3), cha=g)
        o.material_slots[0].material = kl
    return g


# ------------------------------------------------------------------ 4. biển treo vuông góc mặt tiền
def bien_treo_vuong_goc(ten, chu, vi_tri, nen_, mau, vien, xoay_z=0.0):
    """Biển nhô ngang vuông góc mặt tiền (kiểu led 2:1 của bien_hieu, hai mặt chữ), treo từ thanh sắt + 2 dây xích.
    vi_tri = điểm trên tường ngang tâm biển (z = tâm biển)."""
    g = _goc("cot_" + ten, vi_tri, xoay_z)
    anh = bien_hieu.dam_bao("led", chu=chu, nen=nen_, mau=mau, vien=vien)
    sat = _m(VL.ong_kim_loai, mau="#2A2F38")
    xich = _m(VL.ong_kim_loai, mau="#9AA3AE")
    _vat("cot_%s_neo" % ten, (0, -0.07, 0.45), (0.12, 0.14, 0.14), sat, cha=g)
    _vat("cot_%s_tay" % ten, (0, -0.57, 0.45), (0.05, 1.0, 0.05), sat, cha=g)
    for dy in (-0.38, -1.06):
        _vat("cot_%s_xich" % ten, (0, dy, 0.33), (0.025, 0.025, 0.26), xich, cha=g)
    yc = -0.72
    _vat("cot_%s_khung" % ten, (0, yc, 0), (0.05, 0.86, 0.46), _m(VL.ong_kim_loai, mau=vien), cha=g)
    for sx, rz in ((-1, -math.pi / 2), (1, math.pi / 2)):
        o = bien_hieu.tam("cot_%s_mat" % ten, anh, (sx * 0.0275, yc, 0), (0.78, 0.39), xoay_z=rz)
        o.parent = g
    return g


# ------------------------------------------------------------------ 5. cột đèn + dây đèn
def cot_den_day_den(vi_tri_cap_cot, z_day=4.6, vong=0.5, mau_goc=0):
    """Cặp cột đèn ống kim loại hai bên phố ((x1, y1), (x2, y2)) cao quá z_day, đầu đèn phát sáng, và dây đèn căng giữa hai cột
    võng `vong` m với các bóng nhiều màu phát sáng Emission 4,0."""
    kl = _m(VL.ong_kim_loai, mau="#2F3B4A")
    pts_cot = []
    for (x, y) in vi_tri_cap_cot:
        h = z_day + 0.35
        huong = -1 if x > 0 else 1                               # tay đèn chìa ra phía lòng đường
        _vat("cot_den_than", (x, y, h / 2), (0.13, 0.13, h), kl, kind="cyl")
        _vat("cot_den_de", (x, y, 0.12), (0.30, 0.30, 0.24), kl)
        _vat("cot_den_tay", (x + huong * 0.28, y, h - 0.1), (0.62, 0.09, 0.09), kl)
        nen.vat("cot_den_dau", "cube", (x + huong * 0.58, y, h - 0.16), (0.34, 0.26, 0.14), rgb=pho.hx("#FFF4D6"), rough=0.4, emit=2.6)
        pts_cot.append(Vector((x, y, z_day)))
    a, b = pts_cot
    pts = []
    so = 16
    for i in range(so + 1):
        u = i / so
        p = a.lerp(b, u)
        p.z -= vong * 4 * u * (1 - u)
        pts.append(p)
    day = _m(VL.ong_kim_loai, mau="#2A2F38")
    for p, q in zip(pts, pts[1:]):
        _vat_day = nen.thanh("cot_day_den", tuple(p), tuple(q), 0.025, (0.2, 0.2, 0.2))
        _vat_day.material_slots[0].material = day
    mau = ("#FFD54A", "#FF8A3D", "#FF5C8A", "#5CD6FF", "#9BE564")
    for i, p in enumerate(pts[1:-1]):
        nen.vat("cot_day_den_bong", "cau", (p.x, p.y, p.z - 0.10), (0.15, 0.15, 0.15), rgb=pho.hx(mau[(i + mau_goc) % 5]), rough=0.4, emit=4.0)


# ------------------------------------------------------------------ 6. đạo cụ đời thường trên vỉa hè
def cum_do_via_he(vi_tri, loai="chau_cay", xoay_z=0.0, mau="#F2557A"):
    """loai = chau_cay (bồn hoa) | thung_rac | ban_ghe (bàn cà phê + 2 ghế) | bao_bot (hai bao bột chồng). vi_tri[2] = mặt sàn (chạm đất)."""
    g = _goc("ban_" + loai, vi_tri, xoay_z)
    kl = _m(VL.ong_kim_loai, mau="#3A3F4A")
    if loai == "chau_cay":
        _vat("cay_bon", (0, 0, 0.2), (0.9, 0.5, 0.4), _m(VL.da_cong_trinh, mau="#C9603A", mau2="#A94E2C", bump=0.12, ti_le=(0.9, 0.5, 0.4)), cha=g)
        _vat("cay_bon_vien", (0, 0, 0.41), (0.96, 0.56, 0.06), _m(VL.da_cong_trinh, mau="#DB7448", mau2="#B85F38", bump=0.08, ti_le=(1, 1, 1)), cha=g)
        _bo("cay_bon_la", (0, 0, 0.62), (0.80, 0.40, 0.36), _m(VL.da_cong_trinh, mau="#3FA62E", mau2="#2D8A20", bump=0.06, ti_le=(1.6, 1, 1)), 0.12, cha=g)
        mh = _m(VL.da_cong_trinh, mau=mau, mau2=toi(mau, 0.85), bump=0.03, ti_le=(1, 1, 1))
        for dx, dy, dz in ((-0.28, -0.08, 0.84), (0.0, 0.1, 0.9), (0.27, -0.06, 0.85), (-0.1, -0.12, 0.88)):
            _vat("cay_bon_hoa", (dx, dy, dz), (0.12, 0.12, 0.12), mh, kind="cau", cha=g)
    elif loai == "thung_rac":
        _vat("ban_rac_than", (0, 0, 0.45), (0.46, 0.46, 0.9), _m(VL.ong_kim_loai, mau="#1F9D55"), kind="cyl", cha=g)
        _vat("ban_rac_dai", (0, 0, 0.55), (0.475, 0.475, 0.10), _m(VL.ong_kim_loai, mau="#F1F5F9"), kind="cyl", cha=g)
        _vat("ban_rac_nap", (0, 0, 0.94), (0.52, 0.52, 0.08), _m(VL.ong_kim_loai, mau="#15803D"), kind="cyl", cha=g)
    elif loai == "ban_ghe":
        go = _m(VL.van_go, mau=mau if mau != "#F2557A" else "#F2B01E", mau2="#B07A1A", ti_le=(1, 1, 1))
        _vat("ban_cf_chan", (0, 0, 0.36), (0.09, 0.09, 0.72), kl, kind="cyl", cha=g)
        _vat("ban_cf_de", (0, 0, 0.03), (0.42, 0.42, 0.06), kl, kind="cyl", cha=g)
        _vat("ban_cf_mat", (0, 0, 0.75), (0.72, 0.72, 0.06), go, kind="cyl", cha=g)
        _vat("ban_cf_coc", (0.1, -0.05, 0.83), (0.08, 0.08, 0.10), _m(VL.da_cong_trinh, mau="#FFFFFF", mau2="#E5E7EB", bump=0.02, ti_le=(1, 1, 1)), kind="cyl", cha=g)
        for dy in (-0.62, 0.62):
            _vat("ban_cf_ghe", (0, dy, 0.44), (0.36, 0.36, 0.06), go, kind="cyl", cha=g)
            _vat("ban_cf_ghe_chan", (0, dy, 0.21), (0.07, 0.07, 0.42), kl, kind="cyl", cha=g)
    elif loai == "bao_bot":
        mb = _m(VL.da_cong_trinh, mau="#E8DCC0", mau2="#D2C3A0", bump=0.1, ti_le=(0.8, 0.6, 1))
        _bo("ban_bao_bot", (0, 0, 0.26), (0.40, 0.30, 0.52), mb, 0.12, cha=g)
        _bo("ban_bao_bot", (0.02, 0.0, 0.58), (0.36, 0.26, 0.12), mb, 0.05, rot=(0, 0, 0.3), cha=g)
    else:
        raise KeyError("loai %r: có chau_cay, thung_rac, ban_ghe, bao_bot" % loai)
    return g


# ------------------------------------------------------------------ phụ: cây phố bằng vat_lieu_ro
def cay_pho(x, y, to=1.0):
    """Cây phố khối: thân ván gỗ + tán ba cụm bo tròn đá công trình xanh (sắc độ biến thiên)."""
    g = _goc("cay_pho", (x, y, 0), 0.0)
    _vat("cay_than", (0, 0, 0.8 * to), (0.30 * to, 0.30 * to, 1.6 * to), _m(VL.van_go, mau="#8A5530", mau2="#5E3A1E", ti_le=(1, 1, 1)), kind="cyl", cha=g)
    xanh = _m(VL.da_cong_trinh, mau="#4CB43A", mau2="#2F8F28", bump=0.06, ti_le=(1.2, 1.2, 1.2))
    _bo("cay_tan", (0, 0, 2.35 * to), (1.7 * to, 1.7 * to, 1.2 * to), xanh, 0.5 * to, cha=g)
    _bo("cay_tan", (0.30 * to, 0.1 * to, 3.0 * to), (1.2 * to, 1.2 * to, 0.9 * to), xanh, 0.4 * to, cha=g)
    _bo("cay_tan", (-0.35 * to, -0.1 * to, 2.95 * to), (1.0 * to, 1.0 * to, 0.8 * to), xanh, 0.35 * to, cha=g)
    return g
