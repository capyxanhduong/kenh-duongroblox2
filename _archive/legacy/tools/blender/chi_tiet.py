"""Chi tiết thành phố (cụm bối cảnh sống, style-chuan-ro.md mục 4): cửa và cửa sổ mọi nhà, vỉa hè, cột đèn, dây điện, sạp hàng,
xe máy đậu, hàng rào, khóm hoa, dãy nhà thứ hai, ruộng lúa, bến thuyền, mây; đồ đạc thêm cho ba phòng.
Mọi thứ ngoài trời hỏi chua(x, y, r) để không đặt vào chỗ máy quay."""
import math
import random

import nen
import the_gioi as tg
from nen import vat, thanh, khop

H = tg.hx
KINH = H("#9FD4F2")
KHUNG = H("#F4EFE4")


def them(chua):
    rnd = random.Random(2026)
    _cua_nha(rnd)
    _via_he_va_cot_den(chua, rnd)
    _sap_hang(chua, rnd)
    _nha_hang_hai(chua, rnd)
    _hoa_va_rao(chua, rnd)
    _ruong(chua, rnd)
    _ben_thuyen(rnd)
    _may_troi(rnd)
    _mat_tien_tru_so(rnd)
    _ven_ho(chua, rnd)
    _cay_xanh(chua, rnd)
    _ria_bai_co(chua, rnd)
    _phong_ban_do(rnd)
    _kho(rnd)
    _phong_doi_chieu(rnd)


def _tam(ten, mat, cx, cy, w, d, lech, z, rong, cao, rgb, day=0.05, **kw):
    """Tấm mỏng dán lên mặt nhà: mat = 'N','S','E','W'; lech = dịch ngang trên mặt."""
    if mat in "NS":
        s = 1 if mat == "N" else -1
        return vat(ten, "cube", (cx + lech, cy + s * (d / 2 + day / 2), z), (rong, day, cao), rgb=rgb, ntap="nha", **kw)
    s = 1 if mat == "E" else -1
    return vat(ten, "cube", (cx + s * (w / 2 + day / 2), cy + lech, z), (day, rong, cao), rgb=rgb, ntap="nha", **kw)


def _cua_nha(rnd):
    """Cửa ra vào quay ra đường hoặc ra hẻm, cửa sổ khung trắng trên các mặt, bậc thềm, mái hiên màu."""
    mau_cua = [H("#8A4B24"), H("#2F6E8C"), H("#7A2E22"), H("#3C6B3A")]
    for ten, cx, cy, w, d, h in list(tg.NHA_DS):
        if ten == "ts":
            continue
        if ten.startswith("h"):
            truoc = "E" if cx < 30 else "W"
        elif ten.startswith("n"):
            truoc = "E" if cx < -8 else "W"
        else:
            truoc = "N" if tg.S_y(cx) > cy else "S"
        for mat in "NSEW":
            ngang = w if mat in "NS" else d
            if mat == truoc:
                mc = rnd.choice(mau_cua)
                _tam("cua_k", mat, cx, cy, w, d, 0.0, 1.12, 1.30, 2.24, KHUNG, 0.04)
                _tam("cua_c", mat, cx, cy, w, d, 0.0, 1.07, 1.10, 2.10, mc, 0.07, kieu="go")
                _tam("cua_num", mat, cx, cy, w, d, 0.36, 1.05, 0.08, 0.08, H("#F2C94C"), 0.11)
                _tam("hien", mat, cx, cy, w, d, 0.0, 2.55, 2.1, 0.12, rnd.choice([H("#D93A2B"), H("#2F80C2"), H("#E8A21C")]), 0.65)
                cho = [-ngang * 0.31, ngang * 0.31]
            else:
                cho = [-ngang * 0.24, ngang * 0.24] if ngang > 4.2 else [0.0]
            for x in cho:
                _tam("so_k", mat, cx, cy, w, d, x, 1.75, 1.12, 1.02, KHUNG, 0.04)
                _tam("so_g", mat, cx, cy, w, d, x, 1.75, 0.94, 0.84, KINH, 0.06, rough=0.25)
                _tam("so_d", mat, cx, cy, w, d, x, 1.75, 0.06, 0.84, KHUNG, 0.08)
                _tam("so_b", mat, cx, cy, w, d, x, 1.17, 1.22, 0.10, H("#B9B1A2"), 0.16)
        _tam("chan_tuong", "N", cx, cy, w, d, 0.0, 0.17, w + 0.08, 0.34, H("#8F877A"), 0.04)
        _tam("chan_tuong", "S", cx, cy, w, d, 0.0, 0.17, w + 0.08, 0.34, H("#8F877A"), 0.04)


def _via_he_va_cot_den(chua, rnd):
    for a, b in zip(tg.S_PTS, tg.S_PTS[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        g = math.atan2(dy, dx)
        n = (-math.sin(g), math.cos(g))
        for s in (-1, 1):
            m = ((a[0] + b[0]) / 2 + n[0] * s * (tg.S_W / 2 + 1.25), (a[1] + b[1]) / 2 + n[1] * s * (tg.S_W / 2 + 1.25))
            vat("via_he", "cube", (m[0], m[1], 0.018), (L, 1.6, 0.036), (0, 0, g), H("#CDBB9A"), ntap="dat", kieu="gach")
        # vạch giữa đường
        for k in range(int(L // 4)):
            u = (k + 0.5) * 4 / L
            vat("vach_giua", "cube", (a[0] + dx * u, a[1] + dy * u, 0.064), (1.8, 0.14, 0.006), (0, 0, g), H("#F2E6C0"), ntap="dat")
    x = -64.0
    s = 1
    truoc = None
    while x < 72:
        y = tg.S_y(x) + s * (tg.S_W / 2 + 0.85)
        if not chua(x, y, 2.2) and not (tg.HQ_RECT[0] - 1 < x < tg.HQ_RECT[2] + 1 and s < 0):
            vat("cot_den", "cyl", (x, y, 2.1), (0.14, 0.14, 4.2), rgb=H("#3D4650"), ntap="nha")
            vat("tay_den", "cube", (x, y - s * 0.35, 4.15), (0.09, 0.8, 0.09), rgb=H("#3D4650"), ntap="nha")
            vat("bong_den", "cube", (x, y - s * 0.72, 4.05), (0.36, 0.30, 0.18), rgb=H("#FFE9A8"), ntap="nha", emit=0.55)
            if truoc and s == truoc[2]:
                thanh("day_dien", (truoc[0], truoc[1], 3.95), (x, y, 3.95), 0.025, H("#22262B"), ntap="nha")
            truoc = (x, y, s)
        x += 11.0
        s = -s
    # xe máy đậu trên vỉa hè
    for k in range(16):
        x = rnd.uniform(-60, 68)
        s = rnd.choice((-1, 1))
        y = tg.S_y(x) + s * (tg.S_W / 2 + 1.75)
        if chua(x, y, 3.0) or tg.HQ_RECT[0] - 2 < x < tg.HQ_RECT[2] + 2:
            continue
        mau = rnd.choice([H("#D93A2B"), H("#2F80C2"), H("#222831"), H("#E8A21C"), H("#3C8C5A")])
        for dx in (-0.55, 0.55):
            vat("xm_banh", "cyl", (x + dx, y, 0.28), (0.56, 0.56, 0.16), (math.pi / 2, 0, 0), H("#17181A"), ntap="nha")
        vat("xm_than", "cube", (x, y, 0.55), (1.0, 0.30, 0.30), rgb=mau, ntap="nha")
        vat("xm_yen", "cube", (x - 0.15, y, 0.76), (0.62, 0.26, 0.12), rgb=H("#15161A"), ntap="nha")
        vat("xm_co", "cube", (x + 0.52, y, 0.80), (0.10, 0.10, 0.62), rgb=mau, ntap="nha")
        vat("xm_lai", "cube", (x + 0.52, y, 1.10), (0.08, 0.62, 0.07), rgb=H("#15161A"), ntap="nha")


def _sap_hang(chua, rnd):
    """Sạp trái cây, hàng nước ven phố: bàn gỗ, mái bạt sọc, thúng quả."""
    dat = 0
    for k in range(60):
        if dat >= 9:
            break
        x = rnd.uniform(-58, 66)
        s = rnd.choice((-1, 1))
        y = tg.S_y(x) + s * (tg.S_W / 2 + 2.9)
        if chua(x, y, 4.0) or any(tg.trong_rect(r, x, y, 3.0) for r in (tg.HQ_RECT, tg.ALLEY_H, tg.ALLEY_N)):
            continue
        if any(abs(x - cx) < w / 2 + 1.4 and abs(y - cy) < d / 2 + 1.0 for _, cx, cy, w, d, _h in tg.NHA_DS):
            continue
        dat += 1
        vat("sap_ban", "cube", (x, y, 0.45), (2.0, 0.9, 0.9), rgb=H("#B07A48"), ntap="nha", kieu="go")
        for dx in (-1.0, 1.0):
            vat("sap_cot", "cube", (x + dx, y, 1.2), (0.08, 0.08, 2.4), rgb=H("#8A5A32"), ntap="nha")
        mau = rnd.choice([H("#D93A2B"), H("#2F80C2"), H("#3C8C5A")])
        for i in range(6):
            vat("sap_bat", "cube", (x - 1.0 + 0.2 + i * 0.4, y - s * 0.15, 2.45), (0.4, 1.5, 0.07), (s * 0.16, 0, 0),
                mau if i % 2 == 0 else KHUNG, ntap="nha")
        for i in range(12):
            vat("qua", "ico", (x - 0.8 + (i % 6) * 0.32, y - 0.22 + (i // 6) * 0.4, 1.02), (0.24, 0.24, 0.22),
                rgb=rnd.choice([H("#F2A31B"), H("#D93A2B"), H("#9CC62E"), H("#F2D24C")]), ntap="nha")


def _nha_hang_hai(chua, rnd):
    """Thêm nhà phía sau hai bên phố để thị trấn dày, không phải một dãy giữa đồng trống."""
    cols = [H("#E9C47E"), H("#A9CFE0"), H("#EBDDAE"), H("#D89B84"), H("#B6D4A4"), H("#E8B58C")]
    mai = [H("#B0402C"), H("#7A5446"), H("#8C3A22"), H("#356A8A")]
    them_ds = []
    n = 0
    for k in range(700):
        if n >= 44:
            break
        x = rnd.uniform(-78, 82)
        s = rnd.choice((-1, 1))
        y = tg.S_y(x) + s * rnd.uniform(17, 34)
        w, d, h = rnd.uniform(4.6, 7.0), rnd.uniform(4.6, 6.4), rnd.uniform(3.0, 4.2)
        r = max(w, d) / 2
        if y > 20 or chua(x, y, r + 7.0):
            continue
        if any(tg.trong_rect(q, x, y, r + 3.0) for q in (tg.HQ_RECT, tg.ALLEY_H, tg.ALLEY_N, tg.FIELD)):
            continue
        if tg.khoang_cach_duong(tg.L_PTS, x, y) < tg.L_W / 2 + r + 2:
            continue
        if any(math.hypot(x - cx, y - cy) < r + max(w2, d2) / 2 + 2.2 for _, cx, cy, w2, d2, _h in tg.NHA_DS + them_ds):
            continue
        if any(math.hypot(x - a, y - b) < r + 2.6 for a, b in tg.CAY_VT):
            continue
        n += 1
        ten = "q%d" % n
        tg.nha(ten, x, y, w, d, h, rnd.choice(cols), roof=rnd.choice(mai), chan=True)
        them_ds.append((ten, x, y, w, d, h))
    # cửa cho nhà mới (đã được nha() ghi vào NHA_DS)
    cu = tg.NHA_DS[:]
    tg.NHA_DS[:] = [x for x in cu if x[0].startswith("q")]
    _cua_nha(random.Random(7))
    tg.NHA_DS[:] = cu


def _hoa_va_rao(chua, rnd):
    mau = [H("#F2557A"), H("#F7C52B"), H("#FFFFFF"), H("#C65BD9"), H("#F26B2B")]
    n = 0
    for k in range(1200):
        if n >= 150:
            break
        x = rnd.uniform(-66, 72)
        s = rnd.choice((-1, 1))
        y = tg.S_y(x) + s * rnd.uniform(tg.S_W / 2 + 2.4, tg.S_W / 2 + 4.4)
        if chua(x, y, 1.8) or any(tg.trong_rect(r, x, y, 1.0) for r in (tg.HQ_RECT, tg.ALLEY_H, tg.ALLEY_N)):
            continue
        if any(abs(x - cx) < w / 2 + 0.5 and abs(y - cy) < d / 2 + 0.5 for _, cx, cy, w, d, _h in tg.NHA_DS):
            continue
        n += 1
        vat("bui_la", "ico", (x, y, 0.28), (0.8, 0.8, 0.55), rgb=H("#2F8F25"), ntap="cay", kieu="co")
        c = rnd.choice(mau)
        for i in range(5):
            vat("hoa", "ico", (x + rnd.uniform(-.28, .28), y + rnd.uniform(-.28, .28), rnd.uniform(.48, .62)), (.15, .15, .13), rgb=c, ntap="cay")
    # hàng rào trắng dọc sân trụ sở và đường ven hồ
    def rao(x0, y0, x1, y1):
        L = math.hypot(x1 - x0, y1 - y0)
        m = int(L / 0.7)
        for i in range(m + 1):
            x, y = x0 + (x1 - x0) * i / max(m, 1), y0 + (y1 - y0) * i / max(m, 1)
            if not chua(x, y, 2.0):
                vat("rao_coc", "cube", (x, y, 0.45), (0.12, 0.12, 0.9), rgb=KHUNG, ntap="nha")
                if i < m:
                    x2, y2 = x0 + (x1 - x0) * (i + 1) / m, y0 + (y1 - y0) * (i + 1) / m
                    thanh("rao_ngang", (x, y, 0.65), (x2, y2, 0.65), 0.07, KHUNG, ntap="nha")
    rao(-44.5, -3.5, -44.5, -17.5)
    rao(-15.5, -3.5, -15.5, -17.5)
    for a, b in zip(tg.L_PTS, tg.L_PTS[1:]):
        if b[0] > -8:
            rao(max(a[0], -6.0), tg.L_y(max(a[0], -6.0)) + 3.6, b[0], b[1] + 3.6)


def _ruong(chua, rnd):
    """Ruộng lúa chia ô có bờ, ở hai đầu thị trấn, thay cho bãi cỏ trơn."""
    for (x0, y0) in ((-92, -58), (-92, -40), (-68, -58), (50, -52), (50, -34), (74, -52), (-10, -66), (14, -66), (-90, 34), (34, 40), (58, 40)):
        if any(chua(x0 + dx, y0 + dy, 6.0) for dx in (0, 10, 20) for dy in (0, 7, 14)):
            continue
        lua = rnd.choice([H("#B9C93A"), H("#6FC43A"), H("#D9C04A")])
        vat("ruong", "cube", (x0 + 10, y0 + 7, 0.02), (21, 14, 0.04), rgb=H("#7A6A3A"), ntap="dat", kieu="nhe")
        for i in range(14):
            vat("luong_lua", "cube", (x0 + 10, y0 + 0.9 + i * 0.95, 0.16), (19.6, 0.5, 0.28), rgb=lua, ntap="dat", kieu="co")


def _ben_thuyen(rnd):
    for k in range(7):
        x = 6 + k * 0.0
        vat("ben_van", "cube", (x, 66.4 + k * 1.1, 0.12), (2.6, 1.0, 0.12), rgb=H("#A9733F"), ntap="nha", kieu="go")
        if k % 2 == 0:
            for dx in (-1.2, 1.2):
                vat("ben_coc", "cyl", (x + dx, 66.4 + k * 1.1, 0.25), (0.2, 0.2, 0.8), rgb=H("#7A5230"), ntap="nha")
    for (x, y, g) in ((12, 74, 0.3), (-4, 79, -0.5), (30, 86, 1.1), (-24, 92, 0.2), (48, 78, -0.2)):
        mau = rnd.choice([H("#D93A2B"), H("#F4EFE4"), H("#2F80C2")])
        vat("thuyen", "cube", (x, y, 0.15), (3.4, 1.3, 0.45), (0, 0, g), mau, ntap="nha")
        vat("thuyen_trong", "cube", (x, y, 0.40), (2.7, 0.9, 0.08), (0, 0, g), H("#8A5A32"), ntap="nha")


def _may_troi(rnd):
    for k in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(180, 330)
        x, y, z = r * math.cos(a), r * math.sin(a), rnd.uniform(70, 130)
        for i in range(4):
            s = rnd.uniform(14, 26)
            vat("may_trang", "ico", (x + i * 10 - 15, y + rnd.uniform(-5, 5), z + rnd.uniform(-2, 3)), (s, s * 0.8, s * 0.45),
                rgb=(.97, .98, 1.0), ntap="dat", emit=0.35)


def _chau_cay(x, y, rnd):
    vat("chau", "cyl", (x, y, 0.28), (0.5, 0.5, 0.56), rgb=H("#B5603A"), ntap="phong")
    for i in range(6):
        vat("la_chau", "ico", (x + rnd.uniform(-.2, .2), y + rnd.uniform(-.2, .2), 0.75 + rnd.uniform(0, .45)), (.42, .42, .38),
            rgb=rnd.choice([H("#3AA619"), H("#237812")]), ntap="phong")


def _ban(x, y, rnd, ghe=True):
    vat("ban_them", "cube", (x, y, 0.76), (1.9, 0.95, 0.07), rgb=H("#A86832"), ntap="phong", kieu="go", chan=True)
    for sx in (-0.85, 0.85):
        for sy in (-0.38, 0.38):
            vat("ban_chan", "cube", (x + sx, y + sy, 0.37), (0.08, 0.08, 0.74), rgb=H("#6E401C"), ntap="phong")
    for i in range(3):
        vat("giay", "cube", (x - 0.55 + i * 0.5, y + rnd.uniform(-.15, .15), 0.80), (0.34, 0.26, 0.012), (0, 0, rnd.uniform(-.4, .4)),
            rgb=H("#F0E2B8"), ntap="phong")
    vat("cuon_ban", "cyl", (x + 0.1, y + 0.3, 0.85), (0.1, 0.1, 0.7), (0, math.pi / 2, 0.15), H("#E2CB8C"), ntap="phong")
    if ghe:
        for sy in (-0.85, 0.85):
            vat("ghe_mat", "cube", (x, y + sy, 0.45), (0.5, 0.5, 0.08), rgb=H("#8A5A32"), ntap="phong", kieu="go")
            vat("ghe_chan", "cube", (x, y + sy, 0.22), (0.4, 0.4, 0.42), rgb=H("#6E401C"), ntap="phong")
            vat("ghe_tua", "cube", (x, y + sy * 1.26, 0.75), (0.5, 0.07, 0.55), rgb=H("#8A5A32"), ntap="phong")


def _tham(x, y, w, d, ngoai, trong):
    vat("tham", "cube", (x, y, 0.012), (w, d, 0.008), rgb=ngoai, ntap="phong")
    vat("tham_trong", "cube", (x, y, 0.018), (w - 0.5, d - 0.5, 0.006), rgb=trong, ntap="phong")


def _gio_cuon(x, y, rnd):
    """Giỏ đựng các cuộn bản đồ dựng đứng."""
    vat("gio", "cyl", (x, y, 0.3), (0.62, 0.62, 0.6), rgb=H("#A9733F"), ntap="phong", kieu="go")
    for i in range(7):
        vat("cuon_gio", "cyl", (x + rnd.uniform(-.16, .16), y + rnd.uniform(-.16, .16), 0.78), (0.09, 0.09, rnd.uniform(0.6, 0.95)),
            (rnd.uniform(-.18, .18), rnd.uniform(-.18, .18), 0), rnd.choice([H("#E2CB8C"), H("#F0E2B8"), H("#C9A85E")]), ntap="phong")


def _phong_ban_do(rnd):
    cx, cy = tg.PHONG["T"]
    _tham(cx - 0.4, cy - 0.4, 5.4, 3.6, H("#9C2F24"), H("#C9533C"))
    _ban(cx - 1.2, cy - 3.2, rnd)
    _ban(cx - 4.9, cy + 2.4, rnd)
    for u, k in ((1.9, 0), (3.1, 1), (5.2, 2)):
        tg.tranh("T.bd_tuong%d" % k, (0, -1), cx, cy + 5.0, u, 2.0, 0.95, 0.7, kieu=k)
    tg.ke_sach("T.ks2", (0, -1), cx, cy + 5.0, -5.2, 0.23, 1.8, 2.3)
    tg.ke_sach("T.ks3", (0, 1), cx, cy - 5.0, -5.0, 0.23, 1.8, 2.3)
    for x, y in ((-6.4, 4.3), (6.4, 4.3), (6.4, -4.3), (-6.4, -4.3), (1.6, 4.4)):
        _chau_cay(cx + x, cy + y, rnd)
    _gio_cuon(cx - 3.4, cy + 4.3, rnd)
    _gio_cuon(cx + 0.7, cy - 4.3, rnd)


def _kho(rnd):
    cx, cy = tg.PHONG["K"]
    for k, y in enumerate((-2.4, 0.2, 2.8)):
        tg.ke_sach("K.day_t%d" % k, (1, 0), cx - 4.3, cy + y, 0.0, 0.0, 1.9, 2.4)
    for k, y in enumerate((0.9, 3.1)):
        tg.ke_sach("K.day_d%d" % k, (-1, 0), cx + 4.7, cy + y, 0.0, 0.0, 1.7, 2.4)
    for x, y, n in ((-2.8, -3.6, 3), (-3.6, -4.1, 2), (5.6, -2.0, 3), (4.8, -3.2, 2), (2.9, 4.2, 2), (-5.8, 4.2, 3)):
        for i in range(n):
            vat("hop_chong", "cube", (cx + x + rnd.uniform(-.08, .08), cy + y, 0.2 + i * 0.4), (0.72, 0.56, 0.38), (0, 0, rnd.uniform(-.25, .25)),
                rnd.choice([H("#C9A06A"), H("#B58B5A"), H("#D9B982")]), ntap="phong")
            vat("nhan_hop", "cube", (cx + x, cy + y - 0.3, 0.22 + i * 0.4), (0.24, 0.02, 0.12), rgb=KHUNG, ntap="phong")
    _gio_cuon(cx + 2.2, cy + 4.3, rnd)
    _gio_cuon(cx - 5.9, cy - 3.8, rnd)


def _phong_doi_chieu(rnd):
    cx, cy = tg.PHONG["B"]
    _tham(cx - 0.2, cy + 0.9, 5.2, 3.4, H("#244E78"), H("#3C73A8"))
    _ban(cx - 4.9, cy - 0.6, rnd)
    _ban(cx + 4.9, cy - 1.8, rnd)
    for k, y in enumerate((-3.2, 2.2)):
        tg.ke_sach("B.ks_t%d" % k, (1, 0), cx - 7.0, cy + y, 0.0, 0.23, 2.0, 2.3)
    for k, u in enumerate((-1.7, 4.7)):
        tg.tranh("B.bd%d" % k, (0, -1), cx, cy + 5.0, u, 2.1, 1.1, 0.8, kieu=k)
    for x, y in ((-6.3, 4.3), (6.3, 4.3), (6.3, -4.3), (-6.3, -4.3)):
        _chau_cay(cx + x, cy + y, rnd)
    _gio_cuon(cx + 3.4, cy + 3.9, rnd)
    _gio_cuon(cx - 2.2, cy + 4.3, rnd)


def _cay(x, y, rnd, cao=None):
    """Cây tán khối (lay theo gió như cây có sẵn)."""
    hh = cao or rnd.uniform(2.0, 3.2)
    vat("th_m", "cyl", (x, y, hh / 2), (0.36, 0.36, hh), rgb=(.40, .28, .18), ntap="cay", kieu="go")
    s = rnd.uniform(2.4, 3.6)
    tg.CAY.append(vat("tan_m", "ico", (x, y, hh + 1.1), (s, s, s * 0.9),
                      rgb=rnd.choice([(.2, .5, .22), (.28, .55, .25), (.18, .45, .2), (.42, .62, .2)]), ntap="cay", kieu="co"))
    nen.dang_chan((x, y, hh + 0.8), (2.2, 2.2, 3.4))


def _dua(x, y, rnd):
    hh = rnd.uniform(5.0, 7.0)
    vat("dua_m", "cyl", (x, y, hh / 2), (0.32, 0.32, hh), rgb=(.52, .40, .27), ntap="cay", kieu="go")
    for k in range(7):
        a = k * 2 * math.pi / 7
        tg.LA_DUA.append(vat("la_m", "cube", (x + math.cos(a) * 1.05, y + math.sin(a) * 1.05, hh - 0.12), (2.3, 0.55, 0.08), (0.0, 0.28, a),
                             rnd.choice([H("#3AA619"), H("#2C8F17")]), ntap="cay"))
    for i in range(3):
        vat("qua_dua", "ico", (x + 0.22 * math.cos(i * 2.1), y + 0.22 * math.sin(i * 2.1), hh - 0.35), (.34, .34, .34), rgb=H("#7A9A2A"), ntap="cay")


def _mat_tien_tru_so(rnd):
    """Trụ sở: cửa sổ, cột hiên, gờ mái, bậc thềm, bồn hoa, bảng tin, giá dựng xe."""
    y = -19.0
    for x in (-36.4, -33.6, -26.4, -23.6):
        for z in (1.7, 3.5):
            vat("ts_so_k", "cube", (x, y + 0.02, z), (1.5, 0.05, 1.15), rgb=KHUNG, ntap="nha")
            vat("ts_so_g", "cube", (x, y + 0.05, z), (1.3, 0.04, 0.95), rgb=KINH, ntap="nha", rough=0.25)
            vat("ts_so_d", "cube", (x, y + 0.08, z), (0.07, 0.03, 0.95), rgb=KHUNG, ntap="nha")
    for x in (-37.9, -35.0, -25.0, -22.1):        # chừa trống trước biển hiệu
        vat("ts_cot", "cube", (x, y + 0.16, 3.0), (0.38, 0.32, 6.0), rgb=H("#F4EFE4"), ntap="nha")
    vat("ts_go", "cube", (-30, y + 0.2, 5.75), (16.6, 0.45, 0.28), rgb=H("#F4EFE4"), ntap="nha")
    vat("ts_chan", "cube", (-30, y + 0.1, 0.22), (16.2, 0.2, 0.44), rgb=H("#8F877A"), ntap="nha")
    for i in range(2):
        vat("ts_bac", "cube", (-30, y + 0.35 + i * 0.3, 0.07 - i * 0.03), (4.2, 0.34, 0.14 - i * 0.06), rgb=H("#CFC6B4"), ntap="nha")
    for x in (-37.0, -35.5, -34.0, -26.0, -24.5, -23.0):
        vat("ts_bon", "cube", (x, y + 0.75, 0.22), (1.2, 0.55, 0.44), rgb=H("#B5603A"), ntap="nha")
        for i in range(7):
            vat("ts_hoa", "ico", (x + rnd.uniform(-.45, .45), y + 0.75 + rnd.uniform(-.15, .15), 0.52), (.22, .22, .2),
                rgb=rnd.choice([H("#F2557A"), H("#F7C52B"), H("#3AA619"), H("#3AA619")]), ntap="nha")
    vat("ts_bangtin_cot", "cube", (-41.2, -15.0, 0.8), (0.12, 0.12, 1.6), rgb=H("#6E401C"), ntap="nha")
    vat("ts_bangtin", "cube", (-41.2, -14.95, 1.75), (1.9, 0.1, 1.15), rgb=H("#8A5A32"), ntap="nha", kieu="go")
    for i in range(5):
        vat("ts_to", "cube", (-41.9 + i * 0.36, -14.87, 1.75 + (i % 2) * 0.2 - 0.1), (0.3, 0.02, 0.4), rgb=KHUNG, ntap="nha")
    for x in (-42.8, -17.2):
        _cay(x, -19.5, rnd, 2.8)
        _cay(x, -24.5, rnd, 2.4)


def _ven_ho(chua, rnd):
    """Bờ hồ: dải cát, dừa, ghế đá, lau sậy."""
    vat("bo_cat", "cube", (-70, 65.0, 0.015), (110, 2.6, 0.03), rgb=H("#E8CF8E"), ntap="dat", kieu="nhe")
    vat("bo_cat", "cube", (44, 65.0, 0.015), (100, 2.6, 0.03), rgb=H("#E8CF8E"), ntap="dat", kieu="nhe")
    x = -90.0
    while x < 94:
        y = rnd.uniform(59.5, 63.0)
        if not (tg.FIELD[0] - 3 < x < tg.FIELD[2] + 3) and not chua(x, y, 4.5):
            _dua(x, y, rnd)
        x += rnd.uniform(5.5, 9.0)
    for x in range(-4, 66, 9):
        y = tg.L_y(x) + 5.4
        if chua(x, y, 3.5):
            continue
        vat("ghe_da_mat", "cube", (x, y, 0.46), (1.8, 0.5, 0.1), rgb=H("#B9B1A2"), ntap="nha")
        vat("ghe_da_tua", "cube", (x, y + 0.27, 0.78), (1.8, 0.1, 0.5), rgb=H("#B9B1A2"), ntap="nha")
        for dx in (-0.7, 0.7):
            vat("ghe_da_chan", "cube", (x + dx, y, 0.21), (0.14, 0.42, 0.42), rgb=H("#8F877A"), ntap="nha")
    for k in range(220):
        x = rnd.uniform(-90, 90)
        if tg.FIELD[0] - 1 < x < tg.FIELD[2] + 1:
            continue
        y = rnd.uniform(65.8, 66.9)
        hh = rnd.uniform(0.5, 1.2)
        vat("lau", "pyr", (x, y, hh / 2), (0.1, 0.1, hh), (rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0), H("#7FA03A"), ntap="cay")


def _cay_xanh(chua, rnd):
    """Thêm cây, khóm bụi ở khoảng trống giữa phố và đường ven hồ."""
    n = 0
    dat = list(tg.CAY_VT)
    for k in range(1500):
        if n >= 70:
            break
        x, y = rnd.uniform(-80, 84), rnd.uniform(14, 57)
        if tg.trong_rect(tg.FIELD, x, y, 4.0) or chua(x, y, 5.0):
            continue
        if tg.khoang_cach_duong(tg.S_PTS, x, y) < tg.S_W / 2 + 5 or tg.khoang_cach_duong(tg.L_PTS, x, y) < tg.L_W / 2 + 5:
            continue
        if any(math.hypot(x - a, y - b) < 4.2 for a, b in dat):
            continue
        if any(abs(x - cx) < w / 2 + 2.2 and abs(y - cy) < d / 2 + 2.2 for _, cx, cy, w, d, _h in tg.NHA_DS):
            continue
        if x > 28 and y > 36:      # chừa ruộng
            continue
        dat.append((x, y))
        n += 1
        if rnd.random() < 0.25:
            _dua(x, y, rnd)
        else:
            _cay(x, y, rnd)
        for i in range(2):
            vat("bui_goc", "ico", (x + rnd.uniform(-1.6, 1.6), y + rnd.uniform(-1.6, 1.6), 0.2), (0.7, 0.7, 0.45), rgb=H("#2F8F25"), ntap="cay", kieu="co")


def _ria_bai_co(chua, rnd):
    """Rìa bãi cỏ hoang: đá tảng, cây khô, cọc rào xiêu: cho thấy chỗ này bị bỏ quên."""
    for k in range(60):
        x = rnd.choice((rnd.uniform(-49, -44), rnd.uniform(-16, -11), rnd.uniform(-46, -14)))
        y = rnd.uniform(56, 63) if -44 < x < -16 else rnd.uniform(38, 63)
        if chua(x, y, 3.0):
            continue
        s = rnd.uniform(0.3, 0.9)
        vat("da_tang", "ico", (x, y, s * 0.25), (s, s * 0.9, s * 0.65), (0, 0, rnd.uniform(0, 3)), H("#9A958A"), ntap="nha", kieu="nhe")
    for (x, y) in ((-47.5, 58.0), (-12.5, 55.0), (-44.0, 63.0)):
        if chua(x, y, 3.0):
            continue
        thanh("cay_kho", (x, y, 0), (x + 0.2, y, 3.2), 0.26, H("#7A6248"), ntap="cay")
        thanh("canh_kho", (x + 0.12, y, 2.0), (x + 1.2, y + 0.2, 3.1), 0.12, H("#7A6248"), ntap="cay")
        thanh("canh_kho", (x + 0.16, y, 2.5), (x - 0.8, y - 0.2, 3.5), 0.1, H("#7A6248"), ntap="cay")
    for i in range(15):
        x = -47.0 + i * 2.5
        if chua(x, 36.6, 2.5):
            continue
        thanh("coc_xieu", (x, 36.7, 0), (x + rnd.uniform(-.25, .25), 36.7 + rnd.uniform(-.2, .2), rnd.uniform(.55, .9)), 0.12, H("#8A6A48"), ntap="nha")
