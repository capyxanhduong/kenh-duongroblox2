"""Diễn xuất: ai đứng/đi/đạp xe ở đâu, lúc nào, tư thế gì, mặt biểu cảm ra sao. Mọi thứ là hàm của thời gian t (giây).
Thời gian từng cảnh lấy từ video/con-duong-lang/bang-canh.csv (mã C01..C37).
Mạch xuyên suốt (để các cảnh có hồn): TAY CHỈ truyền từ người này sang người khác (cụ chỉ lối, nhân viên chỉ biển, Dương chỉ bản đồ,
Dương quét tay trên đất trống); VÀNG = người còn nhớ (áo đội, thỏi vàng, bóng ma vàng trên con đường đã quên).
"""
import csv
import io
import math
import os

import bpy
from mathutils import Vector

import nen
import nhan_vat_ro
import the_gioi as tg
from nen import Nguoi, Xe, huong, heading_tu

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CSV = os.path.join(GOC, "video", "con-duong-lang", "bang-canh.csv")

TG = {}      # mã cảnh -> (t0, t1)
TONG = 54.93


def doc_thoi_gian(tong=None):
    global TONG
    if tong:
        TONG = tong
    rows = list(csv.DictReader(io.open(CSV, encoding="utf-8-sig")))
    for r in rows:
        a = float(r["bat_dau_s"])
        TG[r["ma_canh"]] = (a, a + float(r["dai_s"]))
    return rows


def T(ma, i=0):
    return TG[ma][i]


NGUOI = {}    # tên -> Nguoi
XE = {}       # tên -> Xe
SEG = {}      # tên -> [đoạn]
VAT_PHU = {}  # đạo cụ động
GR = {}       # nhóm vật bật/tắt theo khung
PTS = {}      # điểm động cho máy bám (đầu ngón tay, đầu con đường hiện ra)


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def clamp01(x):
    return max(0.0, min(1.0, x))


def _rt(h):
    f = huong(h)
    return Vector((f.y, -f.x, 0.0))


# ---------------------------------------------------------------- đường đi
def dai_cum(pts):
    c = [0.0]
    for a, b in zip(pts, pts[1:]):
        c.append(c[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return c


def diem(pts, s, cum=None):
    cum = cum or dai_cum(pts)
    s = max(0.0, min(s, cum[-1]))
    for i in range(len(pts) - 1):
        if s <= cum[i + 1] or i == len(pts) - 2:
            L = cum[i + 1] - cum[i]
            u = 0 if L <= 0 else (s - cum[i]) / L
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u
            y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u
            return Vector((x, y, 0.0))
    return Vector((pts[-1][0], pts[-1][1], 0.0))


def heading_duong(pts, s, cum):
    a = diem(pts, s, cum)
    b = diem(pts, s + 0.8, cum)
    if (b - a).length < 1e-4:
        a = diem(pts, s - 0.8, cum)
    d = b - a
    return heading_tu(d.x, d.y)


def via(x0, x1, off, kieu="S"):
    f = tg.S_y if kieu == "S" else tg.L_y
    n = max(2, int(abs(x1 - x0) / 4) + 1)
    return [(x0 + (x1 - x0) * i / (n - 1), f(x0 + (x1 - x0) * i / (n - 1)) + off) for i in range(n)]


# ---------------------------------------------------------------- khai báo
def them_nguoi(ten, **kw):
    NGUOI[ten] = nhan_vat_ro.NguoiRo(ten, ma_bong=kw.get("ma", False))
    SEG[ten] = []
    return NGUOI[ten]


def them_xe(ten, rgb):
    XE[ten] = Xe(ten, rgb)
    return XE[ten]


def seg(ten, t0, t1, k, **kw):
    SEG.setdefault(ten, []).append(dict(t0=t0, t1=t1, k=k, **kw))


def _giay(ten, w, h, rgb=(.86, .76, .50), duong=True):
    """Tờ bản đồ cầm tay: gốc rỗng + tấm + đường kẻ."""
    g = nen.khop(ten + ".goc")
    tam = nen.vat(ten + ".tam", "cube", (0, 0, 0), (w, 0.012, h), rgb=rgb, cha=g)
    out = [tam]
    if duong:
        out.append(nen.vat(ten + ".duong", "cube", (0, -0.008, 0), (w * 0.8, 0.004, h * 0.08), rgb=(.22, .22, .25), cha=g))
        out.append(nen.vat(ten + ".duong2", "cube", (-w * 0.3, -0.008, h * 0.2), (w * 0.08, 0.004, h * 0.5), rgb=(.55, .5, .42), cha=g))
    return g, out


def khoi_tao_dien():
    VANG = (.97, .80, .10)
    d = them_nguoi("duong", ao=VANG, ao_phu=(.95, .95, .95), quan=(.18, .24, .40), toc=(.08, .06, .05))
    d.hien(False)
    them_nguoi("cu", ao=(.55, .40, .25), quan=(.12, .12, .12), toc=(.88, .88, .88), mu="non_la", da=(.88, .68, .52))
    pal = [((.8, .25, .2), (.2, .2, .3)), ((.2, .55, .75), (.3, .25, .2)), ((.85, .6, .2), (.2, .3, .25)),
           ((.5, .7, .3), (.25, .2, .3)), ((.75, .45, .6), (.25, .25, .25)), ((.4, .4, .8), (.35, .3, .2)),
           ((.9, .9, .85), (.2, .2, .3)), ((.7, .35, .25), (.3, .3, .35))]
    for i in range(8):
        a, q = pal[i]
        them_nguoi("dan%d" % (i + 1), ao=a, quan=q, da=(.95 - .05 * (i % 3), .75 - .04 * (i % 3), .6))
    them_nguoi("dan9", ao=(.9, .55, .65), quan=(.25, .25, .3))
    them_nguoi("khach", ao=(.3, .6, .5), quan=(.2, .2, .25), da=(.9, .7, .55))
    them_nguoi("bacsi", ao=(.96, .96, .96), quan=(.3, .5, .7))
    them_nguoi("kysu", ao=(.9, .45, .1), quan=(.5, .45, .3), mu="mu_ks")
    them_nguoi("baove", ao=(.2, .3, .5), quan=(.18, .22, .35))
    for i in range(1, 6):
        them_nguoi("nv%d" % i, ao=VANG, ao_phu=(.45, .45, .45), quan=(.30, .22, .15))
    for i in range(1, 5):
        them_nguoi("ma%d" % i, ma=True)          # bóng ma vàng: những người từng đi trên con đường đã bị quên
    them_xe("xe_duong", (.2, .45, .85))
    for i in range(1, 5):
        them_xe("xe_nv%d" % i, [(.8, .15, .15), (.15, .6, .3), (.7, .4, .1), (.5, .2, .6)][i - 1])

    # ---- đạo cụ động
    so = nen.khop("so_goc")
    plate = nen.vat("so_ban", "cube", (0, 0, 0), (.22, .30, .03), rgb=(.96, .95, .9), cha=so)
    dong = [nen.vat("so_dong%d" % j, "cube", (-0.09, 0.10 - 0.045 * j, 0.018), (0.0001, 0.012, 0.004), rgb=(.15, .15, .2), cha=so) for j in range(5)]
    but = nen.vat("but", "cube", (0, 0, -5), (0.016, 0.016, 0.14), rgb=(.9, .7, .1))
    VAT_PHU.update(so=so, dong=dong, but=but)
    GR["so"] = [plate] + dong + [but]
    g, parts = _giay("ban_cam", 0.52, 0.38)
    VAT_PHU["bc"] = g
    GR["bc"] = parts
    g, parts = _giay("ban_khach", 0.24, 0.17, rgb=(.8, .85, .9))
    VAT_PHU["bk"] = g
    GR["bk"] = parts
    h1 = nen.vat("hop1", "cube", (0, 0, -5), (.34, .26, .24), rgb=(.75, .62, .42))
    h2 = nen.vat("hop2", "cube", (0, 0, -5), (.30, .24, .20), rgb=(.70, .58, .40))
    VAT_PHU["hop"] = [h1, h2]
    GR["hop"] = [h1, h2]
    for k, objs in GR.items():
        for o in objs:
            o.hide_render = True

    cxT, cyT = tg.PHONG["T"]
    cxK, cyK = tg.PHONG["K"]
    cxB, cyB = tg.PHONG["B"]
    # ---- cụ già ở miệng hẻm: người đầu tiên chỉ đường
    seg("cu", 0, T("C03", 1), "dung", p=(29.3, -2.6), h=math.pi, tt="nghi", chi_tu=T("C03"), mat="vui", noi=T("C03"))
    # ---- dân phố chính: đi bộ, cả phố khựng ở C04, một người ngoái lại ở C08
    DUNG = (T("C04"), T("C04") + 1.9)
    cfg = {"dan1": (-14, 40, 3.0), "dan2": (12, -40, -3.0), "dan3": (-40, 20, 2.4), "dan4": (50, -10, -2.4),
           "dan5": (-4, 40, 2.8), "dan6": (30, -30, 3.4), "dan8": (-50, 10, -3.0)}
    for n, (a, b, off) in cfg.items():
        extra = {"ngoai": (T("C08"), T("C08", 1))} if n == "dan5" else {}
        seg(n, 0, T("C10", 1) + 0.5, "di", path=via(a, b, off), v=1.2, dung=[DUNG], **extra)
        seg(n, T("C19", 0) - 0.2, T("C19", 1) + 0.2, "di", path=via(a, b, off), v=0.0001, dung=[], giu=True)
    seg("dan7", 0, T("C10", 1) + 0.5, "dung", p=(33.9, 1.2), h=math.pi * 0.8, tt="nghi", dung=[DUNG])
    # ---- bác sĩ, kỹ sư băng qua phố (C10)
    t10 = T("C10")
    seg("bacsi", t10, t10 + 2.2, "di", path=via(-1.3, 14, -1.0), v=1.5, dung=[], mat="binh_thuong")
    seg("kysu", t10, t10 + 2.2, "di", path=via(-3.4, 14, -1.0), v=1.5, dung=[], mat="ngai_ngung")
    # ---- C09: quầy phát lương. Bác sĩ, kỹ sư nhận xấp tiền mỏng, nhìn sang người áo vàng nhận xấp dày (so sánh), cảnh thật chứ không phải bảng chữ
    lx, ly = tg.LUONG.get("x", -90.0), tg.LUONG.get("y", -60.0)
    t9a, t9b = T("C09") - 0.1, T("C09", 1) - 0.001
    seg("bacsi", t9a, t9b, "luong", p=(lx - 1.02, ly + 0.75), vai="bs", mat="buon", nhin=(lx + 0.85, ly + 0.2))
    seg("kysu", t9a, t9b, "luong", p=(lx, ly + 0.75), vai="ks", mat="ngac_nhien", nhin=(lx + 0.85, ly + 0.2))
    seg("nv1", t9a, t9b, "luong", p=(lx + 1.02, ly + 0.75), vai="nv", mat="vui", nhin=(lx + 0.85, ly - 1.0))
    # ---- đội ghi nhớ đường: xuất phát từ sân (C12-C13)
    start = {1: (-31.9, -9.5), 2: (-30.65, -10.9), 3: (-29.35, -9.5), 4: (-28.1, -10.9)}   # đủ gọn để cả đội nằm trong khung dọc C11
    for i in range(1, 5):
        sx, sy = start[i]
        pts = [(sx, sy), (sx + 2, -3.0), (-22 + i, tg.S_y(-22) - 1.3 + 0.7 * (i % 2)), (-10, tg.S_y(-10) - 1.3), (15, tg.S_y(15) - 1.3),
               (40, tg.S_y(40) - 1.3), (70, tg.S_y(70) - 1.3)]
        seg("nv%d" % i, T("C11"), T("C14", 0) + 0.5, "xe", path=pts, v=4.2, t_go=T("C12") + 0.8 + 0.25 * i, xe="xe_nv%d" % i)
    # ---- nhân viên đọc to tên ngõ (C14: chỉ tay + miệng đọc), ghi sổ (C15)
    seg("nv5", T("C14") - 0.3, T("C15", 1), "doc", p=(-8.0, -14.0), h=math.pi, muc=(-9.4, -17.0, 2.1), ghi=T("C15"), mat="vui")
    # ---- người chỉ đường và khách cầm bản đồ nhỏ (C19)
    seg("dan9", T("C19") - 0.2, T("C19", 1) + 0.2, "chi", p=(14.0, 8.4), h=heading_tu(1.5, -0.8), muc=(17.5, 7.0, 1.2), mat="vui", noi=T("C19"))
    seg("khach", T("C19") - 0.2, T("C19", 1) + 0.2, "cam", p=(15.6, 7.55), h=heading_tu(-1.6, 0.85), nho=True, mat="vui")
    # ---- bảo vệ khoá tủ kính (C18)
    seg("baove", T("C18"), T("C18", 1) + 0.3, "khoa", p=(cxT + 5.15, cyT + 0.4), h=-math.pi / 2, mo=(cxT + 6.02, cyT + 0.4, 1.0), mat="binh_thuong")
    # ---- bóng ma vàng đi lại trên con đường đã quên (C30-C32)
    tm0, tm1 = T("C30") - 0.1, T("C32", 1) + 0.1
    seg("ma1", tm0, tm1, "di", path=[(-28.6, 44.5), (-28.6, 66)], v=1.2, dung=[])
    seg("ma2", tm0, tm1, "di", path=[(-31.4, 50.0), (-31.4, 66)], v=1.1, dung=[])
    seg("ma3", tm0, tm1, "di", path=[(-28.6, 63.0), (-28.6, 41)], v=1.2, dung=[])
    seg("ma4", tm0, tm1, "di", path=[(-31.4, 66.0), (-31.4, 41)], v=1.0, dung=[])
    # ---- Dương
    t20 = T("C20")
    hd = heading_tu(1.7, 0.8)
    seg("duong", t20, t20 + 0.95, "di", path=[(-33.3, -6.6), (-31.6, -5.8)], v=None, dung=[], mat="vui", noi=t20)
    seg("duong", t20 + 0.95, T("C20", 1), "vay", p=(-31.6, -5.8), h=hd, mat="vui", noi=t20)
    seg("duong", T("C21"), T("C21", 1), "chinh", p=(-31.6, -5.8), h=hd, mat="ngai_ngung")
    seg("duong", T("C22"), T("C22", 1), "xe", path=[(44, tg.L_y(44)), (36, tg.L_y(36))], v=None, t_go=T("C22"), xe="xe_duong", mat="vui")
    seg("duong", T("C23"), T("C24"), "mang", path=[(cxK - 1.2, cyK - 1.4), (cxK - 0.4, cyK + 2.8)], v=None, mat="binh_thuong")
    seg("duong", T("C24"), T("C27"), "keo", p=(cxK - 0.4, cyK + 2.8), h=0.0, u0=T("C24"), u1=T("C25", 1), c25=T("C25"), c26=T("C26"), mat="binh_thuong")
    seg("duong", T("C27"), T("C29", 1), "ngoi", p=(cxB - 0.4, cyB + 0.55), h=0.0, c27=T("C27"), c28=T("C28"), c29=T("C29"), c29e=T("C29", 1), mat="binh_thuong")
    seg("duong", T("C31"), T("C31", 1), "ngoi", p=(cxB - 0.4, cyB + 0.55), h=0.0, c27=T("C27"), c28=T("C28"), c29=T("C29"), c29e=T("C29", 1),
        nhan=(T("C31"), T("C31", 1)), mat="ngac_nhien")
    seg("duong", T("C33"), T("C33", 1), "xe", path=[(-24.9, tg.L_y(-24.9)), (-30, tg.L_y(-30))], v=None, t_go=T("C33"), xe="xe_duong", mat="buon")
    seg("duong", T("C34"), T("C35", 1), "quanh", p=(-30.0, 38.2), h=0.0, mat="so_hai")
    seg("duong", T("C36"), T("C36", 1), "xom", p=(-30.0, 38.2), h=0.0, mat="buon")
    seg("duong", T("C37"), TONG + 1, "cam", p=(-30.0, 38.2), h=0.0, nho=False, mat="buon")
    seg("xe_duong", T("C34"), TONG + 1, "xe_do", p=(-31.6, tg.L_y(-30) + 0.4), h=math.pi / 2)


# ---------------------------------------------------------------- áp dụng
def _doan(ten, t):
    out = None
    for s in SEG[ten]:
        if s["t0"] <= t <= s["t1"]:
            out = s
    return out


def _di_s(s, t):
    """Quãng đường đã đi và có đang khựng không."""
    pts = s["path"]
    cum = dai_cum(pts)
    dur = s["t1"] - s["t0"]
    frozen = 0.0
    inside = False
    for a, b in s.get("dung", []):
        lo, hi = max(a, s["t0"]), min(b, t)
        if hi > lo:
            frozen += hi - lo
        if a <= t <= b:
            inside = True
    mv = max(0.0, (t - s["t0"]) - frozen)
    v = s["v"]
    if v is None:
        tot = dur - sum(max(0, min(b, s["t1"]) - max(a, s["t0"])) for a, b in s.get("dung", []))
        v = cum[-1] / max(tot, 1e-3)
    return pts, cum, min(v * mv, cum[-1]), inside, v


def _ph(ten):
    """Pha riêng của từng người (để không ai cử động y hệt nhau)."""
    return (sum(ord(ch) for ch in ten) * 0.37) % 6.283


def _di_bo(c, p, h, s_dist, dau=None, xoan=None, tay=None, lean=0.05, ph_amp=0.5, nhip=1.45, ten=""):
    ph = 2 * math.pi * s_dist / nhip
    A = ph_amp
    thL, thR = A * math.sin(ph), -A * math.sin(ph)
    kL = 0.12 + 0.9 * max(0.0, -math.sin(ph + 1.2))
    kR = 0.12 + 0.9 * max(0.0, math.sin(ph + 1.2))
    p0 = _ph(ten)
    if dau is None:       # nhún đầu theo bước và thỉnh thoảng liếc ngang
        dau = (0.04 * math.sin(2 * ph), 0.10 * math.sin(ph * 0.5 + p0))
    if xoan is None:      # vai xoay ngược hông
        xoan = -0.16 * math.sin(ph)
    if tay is None:       # vung tay lớn, khuỷu gập theo nhịp
        sw = 0.72 * math.sin(ph)
        tay = ("g", (-sw, 0.22 + 0.35 * max(0.0, math.sin(ph + 0.6)), sw, 0.22 + 0.35 * max(0.0, -math.sin(ph + 0.6))))
    c.dat(p, h, chan=("g", (thL, kL, thR, kR)), tay=tay, lean=lean, dau=dau, xoan=xoan, lac=0.8 * math.sin(ph + 0.4))


def _nghi(c, p, h, t, ten="", **kw):
    """Đứng yên mà vẫn sống: đổi trọng tâm, thở, liếc quanh, tay đung đưa."""
    p0 = _ph(ten)
    sway = math.sin(0.7 * t + p0)
    r = 0.04 * math.sin(1.3 * t + p0)
    th = 0.05 * sway
    legs = (th, 0.04 + 0.03 * max(0.0, sway), -th * 2.0, 0.05 + 0.10 * max(0.0, -sway))
    kw.setdefault("dau", (0.05 * math.sin(0.9 * t + p0), 0.45 * math.sin(0.5 * t + p0) + 0.2 * math.sin(1.3 * t + p0 * 2)))
    kw.setdefault("lean", 0.02 + 0.012 * math.sin(1.7 * t + p0))
    c.dat(p, h, chan=("g", legs), tay=("g", (r, 0.12, -r, 0.12)), lac=sway, xoan=0.05 * math.sin(0.5 * t + p0), **kw)


def _khung(c, p, h, t):
    c.dat(p, h, chan=("g", (0, 0, 0, 0)), tay=("g", (0.0, 0.05, 0.0, 0.05)), dau=(-0.18, 0.0))


def _rut_vai(c, p, h, u):
    """Khựng lại giữa đường mà không đơ: so vai rụt cổ, hai tay co lên, đầu ngó sang trái rồi sang phải."""
    a = smooth(u / 0.22)
    ngo = 0.80 * math.sin(2 * math.pi * 0.85 * max(0.0, u - 0.18)) * smooth((u - 0.18) / 0.2)
    c.dat(p, h, chan=("g", (0.04 * a, 0.14 * a, -0.04 * a, 0.14 * a)), tay=("g", (0.30 * a, 1.05 * a, 0.30 * a, 1.05 * a)),
          lean=-0.07 * a, dau=(0.05 * a, ngo), xoan=0.28 * ngo, rut=a * (0.9 + 0.1 * math.sin(14 * u)))


def _chi(c, p, h, muc, t=0.0, ten=""):
    """Tư thế chỉ trỏ: thân xoay về vật thể (đến khoảng 20 độ), đầu quay theo hướng ngón tay, tay kia buông hơi lệch, hơi dồn trọng tâm."""
    d = Vector(muc) - Vector(p)
    ang = math.atan2(-(d.x * math.cos(h) + d.y * math.sin(h)), d.y * math.cos(h) - d.x * math.sin(h))    # góc lệch so với hướng nhìn (trái dương)
    xo = max(-0.40, min(0.40, ang * 0.7))
    p0 = _ph(ten)
    c.dat(p, h, chan=("g", (0.05, 0.05, -0.10, 0.10)), tay=("ik", None, Vector(muc), Vector((0, 0, -1))), lean=0.07, xoan=xo, lac=0.5,
          dau=(0.03 * math.sin(1.1 * t + p0), max(-0.6, min(0.6, ang - xo))))


def _xe_pose(c, xe, p, h, s_dist, t_chay):
    banh = s_dist / Xe.R
    quay = 0.55 * s_dist / Xe.R
    xe.dat(p, h, banh, quay)
    fw = huong(h)
    pr = xe.ban_dap_the_gioi("R", p, h, quay)
    pl = xe.ban_dap_the_gioi("L", p, h, quay)
    gr = xe.mat_nam_the_gioi("R", p, h)
    gl = xe.mat_nam_the_gioi("L", p, h)
    seat = Vector(p) - fw * 0.12
    c.dat((seat.x, seat.y, 0.0), h, hz=0.88, lean=0.32, chan=("ik", pl, pr, fw), tay=("ik", gl, gr, Vector((0, 0, -1)) - fw * 0.4),
          lac=0.35 * math.sin(quay), dau=(0.0, 0.16 * math.sin(0.6 * t_chay + _ph(c.ten))), xoan=-0.08 * math.sin(quay))


def _luong(c, s, t, ten):
    """Quầy phát lương (C09): đứng sau bàn nhìn về phía máy (-Y). 'bs' bác sĩ, 'ks' kỹ sư: tay hờ trên xấp mỏng, đầu quay liếc sang xấp dày của người áo vàng
    ('nv'), người này hai tay vịn xấp dày, nhún vui."""
    p = (s["p"][0], s["p"][1] - 0.05, 0.22)
    h = math.pi
    d = Vector((s["nhin"][0] - p[0], s["nhin"][1] - p[1], 0.0))
    ang = math.atan2(-(d.x * math.cos(h) + d.y * math.sin(h)), d.y * math.cos(h) - d.x * math.sin(h))
    p0 = _ph(ten)
    u = t - (T("C09") - 0.1)
    vai = s["vai"]
    ly = p[1] - 0.75 + 0.05
    if vai == "nv":
        a = smooth(u / 0.5)
        tl = Vector((p[0] + 0.14, ly + 0.15, 0.95 + 0.04 * math.sin(6 * t)))       # quay mặt về -Y nên tay trái nằm phía +X
        tr = Vector((p[0] - 0.14, ly + 0.15, 0.95 - 0.04 * math.sin(6 * t)))
        c.dat(p, h, chan=("g", (0.04, 0.05, -0.04, 0.08)), tay=("ik", tl, tr, Vector((0, 0, -1))), lean=0.16, lac=0.7 * math.sin(3.3 * t + p0),
              dau=(0.10 * math.sin(5 * t), 0.15 * math.sin(1.7 * t)), xoan=0.08 * math.sin(2.1 * t))
        c.bieu_cam(1.0 if math.sin(t * 9) > 0 else 0.0, 0.0, "vui")
    else:
        glance = smooth((u - 0.15 - (0.2 if vai == "ks" else 0.0)) / 0.35)       # đầu quay sang xấp dày sau một nhịp
        tr = Vector((p[0] - 0.18, ly + 0.28, 0.88))
        tay = ("ik", None, tr, Vector((0, 0, -1))) if vai == "bs" else ("ik", Vector((p[0] + 0.14, ly + 0.26, 0.92)), None, Vector((0, 0, -1)))
        c.dat(p, h, chan=("g", (0.05, 0.05, -0.08, 0.10)), tay=tay, lean=0.14 + 0.03 * math.sin(2 * t + p0), lac=0.4 * math.sin(1.4 * t + p0),
              dau=(0.05 + 0.04 * math.sin(2.3 * t), max(-0.85, min(0.85, ang * 0.95)) * glance), xoan=max(-0.3, min(0.3, ang * 0.3)) * glance)
        c.bieu_cam(1.0 if (vai == "ks" and glance > 0.6 and math.sin(t * 8) > 0.2) else 0.0, 1.0 if vai == "ks" else 0.0,
                   "ngac_nhien" if vai == "ks" else "buon")


def _hien(nhom, on, want):
    if on:
        want.add(nhom)


def _vat_o(o, loc, rot=(0, 0, 0)):
    o.location = loc
    o.rotation_euler = rot


def ap_dung(t):
    want = set()
    nhan_vat_ro.GIO[0] = t
    nhan_vat_ro.GIO[1] = next((m for m, (a, b) in TG.items() if a <= t < b), "C37")
    for ten, c in NGUOI.items():
        s = _doan(ten, t)
        if s is None:
            c.hien(False)
            continue
        c.hien(True)
        c.tt_mac_dinh = s.get("mat", "binh_thuong")      # mặt 2D của đoạn diễn; nhánh nào cần đổi thì gọi bieu_cam(..., tt=...) sau đó
        noi = s.get("noi")
        c.bieu_cam(1.0 if (noi is not None and t >= noi and math.sin(t * 12.0 + _ph(ten)) > 0.0) else 0.0, 0.0)
        k = s["k"]
        if k == "dung":
            p = (s["p"][0], s["p"][1], 0.0)
            h = s["h"]
            if any(a <= t <= b for a, b in s.get("dung", [])):
                _khung(c, p, h, t)
                c.bieu_cam(0.0, 1.0, "ngac_nhien")
            elif s.get("chi_tu") is not None and t >= s["chi_tu"]:
                fw = huong(h)
                _chi(c, p, h, (p[0] + fw.x * 0.9 + 0.1, p[1] + fw.y * 0.9, 1.15), t, ten)
            else:
                _nghi(c, p, h, t, ten)
        elif k == "di":
            pts, cum, sd, frozen, v = _di_s(s, t)
            pos = diem(pts, sd, cum)
            h = heading_duong(pts, sd, cum)
            p = (pos.x, pos.y, 0)
            ng = s.get("ngoai")
            if s.get("giu"):
                _nghi(c, p, h, t, ten)
            elif frozen and ten == "dan5" and T("C04") <= t < T("C04", 1):
                _rut_vai(c, p, h, t - T("C04"))
                c.bieu_cam(0.0, 1.0, "ngac_nhien")
            elif frozen:
                _khung(c, p, h, t)
                c.bieu_cam(0.0, 1.0, "ngac_nhien")
            elif ng and ng[0] <= t <= ng[1]:      # vừa đi vừa ngoái lại, lo lắng
                u = t - ng[0]
                w = 2 * math.pi * 0.9 * u
                _di_bo(c, p, h, sd, dau=(0.05, 1.15 * math.sin(w)), xoan=0.45 * math.sin(w), ten=ten)
                c.bieu_cam(0.0, 0.0, "so_hai")
            else:
                _di_bo(c, p, h, sd, ten=ten)
        elif k == "xe":
            pts = s["path"]
            cum = dai_cum(pts)
            v = s["v"] if s["v"] is not None else cum[-1] / max(s["t1"] - s["t0"], 1e-3)
            sd = max(0.0, min(v * (t - s["t_go"]), cum[-1]))
            pos = diem(pts, sd, cum)
            h = heading_duong(pts, sd, cum)
            xe = XE[s["xe"]]
            xe.hien(True)
            _xe_pose(c, xe, (pos.x, pos.y, 0), h, sd, t)
        elif k == "doc":
            p = (s["p"][0], s["p"][1], 0.0)
            h = s["h"]
            fw = huong(h)
            rt = _rt(h)
            c.bieu_cam(0.5 + 0.5 * math.sin(t * 13), 0.0)
            if t >= s["ghi"]:
                u = t - s["ghi"]
                tl = Vector(p) + fw * 0.42 - rt * 0.05 + Vector((0, 0, 1.12))
                trr = Vector(p) + fw * 0.46 + rt * (0.12 + 0.07 * math.sin(u * 14)) + Vector((0, 0, 1.12 + 0.02 * math.sin(u * 9)))
                c.dat(p, h, chan=("g", (0, 0, 0, 0)), tay=("ik", tl, trr, Vector((0, 0, -1))), lean=0.30 + 0.02 * math.sin(2.2 * t), dau=(0.40, 0.0))
                c.bieu_cam(0.0, 0.0, "binh_thuong")
                want.add("so")
                so = VAT_PHU["so"]
                so.location = tl + Vector((0, 0.0, 0.02))
                so.rotation_euler = (1.0, 0, h)
                for j, o in enumerate(VAT_PHU["dong"]):
                    a = clamp01((u - 0.12 * j) / 0.7)
                    o.scale = (max(0.0001, 0.17 * a), 0.012, 0.004)
                    o.location = (-0.085 + 0.085 * a, 0.10 - 0.045 * j, 0.018)
                VAT_PHU["but"].location = trr + Vector((0, 0, 0.03))
                VAT_PHU["but"].rotation_euler = (0.6, 0.3, h)
            else:
                u = t - s["t0"]
                c.dat(p, h, chan=("g", (0, 0, 0, 0)), tay=("ik", None, Vector(s["muc"]), Vector((0, 0, -1))), lean=0.04,
                      dau=(0.04 * math.sin(u * 9), 0.0))
        elif k == "chi":
            p = (s["p"][0], s["p"][1], 0.0)
            _chi(c, p, s["h"], s["muc"], t, ten)
        elif k == "luong":
            _luong(c, s, t, ten)
        elif k == "khoa":
            p = (s["p"][0], s["p"][1], 0.0)
            m = Vector(s["mo"]) + Vector((0, 0.02 * math.sin(t * 8), 0))
            c.dat(p, s["h"], chan=("g", (0, 0, 0, 0)), tay=("ik", None, m, Vector((0, 0, -1))), lean=0.08, dau=(0.2, 0.0))
        elif k == "cam":
            p = (s["p"][0], s["p"][1], 0.0)
            h = s["h"]
            fw = huong(h)
            rt = _rt(h)
            nho = s.get("nho", False)
            u = t - s["t0"]
            if nho:     # khách nhìn bản đồ rồi nhìn đường
                tgtL = Vector(p) + fw * 0.28 + rt * (-0.12) + Vector((0, 0, 1.08))
                tgtR = Vector(p) + fw * 0.28 + rt * 0.12 + Vector((0, 0, 1.08))
                yaw = 0.7 * math.sin(2 * math.pi * 0.7 * u)
                c.dat(p, h, chan=("g", (0, 0, 0, 0)), tay=("ik", tgtL, tgtR, Vector((0, 0, -1))), lean=0.1, dau=(0.25 - 0.2 * abs(math.sin(2 * math.pi * 0.35 * u)), yaw))
                g = VAT_PHU["bk"]
                g.location = Vector(p) + fw * 0.34 + Vector((0, 0, 1.10))
                g.rotation_euler = (-0.5, 0, h)
                want.add("bk")
            else:       # Dương giơ bản đồ 1995 đối chiếu với bãi cỏ
                a = smooth(u / 1.0)
                tgtL = Vector(p) + fw * (0.30 + 0.25 * a) + rt * (-0.26) + Vector((0, 0, 1.0 + 0.30 * a))
                tgtR = Vector(p) + fw * (0.30 + 0.25 * a) + rt * 0.26 + Vector((0, 0, 1.0 + 0.30 * a))
                c.dat(p, h, chan=("g", (0, 0, 0, 0)), tay=("ik", tgtL, tgtR, Vector((0, 0, -1))), lean=0.04, dau=(-0.05, 0.0))
                g = VAT_PHU["bc"]
                g.location = Vector(p) + fw * (0.34 + 0.25 * a) + Vector((0, 0, 1.0 + 0.30 * a))
                g.rotation_euler = (0, 0, h)
                want.add("bc")
        elif k == "vay":
            p = (s["p"][0], s["p"][1], 0.0)
            h = s["h"]
            rt = _rt(h)
            fw = huong(h)
            tgt = Vector(p) + rt * (0.30 + 0.10 * math.sin(t * 16)) + fw * 0.08 + Vector((0, 0, 1.95))
            c.dat(p, h, chan=("g", (0.06, 0.05, -0.10, 0.10)), tay=("ik", None, tgt, Vector((0, 0, -1)) + rt * 0.5), lean=-0.03,
                  dau=(-0.1, 0.12 * math.sin(3 * t)), lac=0.6 * math.sin(2.2 * t), xoan=0.12 * math.sin(3 * t))
        elif k == "chinh":
            p = (s["p"][0], s["p"][1], 0.0)
            h = s["h"]
            rt = _rt(h)
            fw = huong(h)
            u = clamp01((t - s["t0"]) / max(s["t1"] - s["t0"], 1e-3))
            tl = Vector(p) + rt * (-0.30) + fw * 0.10 + Vector((0, 0, 0.80 + 0.05 * math.sin(t * 12)))
            tr = Vector(p) + rt * 0.40 + fw * 0.26 + Vector((0, 0, 0.98 + 0.03 * math.sin(t * 12)))
            c.dat(p, h, chan=("g", (0, 0, 0, 0)), tay=("ik", tl, tr, Vector((0, 0, -1))), lean=0.04, dau=(0.40 if u < 0.65 else -0.05, 0.0))
            c.bieu_cam(0.3 if u > 0.65 else 0.0, 0.0)
        elif k == "mang":
            pts = s["path"]
            cum = dai_cum(pts)
            v = cum[-1] / max(s["t1"] - s["t0"], 1e-3)
            sd = max(0.0, min(v * (t - s["t0"]), cum[-1]))
            pos = diem(pts, sd, cum)
            h = heading_duong(pts, sd, cum)
            fw = huong(h)
            rt = _rt(h)
            bc = Vector((pos.x, pos.y, 0)) + fw * 0.30 + Vector((0, 0, 1.00))
            tay = ("ik", bc - rt * 0.20, bc + rt * 0.20, Vector((0, 0, -1)))
            _di_bo(c, (pos.x, pos.y, 0), h, sd, dau=(0.12, 0.0), tay=tay, lean=-0.10, ten=ten)
            VAT_PHU["hop"][0].location = bc
            VAT_PHU["hop"][0].rotation_euler = (0, 0, h)
            VAT_PHU["hop"][1].location = bc + Vector((0, 0, 0.22))
            VAT_PHU["hop"][1].rotation_euler = (0, 0, h + 0.2)
            want.add("hop")
        elif k == "quanh":
            p = (s["p"][0], s["p"][1], 0.0)
            h = s["h"]
            fw = huong(h)
            rt = _rt(h)
            u = t - s["t0"]
            yaw = 0.95 * math.sin(2 * math.pi * 0.45 * u + 0.3)
            che = Vector(p) + rt * 0.12 + fw * 0.28 + Vector((0, 0, 1.60))     # tay che nắng nhìn xa
            c.dat(p, h, chan=("g", (0, 0, 0, 0)), tay=("ik", None, che, Vector((0, 0, -1)) + rt * 0.5), lean=0.04, dau=(0.05, yaw))
            c.bieu_cam(0.3, 0.4)
        elif k == "xom":
            p = (s["p"][0], s["p"][1], 0.0)
            h = s["h"]
            fw = huong(h)
            rt = _rt(h)
            u = t - s["t0"]
            sw = math.sin(2 * math.pi * 1.1 * u)
            fl = Vector(p) + rt * (-0.14) + fw * 0.10
            fr = Vector(p) + rt * 0.14 + fw * 0.10
            tach = 0.5 - 0.5 * math.cos(2 * math.pi * 0.8 * u)     # hai tay chụm lại rồi gạt cỏ sang hai bên
            tay_r = Vector(p) + fw * 0.56 + rt * (0.09 + 0.24 * tach) + Vector((0, 0, 0.12))
            tay_l = Vector(p) + fw * 0.56 - rt * (0.09 + 0.24 * tach) + Vector((0, 0, 0.12))
            c.dat(p, h, hz=0.31, lean=0.92, chan=("ik", fl, fr, fw), tay=("ik", tay_l, tay_r, Vector((0, 0, -1))), dau=(-0.08 + 0.04 * sw, 0.0))
            c.bieu_cam(0.0, 0.2)
            PTS["tay_xom"] = tay_r
        elif k == "keo":
            p = (s["p"][0], s["p"][1], 0.0)
            u = clamp01((t - s["u0"]) / max(s["u1"] - s["u0"], 1e-3))
            ky = tg.CUON if "y0" in tg.CUON else dict(x=0.0, y0=0.0, y1=-0.6, z=1.05)
            yc = ky["y0"] + (ky["y1"] - ky["y0"]) * smooth(u)
            fy = yc - 0.45 + 0.22
            dac_ta = s["c25"] <= t < s["c26"]                     # C25 đặc tả nhãn: tay lùi vào sau và dạng ra, không che chữ
            cao = 0.30 if dac_ta else 0.0
            lui, dang = (0.20, 0.24) if dac_ta else (0.0, 0.12)
            tgt_l = Vector((ky["x"] - dang, fy + lui, ky["z"] + cao))
            tgt_r = Vector((ky["x"] + dang, fy + lui, ky["z"] + cao))
            c.dat(p, 0.0, chan=("g", (0, 0, 0, 0)), tay=("ik", tgt_l, tgt_r, Vector((0, 0, -1))), lean=0.1 + 0.1 * u, dau=(0.15, 0.0))
            if t >= s["c25"]:
                c.bieu_cam(0.8, 0.8, "ngac_nhien")
        elif k == "ngoi":
            p = (s["p"][0], s["p"][1], 0.0)
            fw = huong(0.0)
            foot = [(p[0] - 0.13, p[1] + 0.42, 0.04), (p[0] + 0.13, p[1] + 0.42, 0.04)]
            mapc = Vector((p[0], p[1] + 0.80, 0.80))
            nh = s.get("nhan")
            if nh:        # C31: ngón tay gạch dưới nhãn "ĐƯỜNG DẪN HỒ"
                u = clamp01((t - nh[0]) / max(nh[1] - nh[0], 1e-3))
                ng = Vector((p[0] - 0.26 + 0.52 * u, p[1] + 0.91, 0.80))
                tay = ("ik", mapc + Vector((-0.40, 0.0, 0.0)), ng, Vector((0, 0, -1)))
                c.dat(p, 0.0, hz=0.50, lean=0.30, chan=("ik", foot[0], foot[1], fw), tay=tay, dau=(0.40, 0.0))
                PTS["dau_ngon"] = ng
            elif t >= s["c29"]:
                u = clamp01((t - s["c29"]) / max(s["c29e"] - s["c29"], 1e-3))
                ng = Vector((p[0] - 0.36 + 0.72 * u, p[1] + 0.81, 0.80))       # ngón tay chạy dọc con đường trên bản đồ
                tay = ("ik", mapc + Vector((-0.40, 0.0, 0.0)), ng, Vector((0, 0, -1)))
                c.dat(p, 0.0, hz=0.50, lean=0.30, chan=("ik", foot[0], foot[1], fw), tay=tay, dau=(0.38, 0.0))
                PTS["dau_ngon"] = ng
            elif t >= s["c28"]:
                a = smooth((t - s["c28"]) / 0.10)             # giật mình: ngả người ra sau, hai tay bật lên thủ trước ngực, vai rụt, đầu ngửa nhẹ
                run = 0.012 * math.sin(40 * t) * a
                tay = ("ik", Vector((p[0] - 0.30, p[1] + 0.62 - 0.34 * a, 0.78 + 0.36 * a + run)),
                       Vector((p[0] + 0.30, p[1] + 0.62 - 0.34 * a, 0.78 + 0.36 * a - run)), Vector((0, 0, -1)))
                c.dat(p, 0.0, hz=0.50, lean=0.30 - 0.44 * a, chan=("ik", foot[0], foot[1], fw), tay=tay, dau=(0.40 - 0.58 * a, 0.0), lac=0.0)
                c.bieu_cam(1.0 if a > 0.3 else 0.0, 1.0, "ngac_nhien")          # mắt mở to, miệng chữ O
            else:
                u = clamp01((t - s["c27"]) / 1.0)
                tay = ("ik", mapc + Vector((-0.4, 0.05, 0.0)), mapc + Vector((0.4, 0.05, 0.0)), Vector((0, 0, -1)))
                c.dat(p, 0.0, hz=0.50, lean=0.30, chan=("ik", foot[0], foot[1], fw), tay=tay, dau=(0.40, 0.0))
    for ten, xe in XE.items():
        hien = False
        for nm, ss in SEG.items():
            for x in ss:
                if x["t0"] <= t <= x["t1"]:
                    if x.get("xe") == ten:
                        hien = True
                    if nm == ten and x["k"] == "xe_do":
                        hien = True
                        xe.dat((x["p"][0], x["p"][1], 0.0), x["h"], 0.0, 0.0)
        xe.hien(hien)
    for nhom, objs in GR.items():
        on = nhom in want
        for o in objs:
            o.hide_render = not on
    if "so" not in want:
        VAT_PHU["but"].hide_render = True
    _phu(t)


def _phu(t):
    """Đạo cụ và hiệu ứng theo thời gian: cuộn giấy, nhà tan, con đường hiện ra, cỏ lay, bụi, tiền rơi, góc bản đồ sụt, trải bản đồ."""
    ky = tg.CUON
    if ky:
        t0, t1 = T("C24"), T("C25", 1)
        u = clamp01((t - t0) / (t1 - t0))
        ky["goc"].location = (ky["x"], ky["y0"] + (ky["y1"] - ky["y0"]) * smooth(u), ky["z"])
    # nhà gỗ cũ tan thành khối (C06): một đợt gọn từ mái xuống chân, mảnh cùng độ cao biến mất cùng lúc
    a, b = T("C06") + 0.35, T("C06", 1) - 0.35
    for o, delay in tg.NHA_CU:
        if "_s0" not in o:
            o["_s0"] = tuple(o.scale)
        sc0 = o["_s0"]
        u = (t - a) / (b - a)
        if "_z0" not in o:
            o["_z0"] = float(o.location.z)
        tre = clamp01(1.0 - o["_z0"] / 4.2) * 0.60 + delay * 0.06
        k = 0.0 if t < a else clamp01((u - tre) / 0.32)
        o.hide_render = k >= 1.0
        o.hide_viewport = k >= 1.0
        o.scale = tuple(x * (1 - k) for x in sc0)
    # con đường cũ: hiện dần từ trạm bơm ra hồ (C30), đầy đủ ở C32; cỏ ẩn đi
    ao = (T("C30") <= t < T("C30", 1)) or (T("C32") <= t < T("C32", 1))
    g = 1.0 if t >= T("C30", 1) else clamp01((t - T("C30")) / max(T("C30", 1) - T("C30"), 1e-3))
    g = smooth(g) if t < T("C30", 1) else 1.0
    R = tg.GIAY.get("R")
    if R is not None:
        R.location = (-30, 40 + 13 * g, 0.02)
        R.scale = (4, max(0.01, 26 * g), 0.08)
        for k, o in enumerate(tg.GIAY["vach"]):
            o.hide_render = not (ao and (41.5 + k * 2.5) <= 40 + 26 * g)
        for o in tg.AO:
            if o is R or o in tg.GIAY["vach"]:
                o.hide_render = not ao
            elif o in tg.GIAY["m"]:
                o.hide_render = not (ao and g > 0.25)
            else:
                o.hide_render = not ao
    PTS["dau_duong"] = Vector((-30, 40 + 26 * g, 0.8))
    for o in tg.CO:
        o.hide_render = ao
    hoang = bpy.data.objects.get("bai_hoang")       # đá, que, gốc cây của bãi hoang: không được nằm trên đường nhựa hồi tưởng
    if hoang is not None:
        hoang.hide_render = ao
    for i, piv in enumerate(tg.CO_PIV):      # cả bụi cỏ lay theo gió (từ C33 gió rõ hơn), mỗi bụi một pha
        ph = (i * 0.73) % 6.283
        a = 0.10 if t >= T("C33") - 0.05 else 0.04
        piv.rotation_euler = (a * math.sin(1.9 * t + ph), a * math.cos(1.6 * t + ph * 1.3), 0)
    # đất trần lộ ra dưới bàn tay gạt cỏ (C36)
    dt = tg.GIAY.get("dat_tran")
    if dt is not None:
        u = smooth((t - T("C36") - 0.1) / 1.0) if t >= T("C36") else 0.0
        dt.hide_render = u <= 0.0
        for i, o in enumerate(tg.GIAY.get("cuc_dat", [])):      # đất vụn hiện dần theo tay gạt
            o.hide_render = not (u > 0.08 + 0.03 * i)
        dt.scale = (max(0.001, 1.15 * u), max(0.001, 0.62 * u), 0.03)
        if u > 0.0:
            for o in tg.CO:
                if not o.name.startswith("bai_co"):
                    dx, dy = o["_gx"] + 30.0, o["_gy"] - 38.75
                    if (dx / (0.75 * u + 0.01)) ** 2 + (dy / (0.60 * u + 0.01)) ** 2 < 1.0:
                        o.hide_render = True
    if T("C36") <= t < T("C36", 1):        # dọn cỏ trong lối nhìn từ máy tới mặt và hai tay, không lá nào đâm ngang mặt
        for o in tg.CO:
            if not o.name.startswith("bai_co") and -31.0 < o["_gx"] < -28.5 and 38.15 < o["_gy"] < 41.0:
                o.hide_render = True
    # góc bản đồ treo tường bị "sụt" (C16)
    sut = tg.GIAY.get("sut")
    if sut is not None:
        u = clamp01((t - T("C16") - 0.4) / 0.9)
        s = smooth(u)
        sut.scale = (max(0.001, 0.5 * s), 0.04, max(0.001, 0.4 * s))
    # bản đồ 1995 trải ra (C27)
    b95 = tg.GIAY.get("b95")
    if b95 is not None:
        s = smooth((t - T("C27") - 0.05) / 0.9)
        b95.scale = (1.0, 0.04 + 0.96 * s, 1.0)
    # bụi bay: quanh nhà tan (C06) và quanh khe tủ (C24-C26)
    cxK, cyK = tg.PHONG["K"]
    wins = [(T("C06") + 0.3, T("C06", 1), (30.0, -34.0, 0.6), 3.2, 3.0, range(0, 24))]      # chỉ bụi ngoài trời quanh nhà tan; trong nhà không còn hạt bay
    bui = tg.GIAY.get("bui", [])
    for t0, t1, anc, r, hh, rg in wins:
        on = t0 <= t <= t1
        for i in rg:
            if i >= len(bui):
                continue
            o = bui[i]
            o.hide_render = not on
            if on:
                ph = (t - t0) * 0.35 + i * 0.137
                z = (ph % 1.0) * hh
                o.location = (anc[0] + math.cos(i * 2.4) * r * 0.5 + 0.1 * math.sin(t * 1.7 + i),
                              anc[1] + math.sin(i * 1.9) * r * 0.5 + 0.1 * math.cos(t * 1.3 + i * 2), anc[2] + z)
    # tiền rơi xuống bàn bảng lương (C09)
    lx, ly = tg.LUONG.get("x", -90.0), tg.LUONG.get("y", -60.0)
    gx = lx + 0.85                          # xấp dày của người áo vàng: tiền rơi xuống và xấp cao dần
    xap = tg.LUONG.get("xap", [])
    cao = 0.05 + 0.26 * smooth((t - T("C09") - 0.15) / 1.1)
    if len(xap) == 3:
        xap[2].scale = (0.30, 0.16, cao)
        xap[2].location = (gx, ly - 0.1, 0.81 + cao / 2)
    tien = tg.GIAY.get("tien", [])
    for k, o in enumerate(tien):
        ts = T("C09") + 0.10 + 0.11 * k
        if t < ts or t > T("C10"):
            o.hide_render = True
            continue
        o.hide_render = False
        land = 0.81 + cao + 0.01
        z = max(land, 2.4 - 0.5 * 9.8 * (t - ts) ** 2)
        o.location = (gx + 0.05 * math.sin(k * 2.1), ly - 0.1 + 0.03 * math.cos(k * 1.7), z)
        o.rotation_euler = (0.25 * math.sin(3 * (t - ts)) if z > land else 0.0, 0.2 * math.cos(2 * (t - ts)) if z > land else 0.0, 0.5 * k)
