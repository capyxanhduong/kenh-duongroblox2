"""Thế giới khối thô: thị trấn ven hồ, ngõ, trụ sở, hồ chứa nước, bãi cỏ và ba phòng trong nhà.
Bố cục (mét): phố chính chạy gần trục X (y ~ 0..8), hồ ở y >= 66, đường ven hồ y ~ 26..34, bãi cỏ + trạm bơm quanh (-30, 40..66).
Ba phòng trong nhà đặt xa ở x = 200: trụ sở y=0, kho y=40, bàn đối chiếu y=80.
"""
import math
import os
import random

from mathutils import Vector

import nen
from nen import vat, thanh, chu, khop, tap

# --- đường
S_PTS = [(-70, 0), (-40, 3), (-10, 8), (15, 6), (45, 0), (75, -5)]   # phố chính
L_PTS = [(-60, 30), (-30, 34), (0, 33), (30, 30), (60, 26)]          # đường ven hồ
S_W, L_W = 8.0, 5.0
HQ_RECT = (-46, -32, -14, 0)
ALLEY_H = (19, -42, 41, -3)
ALLEY_N = (-16, -33, -1, -3)
FIELD = (-50, 34, -10, 70)

def hx(s):
    """Mã Hex '#RRGGBB' -> (r, g, b) 0..1 (bảng màu chuẩn trong prompt/anh-sang.md)."""
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


NHA_DS = []          # (tên, cx, cy, rộng, sâu, cao) mọi nhà dựng bằng nha(), để gắn cửa
CAY_VT = []          # vị trí cây
NHA_CU = []          # [(obj, trễ 0..1)]
CO = []              # lá cỏ (ẩn trong cảnh minh họa), mỗi lá là một vật; CO_PIV là gốc bụi để lay
CO_PIV = []          # gốc từng bụi cỏ (khớp rỗng) để lay cả bụi
DONG_HO = []         # kim giây đồng hồ treo tường: gốc quay quanh trục Y
LUONG = {}           # quầy phát lương (C09)
AO = []              # vật chỉ có trong cảnh minh họa (con đường cũ)
CUON = {}            # cuộn giấy trong kho
GIAY = {}            # đạo cụ khác cần động
CAY = []             # tán cây (lay theo gió)
LA_DUA = []          # lá dừa (lay theo gió)
CO_CUNG = []         # cờ: (gốc quay, pha)
QUAT = []            # cánh quạt, chong chóng: (gốc quay, tốc độ rad/s)
DEN = {}             # đèn từng phòng
PHONG = {"T": (200, 0), "K": (200, 40), "B": (200, 80)}


def noi_suy(pts, x):
    pts = sorted(pts)
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def S_y(x):
    return noi_suy(S_PTS, x)


def L_y(x):
    return noi_suy(L_PTS, x)


def duong(ten, pts, w, rgb, z=0.03, ntap=None, vien=None, kieu=None):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = Vector((b[0] - a[0], b[1] - a[1], 0))
        ang = math.atan2(d.y, d.x)
        m = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z))
        vat("%s%d" % (ten, i), "cube", tuple(m), (d.length, w, 0.06), (0, 0, ang), rgb, ntap=ntap, kieu=kieu)
        if vien:
            n = Vector((-math.sin(ang), math.cos(ang), 0))
            for sg in (-1, 1):
                q = m + n * sg * (w / 2 + 0.2)
                vat("%sv%d" % (ten, i), "cube", (q.x, q.y, 0.07), (d.length, 0.4, 0.14), (0, 0, ang), vien, ntap=ntap, kieu="nhe")
    for i, p in enumerate(pts[1:-1]):
        vat("%sn%d" % (ten, i), "cyl", (p[0], p[1], z), (w, w, 0.06), rgb=rgb, ntap=ntap, kieu=kieu)


def khoang_cach_duong(pts, x, y):
    best = 1e9
    for a, b in zip(pts, pts[1:]):
        ax, ay, bx, by = a[0], a[1], b[0], b[1]
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - (ax + t * dx), y - (ay + t * dy)))
    return best


def trong_rect(r, x, y, le=0.0):
    return r[0] - le <= x <= r[2] + le and r[1] - le <= y <= r[3] + le


def nha(ten, cx, cy, w, d, h, rgb, roof=(.55, .2, .15), rot=0.0, ntap="nha", chan=True, mai=True):
    """Nhà khối: thân + mái chóp + cửa. Trả danh sách vật."""
    out = [vat(ten + ".than", "cube", (cx, cy, h / 2), (w, d, h), (0, 0, rot), rgb, ntap=ntap, rough=0.9, kieu="tuong")]
    if mai:
        out.append(vat(ten + ".mai", "pyr", (cx, cy, h + 0.9), (w * 1.12, d * 1.12, 1.8), (0, 0, rot), roof, ntap=ntap, kieu="ngoi"))
    if chan:
        nen.dang_chan((cx, cy, h / 2), (w, d, h + (1.8 if mai else 0)), (0, 0, rot))
    NHA_DS.append((ten, cx, cy, w, d, h))
    return out


def xay(chua, ngau_nhien=7):
    rnd = random.Random(ngau_nhien)
    for t in ("dat", "nha", "cay", "co", "ao", "phong", "nha_cu"):
        tap(t)
    # -------- đất, hồ, đồi
    vat("dat", "cube", (0, -167, -0.5), (900, 466, 1), rgb=hx("#3AA619"), ntap="dat", kieu="co")
    vat("ho", "cube", (0, 283, -0.58), (900, 434, 1), rgb=(.16, .42, .62), ntap="dat", rough=0.85)
    for i in range(30):
        a = i * 2 * math.pi / 30
        r = rnd.uniform(300, 360)
        x, y = r * math.cos(a), r * math.sin(a) * 0.9 + 60
        if y > 70 and abs(x) < 250:
            y = 330 + rnd.uniform(0, 30)
        vat("doi%d" % i, "cone", (x, y, 20), (rnd.uniform(90, 160), rnd.uniform(90, 160), rnd.uniform(40, 80)), rgb=(.30, .46, .30), ntap="dat", kieu="co")
    # -------- đường
    duong("phoS", S_PTS, S_W, hx("#525B66"), ntap="dat", vien=hx("#D9D2C0"), kieu="nhua")
    duong("duongL", L_PTS, L_W, hx("#5A636E"), ntap="dat", kieu="nhua")
    duong("ngoH", [(30, -3), (30, -31)], 3.2, hx("#D9A76A"), ntap="dat", kieu="gach")
    duong("ngoN", [(-8, -3), (-8, -29)], 3.0, hx("#D9A76A"), ntap="dat", kieu="gach")
    vat("san_ts", "cube", (-30, -9.5, 0.02), (28, 14, 0.05), rgb=hx("#E8C170"), ntap="dat", kieu="gach")
    for i in range(-6, 7):       # mạch gạch sân trụ sở
        vat("san_m", "cube", (-30 + i * 2.0, -9.5, 0.05), (0.06, 14, 0.01), rgb=hx("#C9954F"), ntap="dat")
    for j in range(-3, 4):
        vat("san_m2", "cube", (-30, -9.5 + j * 2.0, 0.05), (28, 0.06, 0.01), rgb=hx("#C9954F"), ntap="dat")
    # -------- trụ sở (ngoài)
    nha("ts", -30, -23.5, 16, 9, 6.0, (.86, .80, .62), roof=(.70, .25, .15), mai=False)
    vat("ts.mai", "cube", (-30, -23.5, 6.15), (17, 10, 0.3), rgb=(.65, .22, .15), ntap="nha", kieu="ngoi")
    vat("ts.cua_trong", "cube", (-30, -18.98, 1.3), (2.4, 0.04, 2.6), rgb=(.04, .03, .03), ntap="nha")     # ô cửa tối phía sau
    bl = khop("ts.cua_banle", None, (-31.2, -18.9, 0.0))                                                    # bản lề ở mép tây
    GIAY["cua"] = bl
    vat("ts.cua", "cube", (1.2, 0.0, 1.3), (2.4, 0.12, 2.6), rgb=(.35, .2, .12), cha=bl, ntap="nha")
    vat("ts.bang", "cube", (-30, -18.9, 4.7), (8.4, 0.12, 1.3), rgb=(.95, .92, .85), ntap="nha")
    chu("ĐỘI GHI NHỚ ĐƯỜNG", (-30, -18.82, 4.7), (math.pi / 2, 0, math.pi), 0.62, (.7, .08, .05), ntap="nha")
    for i in range(3):
        vat("ts.cs%d" % i, "cube", (-35 + i * 5, -18.95, 3.0), (1.5, 0.1, 1.5), rgb=(.3, .45, .6), ntap="nha") if i != 1 else None
    # -------- ngõ H (hẻm cũ) và nhà gỗ cũ
    cols = [(.78, .62, .38), (.62, .72, .78), (.82, .78, .58), (.72, .55, .45), (.65, .75, .60), (.85, .70, .55)]
    for k, y in enumerate((-9, -17, -25)):
        nha("hT%d" % k, 24.4, y, 8, 8, 4.0, cols[k], rot=0.0)
        nha("hP%d" % k, 35.6, y, 8, 8, 4.0, cols[k + 3], rot=0.0)
    ox, oy = 30.0, -34.0
    gx = (.50, .36, .22)
    parts = [("san", "cube", (ox, oy, 0.15), (8, 6, 0.3), gx),
             ("tN", "cube", (ox, oy - 3 + 0.1, 1.8), (8, 0.2, 3.0), gx), ("tS", "cube", (ox, oy + 3 - 0.1, 1.8), (8, 0.2, 3.0), gx),
             ("tD", "cube", (ox - 4 + 0.1, oy, 1.8), (0.2, 6, 3.0), gx), ("tT", "cube", (ox + 4 - 0.1, oy, 1.8), (0.2, 6, 3.0), gx),
             ("cot1", "cube", (ox - 3.8, oy + 2.8, 1.8), (0.3, 0.3, 3.4), (.35, .24, .14)), ("cot2", "cube", (ox + 3.8, oy + 2.8, 1.8), (0.3, 0.3, 3.4), (.35, .24, .14)),
             ("cua", "cube", (ox, oy + 3.02, 1.2), (1.4, 0.08, 2.3), (.25, .15, .1)), ("so1", "cube", (ox - 2.4, oy + 3.02, 1.8), (1.0, 0.08, 0.9), (.2, .3, .35)),
             ("so2", "cube", (ox + 2.4, oy + 3.02, 1.8), (1.0, 0.08, 0.9), (.2, .3, .35)),
             ("non", "cone", (ox + 1.0, oy + 3.12, 2.4), (0.6, 0.6, 0.25), (.7, .6, .35))]
    for i, (n, k, p, s, c) in enumerate(parts):
        NHA_CU.append((vat("nc_" + n, k, p, s, rgb=c, ntap="nha_cu"), (i * 0.37 % 1.0)))
    NHA_CU.append((vat("nc_mai", "pyr", (ox, oy, 3.9), (9.0, 7.0, 1.8), rgb=(.40, .26, .18), ntap="nha_cu"), 0.9))
    nen.dang_chan((ox, oy, 2.0), (8, 6, 4))
    # -------- ngõ N (ngõ cụt)
    for k, y in enumerate((-8, -16, -24)):
        nha("nT%d" % k, -11.75, y, 4.5, 8, 4.0, cols[(k + 1) % 6])
        nha("nP%d" % k, -4.25, y, 4.5, 8, 4.0, cols[(k + 4) % 6])
    vat("nN.cuoi", "cube", (-8, -30, 2.2), (14, 1.0, 4.4), rgb=(.6, .55, .5), ntap="nha")
    nen.dang_chan((-8, -30, 2.2), (14, 1.0, 4.4))
    vat("nN.bien", "cube", (-9.43, -17, 2.4), (0.08, 1.7, 0.55), rgb=(.1, .35, .55), ntap="nha")
    chu("NGÕ 7", (-9.37, -17, 2.4), (math.pi / 2, 0, math.pi / 2), 0.28, (.98, .98, .98), ntap="nha")
    # -------- cột tên đường ở miệng hẻm H
    vat("cot", "cyl", (27.7, -2.2, 1.6), (0.14, 0.14, 3.2), rgb=(.3, .3, .3), ntap="nha")
    nen.dang_chan((27.7, -2.2, 1.6), (0.14, 0.14, 3.2))
    vat("cot.bang", "cube", (27.7, -2.16, 2.8), (1.5, 0.06, 0.45), rgb=(.1, .35, .6), ntap="nha")
    chu("ĐƯỜNG BẾN HỒ", (27.7, -2.11, 2.8), (math.pi / 2, 0, math.pi), 0.17, (.98, .98, .98), ntap="nha")
    # -------- nhà dọc phố chính
    nha_ds = []
    cx = []
    for sg in (-1, 1):
        s = rnd.uniform(0, 6)
        while s < 140:
            x = -70 + s
            yc = S_y(x)
            d = rnd.uniform(5, 7)
            w = rnd.uniform(5, 7.5)
            h = rnd.uniform(3.2, 4.4)
            off = S_W / 2 + rnd.uniform(2.5, 3.3) + d / 2
            px, py = x, yc + sg * off
            ok = not chua(px, py, 3.5 + w / 2)
            for r in (HQ_RECT, ALLEY_H, ALLEY_N):
                if trong_rect(r, px, py, 4.0):
                    ok = False
            if abs(py - yc) < S_W / 2 + 3.0:
                ok = False
            for (qx, qy) in cx:
                if math.hypot(px - qx, py - qy) < 6.2:
                    ok = False
            if ok:
                cx.append((px, py))
                nha("p%d_%d" % (sg, int(s)), px, py, w, d, h, rnd.choice(cols), roof=rnd.choice([(.62, .22, .15), (.35, .30, .28), (.45, .20, .12)]))
            s += rnd.uniform(6.3, 7.4)
    # -------- cây
    tr = []
    tries = 0
    while len(tr) < 110 and tries < 3000:
        tries += 1
        x, y = rnd.uniform(-95, 95), rnd.uniform(-60, 75)
        if y > 62 or chua(x, y, 3.5):
            continue
        if khoang_cach_duong(S_PTS, x, y) < S_W / 2 + 3 or khoang_cach_duong(L_PTS, x, y) < L_W / 2 + 3:
            continue
        if any(trong_rect(r, x, y, 3.0) for r in (HQ_RECT, ALLEY_H, ALLEY_N, FIELD)):
            continue
        if any(math.hypot(x - a, y - b) < 3.2 for a, b in cx + tr):
            continue
        tr.append((x, y))
        CAY_VT.append((x, y))
        if rnd.random() < 0.3:   # dừa
            hh = rnd.uniform(6, 8)
            vat("dua", "cyl", (x, y, hh / 2), (0.35, 0.35, hh), rgb=(.45, .35, .25), ntap="cay", kieu="go")
            for k in range(5):
                a = k * 2 * math.pi / 5
                LA_DUA.append(vat("la", "cube", (x + math.cos(a) * 1.0, y + math.sin(a) * 1.0, hh), (2.2, 0.3, 0.1), (0.3, 0, a), (.2, .5, .2), ntap="cay"))
        else:
            hh = rnd.uniform(2.2, 3.2)
            vat("th", "cyl", (x, y, hh / 2), (0.4, 0.4, hh), rgb=(.40, .28, .18), ntap="cay", kieu="go")
            CAY.append(vat("tan", "ico", (x, y, hh + 1.2), (rnd.uniform(2.8, 3.8),) * 2 + (rnd.uniform(2.6, 3.4),), rgb=rnd.choice([(.2, .5, .22), (.28, .55, .25), (.18, .45, .2)]), ntap="cay", kieu="co"))
            nen.dang_chan((x, y, hh + 0.8), (2.4, 2.4, 3.6))
    # -------- trạm bơm, bãi cỏ, con đường cũ (chỉ hiện ở cảnh minh họa)
    vat("tb", "cube", (-34.5, 41, 2.0), (5, 5, 4.0), rgb=(.55, .62, .70), ntap="nha")
    vat("tb.mai", "cube", (-34.5, 41, 4.15), (5.6, 5.6, 0.3), rgb=(.3, .3, .35), ntap="nha")
    vat("tb.cua", "cube", (-31.95, 41, 1.2), (0.1, 1.4, 2.3), rgb=(.2, .2, .25), ntap="nha")
    vat("tb.ong", "cyl", (-36.0, 39.3, 2.8), (0.9, 0.9, 5.6), rgb=(.45, .5, .55), ntap="nha")
    _quat(-36.0, 39.3, 6.1, 5.0)
    _quat(-38.0, -23.5, 7.0, 2.2, 0.8)
    for (fx, fy) in ((-44.5, -12.0), (-15.5, -12.0), (-38.5, 44.0)):
        _co(fx, fy)
    chu("TRẠM BƠM", (-34.5, 38.45, 3.2), (math.pi / 2, 0, 0), 0.45, (.95, .95, .95), ntap="nha")
    nen.dang_chan((-34.5, 41, 2.0), (5, 5, 4))
    xanh = [hx("#3AA619"), hx("#237812"), hx("#4DB82A"), hx("#2C8F17")]
    for i in range(650):          # bụi cỏ tự nhiên: mỗi bụi 5-8 lá mảnh xoè ra, cao thấp khác nhau
        x, y = rnd.uniform(-46, -14), rnd.uniform(37.5, 66)
        if -37.2 < x < -31.8 and 38.2 < y < 43.8:
            continue
        piv = khop("co_bui", None, (x, y, 0.0))
        CO_PIV.append(piv)
        mau = rnd.choice(xanh)
        n = rnd.randint(5, 8)
        cao = rnd.uniform(0.55, 1.05)
        for k in range(n):
            a = k * 2 * math.pi / n + rnd.uniform(-.4, .4)
            hh = cao * rnd.uniform(0.6, 1.1)
            lean = rnd.uniform(0.12, 0.42)
            r = rnd.uniform(0.03, 0.11)
            b = vat("co", "pyr", (math.cos(a) * r, math.sin(a) * r, hh * 0.5), (0.07, 0.035, hh),
                    (-lean * math.sin(a), lean * math.cos(a), a), rgb=mau if rnd.random() < 0.7 else rnd.choice(xanh), cha=piv, ntap="co")
            b["_gx"], b["_gy"] = x, y
            CO.append(b)
    CO.append(vat("bai_co", "cube", (-30, 52, 0.02), (32, 30, 0.04), rgb=hx("#2F9418"), ntap="co"))
    CO[-1]["_gx"], CO[-1]["_gy"] = -1e4, -1e4
    AO.append(vat("R.duong", "cube", (-30, 53, 0.05), (4, 26, 0.08), rgb=(.25, .25, .27), ntap="ao", kieu="nhua"))
    for k in range(10):
        AO.append(vat("R.vach%d" % k, "cube", (-30, 41.5 + k * 2.5, 0.065), (0.14, 1.2, 0.02), rgb=(.95, .95, .9), ntap="ao"))
    AO.append(vat("R.cot", "cube", (-27.2, 42.0, 0.9), (0.12, 0.12, 1.8), rgb=(.3, .3, .3), ntap="ao"))
    AO.append(vat("R.bang", "cube", (-27.2, 41.9, 1.9), (1.7, 0.06, 0.4), rgb=(.1, .35, .6), ntap="ao"))
    AO.append(chu("ĐƯỜNG DẪN HỒ", (-27.2, 41.85, 1.9), (math.pi / 2, 0, 0), 0.18, (.98, .98, .98), ntap="ao"))
    AO.append(chu("4 m", (-30, 47, 2.6), (math.pi / 2, 0, 0), 0.7, (1, .85, .1), ntap="ao"))
    AO.append(vat("R.m1", "cube", (-32.1, 47, 2.0), (0.06, 0.06, 1.6), rgb=(1, .85, .1), ntap="ao"))
    AO.append(vat("R.m2", "cube", (-27.9, 47, 2.0), (0.06, 0.06, 1.6), rgb=(1, .85, .1), ntap="ao"))
    AO.append(vat("R.m3", "cube", (-30, 47, 1.25), (4.2, 0.06, 0.06), rgb=(1, .85, .1), ntap="ao"))
    GIAY["R"] = AO[0]
    GIAY["vach"] = AO[1:11]
    GIAY["m"] = AO[-4:]
    # -------- phòng trong nhà
    _phong_T()
    _phong_K()
    _phong_B()
    _phong_ban_luong()
    _dung_cu_dong()
    if os.environ.get("BAN_DEP") == "1":
        import chi_tiet
        chi_tiet.them(chua)
        import lam_dep
        lam_dep.them(chua)
    return {"cx": cx, "tr": tr}


def _phong(ten, cx, cy, w, d, h, tuong, san, den, nang, den_mau=(1.0, 0.88, 0.7), kieu_san="go"):
    """Phòng kín: sàn gỗ hoặc gạch (nâng 4 mm trên mặt đất để không lộ màu cỏ), trần, bốn tường, đèn trần AREA có tấm phát sáng,
    đèn bàn hoặc đèn phụ thêm ở từng phòng. Mọi đèn phụ tắt bóng đổ."""
    vat(ten + ".san", "cube", (cx, cy, -0.046), (w + 1, d + 1, 0.1), rgb=san, ntap="phong", kieu=("go" if kieu_san == "go" else "gach"))
    if kieu_san == "go":            # ván gỗ dọc theo trục X, xen hai sắc
        for k in range(int((d + 1) / 0.5)):
            if k % 2:
                vat(ten + ".van", "cube", (cx, cy - d / 2 + 0.25 + k * 0.5, 0.0045), (w + 1, 0.5, 0.002),
                    rgb=(san[0] * 0.88, san[1] * 0.88, san[2] * 0.88), ntap="phong")
        for k in range(1, int((d + 1) / 0.5)):
            vat(ten + ".kh", "cube", (cx, cy - d / 2 - 0.5 + k * 0.5 + 0.25 - 0.25, 0.0055), (w + 1, 0.012, 0.002), rgb=(san[0] * 0.55, san[1] * 0.55, san[2] * 0.55), ntap="phong")
    else:                           # gạch vuông 1 m, mạch xám
        for k in range(int(w) + 2):
            vat(ten + ".mx", "cube", (cx - w / 2 + k, cy, 0.0055), (0.035, d + 1, 0.002), rgb=(san[0] * 0.55, san[1] * 0.55, san[2] * 0.55), ntap="phong")
        for k in range(int(d) + 2):
            vat(ten + ".my", "cube", (cx, cy - d / 2 + k, 0.0055), (w + 1, 0.035, 0.002), rgb=(san[0] * 0.55, san[1] * 0.55, san[2] * 0.55), ntap="phong")
    vat(ten + ".tran", "cube", (cx, cy, h + 0.15), (w + 1, d + 1, 0.3), rgb=(.92, .92, .92), ntap="phong")
    for nm, loc, sc in (("N", (cx, cy + d / 2 + 0.15, h / 2), (w + 1, 0.3, h)), ("S", (cx, cy - d / 2 - 0.15, h / 2), (w + 1, 0.3, h)),
                        ("T", (cx - w / 2 - 0.15, cy, h / 2), (0.3, d, h)), ("D", (cx + w / 2 + 0.15, cy, h / 2), (0.3, d, h))):
        vat(ten + ".t" + nm, "cube", loc, sc, rgb=tuong, ntap="phong", chan=True, kieu="tuong")
    cl = (tuong[0] * 0.62, tuong[1] * 0.62, tuong[2] * 0.62)        # chân tường
    vat(ten + ".cN", "cube", (cx, cy + d / 2 - 0.02, 0.09), (w, 0.04, 0.18), rgb=cl, ntap="phong")
    vat(ten + ".cS", "cube", (cx, cy - d / 2 + 0.02, 0.09), (w, 0.04, 0.18), rgb=cl, ntap="phong")
    vat(ten + ".cT", "cube", (cx - w / 2 + 0.02, cy, 0.09), (0.04, d, 0.18), rgb=cl, ntap="phong")
    vat(ten + ".cD", "cube", (cx + w / 2 - 0.02, cy, 0.09), (0.04, d, 0.18), rgb=cl, ntap="phong")
    import bpy
    for dx in (-2.4, 2.4):            # hai tấm đèn trần phát sáng
        vat(ten + ".tam_den", "cube", (cx + dx, cy, h - 0.01), (1.5, 0.8, 0.03), rgb=(den_mau[0], den_mau[1], den_mau[2]), ntap="phong", emit=0.9)
    L = bpy.data.lights.new(ten + "_den", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = 5.0, 1.6
    L.energy = den
    L.color = den_mau
    o = bpy.data.objects.new(ten + "_den", L)
    nen.SC.collection.objects.link(o)
    o.location = (cx, cy, h - 0.05)
    DEN[ten] = o
    if nang:      # ô cửa sổ bắc: ánh sáng ngày xiên vào để có độ khối, không để góc phòng đen
        S = bpy.data.lights.new(ten + "_nang", "SPOT")
        S.energy = nang
        S.color = (1.0, 0.92, 0.75)
        S.spot_size = 0.7
        S.spot_blend = 0.4
        S.use_shadow = False
        so = bpy.data.objects.new(ten + "_nang", S)
        nen.SC.collection.objects.link(so)
        so.location = (cx - 6.5, cy - 2, h - 0.3)
        so.rotation_euler = (math.radians(55), 0, math.radians(-70))


def _tuong_vt(f, cx, cy, u, v):
    """Điểm trên mặt phẳng sàn: (cx,cy) + lat*u + f*v, với lat vuông góc f."""
    lat = (-f[1], f[0])
    return (cx + lat[0] * u + f[0] * v, cy + lat[1] * u + f[1] * v)


def _vat_tuong(ten, f, cx, cy, u, v, z, w, d, hh, rgb, **kw):
    """Hộp đặt sát tường: f là hướng mặt trước (ra khỏi tường), u ngang tường, v lùi ra khỏi tường; w ngang, d sâu, hh cao."""
    x, y = _tuong_vt(f, cx, cy, u, v)
    sx, sy = (d, w) if abs(f[0]) > 0.5 else (w, d)
    return vat(ten, "cube", (x, y, z), (sx, sy, hh), rgb=rgb, ntap="phong", **kw)


def ke_sach(ten, f, cx, cy, u, v, w=1.6, hh=2.2, d=0.45, go=(.42, .30, .20), chan=True):
    """Giá sách có 4 tầng và sách nhiều màu."""
    rnd = random.Random(int(abs(cx) + abs(cy) * 3 + u * 7))
    _vat_tuong(ten + ".lung", f, cx, cy, u, v - d / 2 + 0.02, hh / 2, w, 0.04, hh, go, kieu="go")
    for s in (-1, 1):
        _vat_tuong(ten + ".h", f, cx, cy, u + s * (w / 2 - 0.02), v, hh / 2, 0.04, d, hh, go, kieu="go")
    for k in range(5):
        _vat_tuong(ten + ".tang", f, cx, cy, u, v, 0.05 + k * (hh - 0.05) / 4, w, d, 0.04, go, kieu="go")
    if chan:
        x, y = _tuong_vt(f, cx, cy, u, v)
        sx, sy = (d, w) if abs(f[0]) > 0.5 else (w, d)
        nen.dang_chan((x, y, hh / 2), (sx, sy, hh))
    cols = [(.75, .25, .2), (.25, .45, .7), (.9, .75, .25), (.3, .6, .4), (.85, .85, .8), (.55, .3, .55)]
    for k in range(4):
        z0 = 0.09 + k * (hh - 0.05) / 4
        uu = -w / 2 + 0.07
        while uu < w / 2 - 0.1:
            bw = rnd.uniform(0.04, 0.09)
            bh = rnd.uniform(0.22, 0.34)
            _vat_tuong(ten + ".s", f, cx, cy, u + uu + bw / 2, v + 0.02, z0 + bh / 2, bw, d * 0.75, bh, rnd.choice(cols))
            uu += bw + 0.005


def dong_ho(ten, f, cx, cy, u, z, r=0.30):
    """Đồng hồ tròn treo tường bắc hoặc nam; kim giây quay theo thời gian (xem dong.py)."""
    x, y = _tuong_vt(f, cx, cy, u, 0.0)
    rot = (math.pi / 2, 0, 0)
    vat(ten + ".vien", "cyl", (x, y, z), (r * 2, r * 2, 0.05), rot, rgb=(.15, .12, .1), ntap="phong")
    vat(ten + ".mat", "cyl", (x + f[0] * 0.0, y + f[1] * 0.03, z), (r * 1.8, r * 1.8, 0.02), rot, rgb=(.97, .96, .92), ntap="phong")
    for k in range(12):
        a = k * math.pi / 6
        vat(ten + ".v", "cube", (x + math.sin(a) * r * 0.78, y + f[1] * 0.045, z + math.cos(a) * r * 0.78), (0.025, 0.01, 0.06 if k % 3 == 0 else 0.035),
            (0, a, 0), rgb=(.1, .1, .1), ntap="phong")
    vat(ten + ".kg", "cube", (x + 0.0, y + f[1] * 0.045, z + 0.09), (0.03, 0.012, 0.18), rgb=(.1, .1, .1), ntap="phong")
    vat(ten + ".kp", "cube", (x + 0.1, y + f[1] * 0.045, z + 0.03), (0.12, 0.012, 0.025), (0, -0.35, 0), rgb=(.1, .1, .1), ntap="phong")
    piv = khop(ten + ".kgiay", None, (x, y + f[1] * 0.05, z))
    vat(ten + ".kgl", "cube", (0, 0, r * 0.35), (0.012, 0.008, r * 0.8), rgb=(.8, .1, .1), cha=piv, ntap="phong")
    DONG_HO.append(piv)


def tranh(ten, f, cx, cy, u, z, w=0.9, hh=0.65, kieu=0):
    """Tranh phong cảnh khung gỗ: nền trời, núi chóp, mặt trời."""
    _vat_tuong(ten + ".khung", f, cx, cy, u, 0.0, z, w, 0.05, hh, (.32, .2, .12))
    sk = [(.65, .82, .95), (.95, .78, .55), (.78, .88, .8)][kieu % 3]
    _vat_tuong(ten + ".nen", f, cx, cy, u, 0.03, z, w - 0.1, 0.02, hh - 0.1, sk)
    x, y = _tuong_vt(f, cx, cy, u, 0.045)
    n = (0, 0, 0)
    vat(ten + ".nui", "pyr", (x + 0.12, y, z - hh * 0.12), (w * 0.5, 0.02, hh * 0.45) if abs(f[1]) > 0.5 else (0.02, w * 0.5, hh * 0.45),
        rgb=(.35, .55, .4), ntap="phong")
    vat(ten + ".mt", "cyl", (x - 0.18, y + f[1] * 0.01, z + hh * 0.2), (0.14, 0.14, 0.015), (math.pi / 2, 0, 0) if abs(f[1]) > 0.5 else (0, math.pi / 2, 0),
        rgb=(.98, .85, .3), ntap="phong", emit=0.5)


def cua_so(ten, f, cx, cy, u, z, w=1.6, hh=1.3):
    """Ô cửa sổ có ánh sáng ngày: khung trắng, kính xanh nhạt phát sáng nhẹ."""
    _vat_tuong(ten + ".kh", f, cx, cy, u, 0.0, z, w + 0.2, 0.06, hh + 0.2, (.92, .92, .9))
    _vat_tuong(ten + ".kinh", f, cx, cy, u, 0.035, z, w, 0.02, hh, (.75, .9, 1.0), emit=0.9)
    _vat_tuong(ten + ".gd", f, cx, cy, u, 0.045, z, 0.05, 0.02, hh, (.92, .92, .9))
    _vat_tuong(ten + ".gn", f, cx, cy, u, 0.045, z, w, 0.02, 0.05, (.92, .92, .9))


def ban_do(ten, cx, cy, z, w, d, rgb, co_duong, nhan_duong=False, goc_mo=False, ntap="phong", cha=None):
    vat(ten + ".nen", "cube", (cx, cy, z), (w, d, 0.012), rgb=rgb, ntap=ntap, cha=cha)
    for i in range(-2, 3):
        vat(ten + ".l%d" % i, "cube", (cx + i * w / 6, cy, z + 0.008), (0.018, d * 0.9, 0.004), rgb=(.55, .5, .42), ntap=ntap, cha=cha)
    for j in range(-1, 2):
        vat(ten + ".m%d" % j, "cube", (cx, cy + j * d / 4, z + 0.008), (w * 0.9, 0.018, 0.004), rgb=(.55, .5, .42), ntap=ntap, cha=cha)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m = (sx == 1 and sy == 1 and goc_mo)
            vat(ten + ".g", "cube", (cx + sx * (w / 2 - 0.06), cy + sy * (d / 2 - 0.06), z + 0.01), (0.1, 0.1, 0.004),
                rgb=(rgb[0] * 1.05, rgb[1] * 1.05, rgb[2] * 1.05) if m else (.7, .15, .1), ntap=ntap, cha=cha)
    if co_duong:
        vat(ten + ".duong", "cube", (cx, cy + d * 0.05, z + 0.01), (w * 0.8, 0.05, 0.005), rgb=(.25, .25, .27), ntap=ntap, cha=cha)
    vat(ten + ".ho", "cube", (cx + w * 0.28, cy - d * 0.24, z + 0.0085), (w * 0.30, d * 0.28, 0.003), rgb=(.50, .72, .88), ntap=ntap, cha=cha)
    vat(ten + ".cv", "cube", (cx - w * 0.28, cy + d * 0.22, z + 0.0085), (w * 0.24, d * 0.24, 0.003), rgb=(.55, .72, .42), ntap=ntap, cha=cha)
    for k, (dx, dy, c) in enumerate(((.12, .24, (.72, .35, .28)), (.34, .18, (.78, .55, .35)), (-.05, -.28, (.78, .55, .35)), (-.30, -.20, (.72, .35, .28)))):
        vat(ten + ".nh%d" % k, "cube", (cx + w * dx, cy + d * dy, z + 0.0095), (w * 0.07, d * 0.09, 0.004), rgb=c, ntap=ntap, cha=cha)


def _phong_T():
    cx, cy = PHONG["T"]
    _phong("T", cx, cy, 14, 10, 4.5, hx("#E2C99A"), hx("#8A5A32"), 700, 0, den_mau=hx("#FFE2B0"), kieu_san="go")
    # đồ nền: giá sách tường tây, hai bức tranh tường nam, đồng hồ tường bắc, cửa sổ tường nam
    ke_sach("T.ks", (1, 0), cx - 7.0, cy, 0.0, 0.0, 3.0, 2.3)
    tranh("T.tr1", (0, 1), cx, cy - 5.0, 3.0, 2.2, kieu=0)
    tranh("T.tr2", (0, 1), cx, cy - 5.0, 4.4, 2.2, 0.7, 0.5, kieu=1)
    dong_ho("T.dh", (0, -1), cx, cy + 5.0, 3.6, 3.4)
    cua_so("T.cs", (0, 1), cx, cy - 5.0, -2.4, 2.3)
    # bản đồ thị trấn treo tường bắc (đủ bốn góc, một góc nhòe)
    vat("T.bang", "cube", (cx - 2, cy + 4.82, 2.1), (2.2, 0.06, 1.6), rgb=(.35, .22, .12), ntap="phong")
    ban_do_dung("T.bd", cx - 2, cy + 4.77, 2.1, 1.9, 1.3)
    # bàn + bản đồ giấy cũ
    vat("T.ban", "cube", (cx - 5, cy - 2, 0.4), (1.6, 1.0, 0.8), rgb=(.45, .3, .2), ntap="phong", chan=True, kieu="go")
    ban_do("T.cu", cx - 5, cy - 2, 0.815, 1.2, 0.8, (.86, .76, .50), True, True)
    # tủ kính chứa bản đồ (tường đông)
    vat("T.tu", "cube", (cx + 6.55, cy + 0.4, 0.95), (0.6, 1.7, 1.9), rgb=(.40, .26, .16), ntap="phong", chan=True)
    kb = khop("T.kinh_banle", None, (cx + 6.1, cy - 0.35, 1.1))
    GIAY["kinh"] = kb
    vat("T.kinh", "cube", (0, 0.75, 0), (0.03, 1.5, 1.5), rgb=(.7, .85, .95), ntap="phong", alpha=0.08, rough=0.05, cha=kb)
    ban_do_dung("T.tbd", cx + 6.22, cy + 0.4, 1.1, 1.2, 1.0, quay=True)
    for k in range(4):
        vat("T.vang%d" % k, "cube", (cx + 6.15, cy + 0.0 + k * 0.28 - 0.1, 0.52), (0.10, 0.24, 0.10), rgb=(.98, .80, .20), ntap="phong", emit=0.5, rough=0.35)
    vat("T.ban2", "cube", (cx + 3.6, cy - 3.4, 0.4), (1.8, 0.7, 0.8), rgb=(.45, .3, .2), ntap="phong", chan=True)


def ban_do_dung(ten, x, y, z, w, h, quay=False):
    """Bản đồ treo thẳng đứng. quay=False: mặt hướng -Y (treo tường bắc). quay=True: mặt hướng -X (tủ kính)."""
    rot = (0, 0, math.pi / 2) if quay else (0, 0, 0)
    c = math.cos(rot[2]); s = math.sin(rot[2])

    def P(dx, dz):
        return (x + dx * c, y + dx * s, z + dz)
    vat(ten + ".nen", "cube", P(0, 0), ((.02, w, h) if quay else (w, .02, h)), rgb=(.86, .76, .50), ntap="phong")
    for i, (dx, dz) in enumerate(((-w / 2 + .1, h / 2 - .1), (w / 2 - .1, h / 2 - .1), (-w / 2 + .1, -h / 2 + .1), (w / 2 - .1, -h / 2 + .1))):
        px, py, pz = P(dx, dz)
        nhoe = (i == 3)
        vat(ten + ".g%d" % i, "cube", (px - (0.015 if quay else 0), py + (0 if quay else -0.015), pz),
            ((.01, .12, .12) if quay else (.12, .01, .12)), rgb=((.86, .78, .55) if nhoe else (.7, .15, .1)), ntap="phong")
    for i in range(-2, 3):
        a = P(i * w / 6, 0)
        vat(ten + ".l%d" % i, "cube", (a[0] - (0.012 if quay else 0), a[1] - (0 if quay else 0.012), a[2]), ((.006, .02, h * .85) if quay else (.02, .006, h * .85)), rgb=(.55, .5, .42), ntap="phong")

    def mang(nm, dx, dz, sw, sh, rgb):
        a = P(dx, dz)
        vat(ten + nm, "cube", (a[0] - (0.014 if quay else 0), a[1] - (0 if quay else 0.014), a[2]), ((.004, sw, sh) if quay else (sw, .004, sh)), rgb=rgb, ntap="phong")
    mang(".ho", w * 0.22, -h * 0.20, w * 0.34, h * 0.26, (.50, .72, .88))          # hồ
    mang(".cv", -w * 0.24, h * 0.18, w * 0.26, h * 0.22, (.55, .72, .42))          # công viên
    mang(".d1", 0.0, h * 0.02, w * 0.86, h * 0.05, (.38, .40, .44))                # đường ngang
    mang(".d2", -w * 0.05, 0.0, w * 0.04, h * 0.80, (.38, .40, .44))               # đường dọc
    for k, (dx, dz, mau) in enumerate(((.18, .22, (.72, .35, .28)), (.30, .15, (.78, .55, .35)), (.08, .30, (.72, .35, .28)),
                                       (-.30, -.18, (.78, .55, .35)), (-.18, -.30, (.72, .35, .28)), (.02, -.22, (.78, .55, .35)))):
        mang(".nh%d" % k, w * dx, h * dz, w * 0.07, h * 0.07, mau)                 # khối nhà


def _phong_K():
    cx, cy = PHONG["K"]
    _phong("K", cx, cy, 14, 10, 4.5, hx("#D9DEE4"), hx("#B9A98F"), 900, 1800, den_mau=hx("#D9F2FF"), kieu_san="gach")
    # đồ nền kho: cửa sổ tường bắc, đồng hồ, bảng thông báo, thang gấp, chồng hộp ở góc đông bắc
    cua_so("K.cs", (0, -1), cx, cy + 5.0, 3.6, 2.5, 1.8, 1.3)
    dong_ho("K.dh", (0, 1), cx, cy - 5.0, -3.2, 3.5)
    _vat_tuong("K.bang", (0, -1), cx, cy + 5.0, 0.0, 0.03, 2.2, 1.5, 0.04, 1.0, hx("#B5835A"))
    for k in range(4):
        _vat_tuong("K.ghim", (0, -1), cx, cy + 5.0, -0.5 + k * 0.35, 0.06, 2.2 + (k % 2) * 0.2, 0.28, 0.01, 0.2, [(.95, .95, .85), (.9, .85, .5), (.85, .9, .95), (.95, .8, .8)][k])
    for k in range(3):
        vat("K.hop_g", "cube", (cx + 5.2, cy + 3.9, 0.2 + k * 0.4), (0.9, 0.7, 0.4), rgb=(.78, .66, .46), ntap="phong", chan=(k == 0))
    vat("K.hop_g", "cube", (cx + 5.0, cy + 3.8, 1.25), (0.7, 0.55, 0.4), (0, 0, 0.3), rgb=(.74, .62, .42), ntap="phong")
    # giá hồ sơ hai bên + hộp
    for sx in (-1, 1):
        for k in range(3):
            vat("K.gia%d%d" % (sx, k), "cube", (cx + sx * 6.5, cy - 2 + k * 2.6, 1.1), (0.7, 2.0, 2.2), rgb=(.4, .3, .22), ntap="phong", chan=True)
            for j in range(4):
                vat("K.hop", "cube", (cx + sx * 6.5 - sx * 0.05, cy - 2.7 + k * 2.6 + j * .5, 0.5 + (j % 2) * 0.9), (.5, .4, .35), rgb=(.75, .65, .5), ntap="phong")
    # tủ hồ sơ sát tường bắc, có khe bên đông
    vat("K.tu", "cube", (cx - 2.2, cy + 4.1, 1.0), (2.6, 0.8, 2.0), rgb=(.32, .36, .40), ntap="phong", chan=True)
    vat("K.gia_d", "cube", (cx + 0.2, cy + 4.1, 1.0), (1.6, 0.8, 2.0), rgb=(.40, .3, .22), ntap="phong", chan=True)
    # lịch THỨ 7 ở tường nam
    vat("K.lich", "cube", (cx, cy - 4.85, 1.7), (0.6, 0.05, 0.75), rgb=(.96, .96, .94), ntap="phong")
    vat("K.lichd", "cube", (cx, cy - 4.82, 2.0), (0.6, 0.05, 0.16), rgb=(.8, .12, .1), ntap="phong")
    chu("THỨ 7", (cx, cy - 4.80, 1.62), (math.pi / 2, 0, 0), 0.2, (.8, .1, .1), ntap="phong")
    # cuộn giấy trong khe giữa tủ và giá (khe x = cx-0.9..cx-0.6): trục dọc theo Y, nhãn 1995 ở đầu hướng -Y
    cuon = khop("K.cuon", None, (cx - 0.75, cy + 4.2, 1.05))
    CUON["goc"] = cuon
    CUON["x"], CUON["y0"], CUON["y1"], CUON["z"] = cx - 0.75, cy + 4.2, cy + 3.6, 1.05
    vat("K.cuon_m", "cyl", (0, 0, 0), (0.12, 0.12, 0.9), (math.pi / 2, 0, 0), rgb=(.9, .82, .6), cha=cuon, ntap="phong")
    vat("K.the", "cube", (0, -0.47, -0.02), (0.30, 0.012, 0.20), rgb=(.96, .96, .9), cha=cuon, ntap="phong")
    chu("1995", (0, -0.478, -0.02), (math.pi / 2, 0, 0), 0.11, (.1, .1, .1), cha=cuon, ntap="phong")


def _phong_B():
    cx, cy = PHONG["B"]
    _phong("B", cx, cy, 14, 10, 4.5, hx("#E6ECF2"), hx("#7A4720"), 300, 0, den_mau=hx("#D9F2FF"), kieu_san="go")
    # đồ nền: giá sách và tủ tường nam (sau lưng Dương ở C28), tranh, đồng hồ, cửa sổ; bảng ghim tường bắc
    ke_sach("B.ks", (0, 1), cx, cy - 5.0, -3.2, 0.0, 2.4, 2.3)
    _vat_tuong("B.tu", (0, 1), cx, cy - 5.0, 1.2, 0.3, 1.0, 1.6, 0.5, 2.0, hx("#B58B5A"), chan=True)
    _vat_tuong("B.tu_kinh", (0, 1), cx, cy - 5.0, 1.2, 0.56, 1.0, 1.4, 0.02, 1.7, (.75, .88, .95), alpha=0.15, rough=0.1)
    tranh("B.tr", (0, 1), cx, cy - 5.0, 3.6, 2.4, 0.9, 0.7, kieu=2)
    dong_ho("B.dh", (0, 1), cx, cy - 5.0, -0.4, 3.4)
    cua_so("B.cs", (-1, 0), cx + 7.0, cy, 2.0, 2.3, 2.2, 1.3)
    tranh("B.tr2", (0, -1), cx, cy + 5.0, 3.0, 2.3, 0.9, 0.65, kieu=1)
    ke_sach("B.ks2", (0, -1), cx, cy + 5.0, -3.8, 0.0, 2.0, 2.3)
    vat("B.ban", "cube", (cx, cy + 1.45, 0.725), (4.0, 1.0, 0.05), rgb=(.50, .34, .22), ntap="phong", chan=True, kieu="go")
    for sx in (-1, 1):
        for sy in (-1, 1):
            vat("B.chan", "cube", (cx + sx * 1.9, cy + 1.45 + sy * 0.4, 0.35), (0.08, 0.08, 0.7), rgb=(.3, .22, .15), ntap="phong")
    vat("B.ghe", "cube", (cx - 0.4, cy + 0.55, 0.23), (0.5, 0.5, 0.46), rgb=(.35, .25, .2), ntap="phong")
    # bản đồ giấy 1995 (đã trải, có thể cuộn/mở) + nhãn; gốc tại tâm bản đồ
    m95 = khop("B.m95", None, (cx - 0.4, cy + 1.35, 0.755))
    GIAY["b95"] = m95
    ban_do("B.b95", 0, 0, 0.0, 0.9, 0.7, (.86, .76, .50), False, True, cha=m95)
    vat("B.duong", "cube", (0, 0.01, 0.014), (0.72, 0.05, 0.004), rgb=(.22, .22, .25), ntap="phong", cha=m95)
    chu("ĐƯỜNG DẪN HỒ", (0, 0.11, 0.017), (0, 0, 0), 0.06, (.1, .1, .1), ntap="phong", extrude=0.002, cha=m95)
    chu("TRẠM BƠM", (-0.32, -0.09, 0.017), (0, 0, 0), 0.04, (.1, .1, .1), ntap="phong", extrude=0.002, cha=m95)
    chu("HỒ", (0.32, -0.09, 0.017), (0, 0, 0), 0.05, (.1, .3, .6), ntap="phong", extrude=0.002, cha=m95)
    # màn hình bản đồ điện tử (bên đông)
    vat("B.mh", "cube", (cx + 1.5, cy + 1.75, 1.15), (1.0, 0.05, 0.6), rgb=(.05, .05, .06), ntap="phong")
    vat("B.mh_m", "cube", (cx + 1.5, cy + 1.72, 1.15), (0.92, 0.01, 0.52), rgb=(.7, .85, 1.0), ntap="phong", emit=2.0)
    for i in range(-2, 3):
        vat("B.mhl", "cube", (cx + 1.5 + i * 0.18, cy + 1.715, 1.15), (0.012, 0.004, 0.5), rgb=(.2, .3, .5), ntap="phong")
    for j in range(-1, 2):
        vat("B.mhm", "cube", (cx + 1.5, cy + 1.715, 1.15 + j * 0.16), (0.9, 0.004, 0.012), rgb=(.2, .3, .5), ntap="phong")
    vat("B.mh_chan", "cube", (cx + 1.5, cy + 1.8, 0.85), (0.2, 0.2, 0.2), rgb=(.1, .1, .1), ntap="phong")
    # đèn bàn
    vat("B.den", "cube", (cx - 1.9, cy + 1.7, 0.98), (0.1, 0.1, 0.45), rgb=(.25, .25, .25), ntap="phong")
    vat("B.den_dau", "cube", (cx - 1.9, cy + 1.55, 1.25), (0.14, 0.34, 0.1), rgb=(1, .9, .6), ntap="phong", emit=3.0)
    import bpy
    L = bpy.data.lights.new("B_denban", "POINT")
    L.energy = 45
    L.color = hx("#FFBC5C")
    L.shadow_soft_size = 0.15
    o = bpy.data.objects.new("B_denban", L)
    nen.SC.collection.objects.link(o)
    o.location = (cx - 1.9, cy + 1.45, 1.4)
    # ánh sáng màn hình hắt lên mặt Dương: AREA nhỏ xanh lơ #8AD8FF 40 W, hướng vào chỗ ngồi
    A = bpy.data.lights.new("B_manhinh", "AREA")
    A.shape = "RECTANGLE"
    A.size, A.size_y = 0.9, 0.5
    A.energy = 40
    A.color = hx("#8AD8FF")
    A.use_shadow = False
    ao = bpy.data.objects.new("B_manhinh", A)
    nen.SC.collection.objects.link(ao)
    ao.location = (cx + 1.5, cy + 1.62, 1.15)
    dv = Vector((cx - 0.4 - (cx + 1.5), cy + 0.55 - (cy + 1.62), 1.15 - 1.15))
    ao.rotation_euler = dv.to_track_quat("-Z", "Y").to_euler()
    GIAY["mh_den"] = ao


def _phong_ban_luong():
    """Sân khấu nhỏ cho cảnh bảng lương (đặc tả), đặt ngoài trời xa."""
    x, y = -90, -60
    LUONG["x"], LUONG["y"] = x, y
    vat("L.ban", "cube", (x, y, 0.4), (3.4, 1.0, 0.8), rgb=hx("#B07A48"), ntap="phong", kieu="go")
    vat("L.mat_ban", "cube", (x, y, 0.81), (3.5, 1.1, 0.04), rgb=hx("#D9A76A"), ntap="phong", kieu="go")
    # quầy phát lương: ba người đứng sau bàn (y + 0.75), nhìn về phía máy; mỗi người một xấp tiền trên bàn
    LUONG["xap"] = []
    for k, dx in enumerate((-0.85, 0.0, 0.85)):
        LUONG["xap"].append(vat("L.xap%d" % k, "cube", (x + dx, y - 0.1, 0.84), (.30, .16, 0.05), rgb=hx("#6FBF73"), ntap="phong"))
    vat("L.hau", "cube", (x, y + 1.7, 1.2), (6.0, 0.1, 2.4), rgb=hx("#E8C170"), ntap="phong", kieu="tuong")                # vách phía sau
    for sx in (-2.7, 2.7):
        vat("L.cot", "cube", (x + sx, y + 1.5, 1.3), (0.12, 0.12, 2.6), rgb=hx("#8A5A32"), ntap="phong")
    for k in range(10):            # dải cờ sọc đỏ trắng treo trên vách (không có mái che để cảnh sáng, không bị bóng đổ xỉn)
        vat("L.co", "cube", (x - 2.7 + k * 0.6 + 0.3, y + 1.62, 2.55), (0.6, 0.04, 0.3), rgb=hx("#D93A2B") if k % 2 == 0 else hx("#F4EFE4"), ntap="phong")
    vat("L.bang", "cube", (x, y + 1.63, 2.0), (2.4, 0.05, 0.5), rgb=hx("#FFF8E5"), ntap="phong")
    chu("BẢNG LƯƠNG", (x, y + 1.595, 2.0), (math.pi / 2, 0, 0), 0.22, (.1, .1, .1), ntap="phong")
    for k in range(4):             # hộp tiền và sổ trên bàn để quầy có đồ thật
        vat("L.so", "cube", (x - 1.55 + k * 0.1, y - 0.3, 0.86 + k * 0.012), (0.2, 0.28, 0.02), rgb=(.2, .3, .5), ntap="phong")


def _dung_cu_dong():
    """Đạo cụ chỉ xuất hiện/động ở vài cảnh: góc bản đồ sụt, bụi, tiền rơi."""
    cx, cy = PHONG["T"]
    GIAY["sut"] = vat("T.sut", "cube", (cx - 1.05, cy + 4.74, 1.5), (0.5, 0.04, 0.4), rgb=(.35, .22, .12), ntap="phong")
    GIAY["sut"].scale = (0.001, 0.001, 0.001)
    GIAY["bui"] = []
    for i in range(48):
        o = vat("bui", "cube", (0, 0, -9), (0.025, 0.025, 0.025), rgb=(.85, .75, .55), ntap="phong", emit=0.4)
        o.hide_render = True
        GIAY["bui"].append(o)
    GIAY["dat_tran"] = vat("dat_tran", "cyl", (-30.0, 38.75, 0.07), (0.001, 0.001, 0.03), rgb=(.46, .27, .0), ntap="co", kieu="nhe")
    GIAY["dat_tran"].hide_render = True
    rd = random.Random(36)
    GIAY["cuc_dat"] = []
    for i in range(26):        # cục đất vụn dọc vệt tay gạt, để đọc ra là đất chứ không phải cái đĩa
        gx, gy = -30.0 + rd.uniform(-.62, .62), 38.80 + rd.uniform(-.22, .36)
        s = rd.uniform(.03, .075)
        tren = ((gx + 30.0) / 0.55) ** 2 + ((gy - 38.75) / 0.29) ** 2 < 1.0        # nằm trên vệt đất hay trên cỏ
        o = vat("cuc_dat", "ico", (gx, gy, (0.085 if tren else 0.04) + s * 0.22), (s, s, s * 0.7), (rd.uniform(0, 3), rd.uniform(0, 3), rd.uniform(0, 3)),
                rgb=(.34, .19, .0) if i % 2 else (.55, .33, .02), ntap="co")
        o.hide_render = True
        GIAY["cuc_dat"].append(o)
    GIAY["tien"] = []
    for k in range(8):
        o = vat("tien", "cube", (-90, -60, -9), (0.24, 0.12, 0.012), rgb=hx("#6FBF73"), ntap="phong")
        o.hide_render = True
        GIAY["tien"].append(o)


def _quat(x, y, z, toc, rad=0.6):
    """Chong chóng/quạt: gốc quay quanh Z, ba cánh."""
    hub = khop("quat", None, (x, y, z))
    for k in range(3):
        a = k * 2 * math.pi / 3
        vat("canh", "cube", (math.cos(a) * rad / 2, math.sin(a) * rad / 2, 0), (rad, 0.12, 0.04), (0, 0, a), (.9, .9, .85), cha=hub, ntap="nha")
    vat("tam", "cyl", (0, 0, 0), (0.18, 0.18, 0.12), rgb=(.3, .3, .3), cha=hub, ntap="nha")
    QUAT.append((hub, toc))


def _co(x, y):
    """Cột cờ cao 5 m; lá cờ đỏ gắn vào gốc quay ở đỉnh cột."""
    vat("cot_co", "cyl", (x, y, 2.5), (0.08, 0.08, 5.0), rgb=(.75, .75, .75), ntap="nha")
    nen.dang_chan((x, y, 2.5), (0.1, 0.1, 5.0))
    piv = khop("co_goc", None, (x, y, 4.7))
    vat("la_co", "cube", (0.6, 0, 0), (1.2, 0.03, 0.8), rgb=(.85, .1, .1), cha=piv, ntap="nha")
    vat("sao", "cube", (0.6, 0.02, 0), (0.25, 0.01, 0.25), rgb=(.98, .85, .1), cha=piv, ntap="nha")
    CO_CUNG.append((piv, (x * 0.37 + y * 0.11) % 6.283))
