"""Vẽ texture trang phục 2D hoạt hình (nét viền sắc, mảng phẳng, đường chỉ may) cho rig Dương, cùng tinh thần ve_mat_ro.py vẽ mặt.
KHÔNG dùng ảnh chụp PBR: mọi họa tiết do Pillow vẽ. Mỗi bộ gồm 12 ảnh khớp đúng từng mặt hộp của thân, tay, chân (tên giống bộ
thun_do_soc trong tai-nguyen/duong/trang_phuc): than_truoc/sau/ben, tay_truoc/sau/ben, chan_truoc_T/P, chan_sau, chan_ben_phai/trai, chan_day.
Mật độ 180 điểm ảnh / đơn vị rig ở mọi mặt (cùng mật độ để đường may, khuy, túi cân nhau giữa mặt trước, sau, bên).

Mẫu (hoa): gile_co_dien (gile ve chữ V lộ cổ áo trong, thắt lưng khóa đồng, túi nắp), ao_len_khuy (áo len cổ bẻ, nẹp khuy đồng, túi, bo gấu),
ao_choang_quy_toc (áo choàng kem viền chỉ vàng, đai khóa lớn, huy hiệu), ao_dan_lang (áo dài tay cổ, cúc, túi, dây thắt), ao_khoac_mo (áo khoác ngắn mở lộ áo trong).
Mẫu hiện đại (Tập 3, bản 4): varsity_hien_dai, hoodie_hien_dai, thun_tap_de, ao_thun_the_thao (xem hàm cùng tên).

Blender không có Pillow: duong_tuy_bien gọi dam_bao() để chạy file này bằng Python hệ thống (có Pillow) và lưu PNG vào
tai-nguyen/trang_phuc_ve/<mẫu>_<mã băm bảng màu>/ (đã .gitignore, sinh lại khi thiếu).
python ve_trang_phuc.py --thu          -> tờ mẫu thử của 5 mẫu (kiểm tra bằng mắt)
python ve_trang_phuc.py --json '{...}'  -> vẽ một bộ theo bảng màu JSON (do dam_bao gọi)
"""
import colorsys
import hashlib
import json
import os
import subprocess
import sys

D = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(D, "tai-nguyen", "trang_phuc_ve")
PHIEN_BAN = 4
SS = 3                                   # vẽ gấp 3 lần rồi thu nhỏ: nét mịn, sắc
KICH_THUOC = {
    "than_truoc": (720, 792), "than_sau": (720, 792), "than_ben": (360, 792),
    "tay_truoc": (334, 828), "tay_sau": (334, 828), "tay_ben": (360, 828),
    "chan_truoc_T": (352, 873), "chan_truoc_P": (352, 873), "chan_sau": (352, 873),
    "chan_ben_phai": (360, 873), "chan_ben_trai": (360, 873), "chan_day": (352, 356),
}
DA = (251, 198, 148)                     # da cũ: lookdev_ro đổi sang vàng ấm khi dựng
DONG = (201, 162, 74)
DONG_SANG = (240, 214, 126)
MAU_MAC_DINH = dict(trong="#D8CDAF", dai="#6B4426", dong="#C9A24A", khuy=(0, 1, 2, 3), kieu_giay="giay", bien=0)

# vị trí theo chiều cao thân (0 = vai, 1 = hông) dùng chung cho mọi mẫu: khớp khuy áo ông nội (z rig 8,6 / 8,0 / 7,4 / 6,8)
V_KHUY = (0.148, 0.284, 0.420, 0.557)
V_DAI = (0.615, 0.695)                   # thắt lưng
V_TUI = (0.735, 0.855)                   # túi hông
V_GAU = 0.925                            # đường gấu


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def toi(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def sang(c, k):
    return tuple(max(0, min(255, int(v + (255 - v) * k))) for v in c)


def hoa_sac(c, dh=0.0, ds=1.0, dv=1.0):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
    h = (h + dh) % 1.0
    return tuple(int(x * 255) for x in colorsys.hsv_to_rgb(h, max(0, min(1, s * ds)), max(0, min(1, v * dv))))


def vien(c):
    """Màu nét viền của một mảng màu: tối hơn và hơi lạnh."""
    return hoa_sac(toi(c, 0.5), 0.0, 1.0, 1.0)


class Tr:
    """Một mặt vẽ; toạ độ chuẩn hoá u (trái -> phải), v (trên -> dưới) trong 0..1; độ dày nét tính bằng điểm ảnh của ảnh cuối."""

    def __init__(self, ten, nen):
        from PIL import Image, ImageDraw
        self.ten = ten
        self.w, self.h = KICH_THUOC[ten]
        self.W, self.H = self.w * SS, self.h * SS
        self.im = Image.new("RGBA", (self.W, self.H), tuple(nen) + (255,))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def x(self, u):
        return u * self.W

    def y(self, v):
        return v * self.H

    def p(self, pt):
        return (pt[0] * self.W, pt[1] * self.H)

    def lw(self, px):
        return max(1, int(px * SS))

    def hcn(self, u0, v0, u1, v1, fill, nep=None, w=3):
        self.d.rectangle((self.x(u0), self.y(v0), self.x(u1), self.y(v1)), fill=tuple(fill) + (255,),
                         outline=tuple(nep) + (255,) if nep else None, width=self.lw(w))

    def bo(self, u0, v0, u1, v1, fill, nep=None, w=3, r=8):
        self.d.rounded_rectangle((self.x(u0), self.y(v0), self.x(u1), self.y(v1)), radius=r * SS, fill=tuple(fill) + (255,),
                                 outline=tuple(nep) + (255,) if nep else None, width=self.lw(w))

    def dg(self, pts, fill, nep=None, w=3):
        pp = [self.p(q) for q in pts]
        self.d.polygon(pp, fill=tuple(fill) + (255,))
        if nep:
            self.d.line(pp + [pp[0]], fill=tuple(nep) + (255,), width=self.lw(w), joint="curve")

    def duong(self, pts, mau, w=3):
        self.d.line([self.p(q) for q in pts], fill=tuple(mau) + (255,), width=self.lw(w), joint="curve")

    def dut(self, p0, p1, mau, w=2, net=9, cach=7):
        """Đường chỉ may đứt nét."""
        import math
        x0, y0 = self.p(p0)
        x1, y1 = self.p(p1)
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L / ((net + cach) * SS)))
        for i in range(n):
            a = i / n
            b = min(1.0, a + net * SS / L)
            self.d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b),
                        fill=tuple(mau) + (255,), width=self.lw(w))

    def tron(self, u, v, r, fill, nep=None, w=2):
        cx, cy, rr = self.x(u), self.y(v), r * SS
        self.d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=tuple(fill) + (255,),
                       outline=tuple(nep) + (255,) if nep else None, width=self.lw(w))

    def elip(self, u, v, ru, rv, fill, nep=None, w=2):
        self.d.ellipse((self.x(u - ru), self.y(v - rv), self.x(u + ru), self.y(v + rv)), fill=tuple(fill) + (255,),
                       outline=tuple(nep) + (255,) if nep else None, width=self.lw(w))

    def khuy(self, u, v, r=11, mau=DONG, lo=2):
        """Khuy tròn kim loại: viền tối, mặt sáng, vành lõm, điểm sáng và lỗ chỉ."""
        self.tron(u, v, r, mau, toi(mau, 0.45), 2)
        self.tron(u, v, r * 0.68, sang(mau, 0.16), toi(mau, 0.7), 1)
        cx, cy = self.x(u), self.y(v)
        rr = max(1.0, r * 0.1 * SS)
        for dx, dy in (((-0.22, 0.0), (0.22, 0.0)) if lo == 2 else ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2))):
            self.d.ellipse((cx + dx * r * SS - rr, cy + dy * r * SS - rr, cx + dx * r * SS + rr, cy + dy * r * SS + rr),
                           fill=toi(mau, 0.3) + (255,))
        hr = r * 0.16 * SS
        self.d.ellipse((cx - r * 0.42 * SS - hr, cy - r * 0.42 * SS - hr, cx - r * 0.42 * SS + hr, cy - r * 0.42 * SS + hr),
                       fill=sang(mau, 0.78) + (255,))

    def vet_khuy(self, u, v, r=10, mau=(60, 50, 40)):
        """Chỗ khuy đã rơi: chỉ khâu thừa hình chữ X."""
        cx, cy = self.x(u), self.y(v)
        a = r * 0.6 * SS
        for s in (-1, 1):
            self.d.line((cx - a, cy - s * a, cx + a, cy + s * a), fill=tuple(mau) + (255,), width=self.lw(2))
        self.d.line((cx - a * 1.3, cy + a * 1.6, cx - a * 0.4, cy + a * 2.4), fill=tuple(mau) + (255,), width=self.lw(2))

    def bong(self, kieu="than"):
        """Đổ bóng mềm: tối dần ra mép, vài nếp vải."""
        from PIL import Image, ImageChops, ImageDraw, ImageFilter
        m = Image.new("L", (self.W, self.H), 0)
        dm = ImageDraw.Draw(m)
        k = 0.05
        dm.rectangle((self.W * k, self.H * (k * 0.7), self.W * (1 - k), self.H * (1 - k * 0.7)), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(self.W * 0.045))
        toi_ = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        a = ImageChops.invert(m).point(lambda v: int(v * 0.30))
        toi_.putalpha(a)
        self.im = Image.alpha_composite(self.im, toi_)
        # nếp vải: vài vệt chéo mờ
        nep = Image.new("L", (self.W, self.H), 0)
        dn = ImageDraw.Draw(nep)
        for (a0, b0, a1, b1) in ((0.12, 0.30, 0.42, 0.40), (0.88, 0.30, 0.58, 0.41), (0.2, 0.62, 0.45, 0.56)):
            dn.line((self.W * a0, self.H * b0, self.W * a1, self.H * b1), fill=255, width=int(self.W * 0.035))
        nep = nep.filter(ImageFilter.GaussianBlur(self.W * 0.03)).point(lambda v: int(v * 0.16))
        t2 = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        t2.putalpha(nep)
        self.im = Image.alpha_composite(self.im, t2)
        self.d = ImageDraw.Draw(self.im, "RGBA")                   # ảnh đã đổi: vẽ tiếp sau bong() phải trỏ vào ảnh mới
        return self

    def xong(self):
        from PIL import Image
        return self.im.convert("RGB").resize((self.w, self.h), Image.LANCZOS)


# ------------------------------------------------------------ cổ tay, bàn tay, chân (dùng chung các mẫu)
def tay(P, ten, nep_tay=None, kieu="bo"):
    """Tay áo: màu tay, nếp, bo cổ tay có viền, bàn tay (da) ở 14% dưới."""
    A = hex_rgb(P["tay"])
    V = vien(A)
    t = Tr(ten, A)
    mep = nep_tay or sang(A, 0.18)
    # bo cổ tay
    c0, c1 = 0.715, 0.850
    cuff = toi(A, 0.86) if kieu == "bo" else sang(A, 0.10)
    t.hcn(0, c0, 1, c1, cuff, V, 3)
    t.duong([(0, c0 + 0.012), (1, c0 + 0.012)], mep, 2)
    t.duong([(0, c1 - 0.012), (1, c1 - 0.012)], mep, 2)
    if kieu == "len":
        for i in range(1, 9):
            t.duong([(i / 9, c0 + 0.016), (i / 9, c1 - 0.016)], toi(A, 0.72), 2)
    elif ten != "tay_sau":
        t.khuy(0.5, (c0 + c1) / 2, 8, hex_rgb(P["dong"]))
    t.dut((0.0, 0.03), (1.0, 0.03), toi(A, 0.7), 1.5)
    # bàn tay
    t.hcn(0, c1, 1, 1, DA, toi(DA, 0.6), 3)
    for u in (0.30, 0.50, 0.70):
        t.duong([(u, 0.93), (u, 1.0)], toi(DA, 0.78), 2)
    return t.bong("tay")


def chan(P, ten):
    """Quần tối (đường may túi, nếp ly, gấu có viền) và giày/bốt: đế đậm, dây buộc."""
    Q = hex_rgb(P["quan"])
    G = hex_rgb(P["giay"])
    bot = P.get("kieu_giay") == "bot"
    t = Tr(ten, Q)
    V = vien(Q)
    v_g = 0.71 if bot else 0.815                  # đường bắt đầu giày
    mep = sang(Q, 0.20)
    # nếp ly giữa ống + đường túi hai bên hông
    if ten in ("chan_truoc_T", "chan_truoc_P"):
        t.duong([(0.5, 0.10), (0.5, v_g - 0.05)], toi(Q, 0.8), 2)
        t.duong([(0.04, 0.045), (0.26, 0.15), (0.26, 0.20)], V, 2.5)
        t.duong([(0.96, 0.045), (0.74, 0.15), (0.74, 0.20)], V, 2.5)
    elif ten in ("chan_ben_phai", "chan_ben_trai"):
        t.duong([(0.50, 0.0), (0.50, v_g - 0.02)], V, 2.5)
        t.dut((0.46, 0.0), (0.46, v_g - 0.02), mep, 1.5)
    else:
        t.duong([(0.5, 0.0), (0.5, v_g - 0.04)], V, 2.5)
        t.bo(0.14, 0.12, 0.40, 0.20, toi(Q, 1.0), V, 2.5, 6)          # túi sau
        t.bo(0.60, 0.12, 0.86, 0.20, toi(Q, 1.0), V, 2.5, 6)
    # gấu quần gấp lên (cuff): hai nét viền + chỉ đứt
    h0, h1 = v_g - 0.050, v_g
    t.hcn(0, h0, 1, h1, toi(Q, 0.82), V, 3)
    t.duong([(0, h0 + 0.012), (1, h0 + 0.012)], mep, 2)
    t.dut((0.0, h1 - 0.014), (1.0, h1 - 0.014), toi(Q, 0.6), 1.5)
    # giày
    S = vien(G)
    t.hcn(0, v_g, 1, 1, G, S, 3)
    t.hcn(0, v_g, 1, v_g + 0.035, toi(G, 0.8), S, 2.5)           # miệng giày/bốt
    de0 = 0.935
    t.hcn(0, de0, 1, 1, toi(G, 0.32), toi(G, 0.2), 3)             # đế đậm
    t.duong([(0, de0 + 0.012), (1, de0 + 0.012)], sang(toi(G, 0.4), 0.15), 2)
    if ten in ("chan_truoc_T", "chan_truoc_P"):
        n = 4 if bot else 2
        y0 = v_g + 0.060
        dy = (de0 - 0.035 - y0) / max(1, n)
        for i in range(n + 1):
            y = y0 + dy * i
            t.tron(0.34, y, 6, sang(G, 0.5), S, 1.5)
            t.tron(0.66, y, 6, sang(G, 0.5), S, 1.5)
            if i < n:
                t.duong([(0.34, y), (0.66, y + dy)], hex_rgb("#E9E1C8"), 3)
                t.duong([(0.66, y), (0.34, y + dy)], hex_rgb("#E9E1C8"), 3)
        t.dg([(0.30, de0 - 0.05), (0.70, de0 - 0.05), (0.66, de0), (0.34, de0)], toi(G, 0.85), S, 2)    # mũi giày
    elif ten == "chan_sau":
        t.duong([(0.5, v_g + 0.04), (0.5, de0)], S, 3)
        t.bo(0.40, v_g + 0.05, 0.60, v_g + 0.11, toi(G, 0.8), S, 2, 4)         # quai kéo gót
    else:
        t.duong([(0.2, v_g + 0.07), (0.8, v_g + 0.10)], S, 2.5)
        t.dut((0.0, de0 - 0.02), (1.0, de0 - 0.02), sang(G, 0.3), 1.5)
    return t.bong("chan")


def day_chan(P):
    G = hex_rgb(P["giay"])
    de = toi(G, 0.30)
    t = Tr("chan_day", de)
    for i in range(1, 9):
        t.duong([(0.05, i / 9), (0.95, i / 9)], toi(de, 0.6), 3)
    t.hcn(0.0, 0.0, 1.0, 1.0, de, toi(de, 0.5), 4)
    for i in range(1, 9):
        t.duong([(0.1, i / 9), (0.9, i / 9)], toi(de, 0.6), 3)
    return t.bong("day")


def ve_phan_chan(P, kq):
    for ten in ("chan_truoc_T", "chan_truoc_P", "chan_sau", "chan_ben_phai", "chan_ben_trai"):
        kq[ten] = chan(P, ten).xong()
    kq["chan_day"] = day_chan(P).xong()


# ------------------------------------------------------------ thân: dải thắt lưng, túi, gấu
def dai_lung(t, P, mau_dai, khoa=None, rong=True):
    """Thắt lưng ngang thân; khoa = 'dong' vẽ khóa đồng ở giữa (mặt trước)."""
    B = hex_rgb(mau_dai)
    VB = vien(B)
    v0, v1 = V_DAI
    t.hcn(0, v0, 1, v1, B, VB, 3)
    t.dut((0.0, v0 + 0.012), (1.0, v0 + 0.012), sang(B, 0.3), 1.5)
    t.dut((0.0, v1 - 0.012), (1.0, v1 - 0.012), sang(B, 0.3), 1.5)
    if khoa == "dong":
        K = hex_rgb(P["dong"])
        t.bo(0.425, v0 - 0.012, 0.575, v1 + 0.012, K, toi(K, 0.45), 3, 6)
        t.bo(0.455, v0 + 0.010, 0.545, v1 - 0.010, toi(B, 0.9), toi(K, 0.45), 2.5, 3)
        t.duong([(0.50, v0 - 0.004), (0.50, v1 + 0.004)], K, 4)
        t.duong([(0.44, v0 + 0.002), (0.56, v0 + 0.002)], DONG_SANG, 2)
    elif khoa == "lon":
        K = hex_rgb(P["dong"])
        t.bo(0.385, v0 - 0.020, 0.615, v1 + 0.020, K, toi(K, 0.45), 3.5, 8)
        t.bo(0.425, v0 - 0.002, 0.575, v1 + 0.002, toi(K, 0.55), toi(K, 0.4), 2.5, 4)
        t.dg([(0.50, v0 + 0.005), (0.532, (v0 + v1) / 2), (0.50, v1 - 0.005), (0.468, (v0 + v1) / 2)], DONG_SANG, toi(K, 0.45), 2)


def tui_nap(t, P, u0, u1, ao, nep_nut=True):
    """Túi hông có nắp: nắp tối hơn, đường chỉ, khuy nhỏ."""
    v0, v1 = V_TUI
    V = vien(ao)
    t.bo(u0, v0, u1, v1, toi(ao, 0.95), V, 3, 5)
    t.bo(u0, v0, u1, v0 + (v1 - v0) * 0.50, toi(ao, 0.78), V, 3, 5)
    t.dut((u0 + 0.012, v0 + (v1 - v0) * 0.50 - 0.012), (u1 - 0.012, v0 + (v1 - v0) * 0.50 - 0.012), sang(ao, 0.25), 1.5)
    if nep_nut:
        t.khuy((u0 + u1) / 2, v0 + (v1 - v0) * 0.52, 7, hex_rgb(P["dong"]))


def tui_dap(t, P, u0, u1, v0, v1, ao, nap_tren=True):
    V = vien(ao)
    t.bo(u0, v0, u1, v1, toi(ao, 0.9), V, 3, 4)
    t.dut((u0 + 0.012, v0 + 0.015), (u1 - 0.012, v0 + 0.015), sang(ao, 0.25), 1.5)
    t.duong([(u0, v0 + 0.032), (u1, v0 + 0.032)], V, 2)


def gau(t, ao, v=V_GAU, kieu="vien"):
    V = vien(ao)
    t.hcn(0, v, 1, 1, toi(ao, 0.84), V, 3)
    t.duong([(0, v + 0.011), (1, v + 0.011)], sang(ao, 0.22), 2)
    t.dut((0.0, 0.5 * (v + 1) + 0.012), (1.0, 0.5 * (v + 1) + 0.012), sang(ao, 0.3), 1.5)


# ------------------------------------------------------------ MẪU 1: gile cổ điển (Dương Tập 2)
def gile_co_dien(P):
    kq = {}
    A = hex_rgb(P["ao"])
    V = vien(A)
    T = hex_rgb(P["trong"])
    VT = vien(T)
    # ---- trước: gile ve chữ V lộ áo trong + cổ áo
    t = Tr("than_truoc", T)
    t.dg([(0, 0), (0.29, 0), (0.50, 0.425), (0.50, 1), (0, 1)], A, V, 4)
    t.dg([(1, 0), (0.71, 0), (0.50, 0.425), (0.50, 1), (1, 1)], A, V, 4)
    t.duong([(0.305, 0.0), (0.50, 0.405)], sang(A, 0.30), 2.5)               # viền ve
    t.duong([(0.695, 0.0), (0.50, 0.405)], sang(A, 0.30), 2.5)
    t.elip(0.50, 0.0, 0.065, 0.055, DA, toi(DA, 0.6), 2)                      # cổ (da)
    t.dg([(0.285, 0.0), (0.44, 0.0), (0.48, 0.115), (0.40, 0.205), (0.335, 0.090)], sang(T, 0.18), VT, 3)       # cổ áo trong
    t.dg([(0.715, 0.0), (0.56, 0.0), (0.52, 0.115), (0.60, 0.205), (0.665, 0.090)], sang(T, 0.18), VT, 3)
    t.duong([(0.40, 0.205), (0.45, 0.14)], toi(T, 0.7), 2)
    t.duong([(0.60, 0.205), (0.55, 0.14)], toi(T, 0.7), 2)
    for v in (0.475, 0.545):
        t.khuy(0.5, v - 0.002, 9, hex_rgb(P["dong"]))
    t.dut((0.495, 0.43), (0.495, 0.60), sang(A, 0.3), 1.5)
    tui_nap(t, P, 0.095, 0.345, A)
    tui_nap(t, P, 0.655, 0.905, A)
    dai_lung(t, P, P["dai"], "dong")
    gau(t, A)
    kq["than_truoc"] = t.bong().xong()
    # ---- sau: cổ áo trong, đường sống lưng, đai sau
    t = Tr("than_sau", A)
    t.hcn(0.27, 0.0, 0.73, 0.075, sang(T, 0.18), VT, 3)
    t.duong([(0.5, 0.075), (0.5, 0.60)], V, 3)
    t.dut((0.485, 0.09), (0.485, 0.60), sang(A, 0.3), 1.5)
    t.duong([(0.20, 0.10), (0.30, 0.55)], V, 2)
    t.duong([(0.80, 0.10), (0.70, 0.55)], V, 2)
    dai_lung(t, P, P["dai"], None)
    t.hcn(0.44, V_DAI[0] - 0.01, 0.56, V_DAI[1] + 0.01, toi(hex_rgb(P["dai"]), 0.8), vien(hex_rgb(P["dai"])), 3)   # miếng chỉnh đai
    t.khuy(0.5, sum(V_DAI) / 2, 8, hex_rgb(P["dong"]))
    gau(t, A)
    kq["than_sau"] = t.bong().xong()
    # ---- bên
    t = Tr("than_ben", A)
    t.duong([(0.5, 0.0), (0.5, 0.94)], V, 2.5)
    t.dut((0.46, 0.0), (0.46, 0.92), sang(A, 0.3), 1.5)
    t.dg([(0.0, 0.0), (0.5, 0.0), (0.5, 0.06), (0.0, 0.03)], toi(T, 0.95), VT, 2)           # nách áo trong lộ ra
    dai_lung(t, P, P["dai"], None)
    gau(t, A)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        kq[ten] = tay(P, ten).xong()
    ve_phan_chan(P, kq)
    return kq


# ------------------------------------------------------------ MẪU 2: áo len khuy (ông nội)
def ao_len_khuy(P):
    kq = {}
    A = hex_rgb(P["ao"])
    V = vien(A)
    B = sang(A, 0.10)
    khuy = tuple(P.get("khuy", (0, 1, 2, 3)))
    DK = hex_rgb(P["dong"])

    def rib(t, v0, v1, u0=0.0, u1=1.0, n=40):
        t.hcn(u0, v0, u1, v1, toi(A, 0.86), V, 3)
        for i in range(1, n):
            u = u0 + (u1 - u0) * i / n
            t.duong([(u, v0 + 0.008), (u, v1 - 0.008)], toi(A, 0.72), 1.5)
    t = Tr("than_truoc", A)
    t.hcn(0.455, 0.075, 0.545, V_GAU, sang(A, 0.16), V, 3)                  # nẹp khuy
    t.dut((0.468, 0.09), (0.468, V_GAU - 0.01), toi(A, 0.7), 1.5)
    t.dut((0.532, 0.09), (0.532, V_GAU - 0.01), toi(A, 0.7), 1.5)
    t.elip(0.50, 0.0, 0.07, 0.05, DA, toi(DA, 0.6), 2)
    t.dg([(0.26, 0.0), (0.44, 0.0), (0.455, 0.12), (0.37, 0.205), (0.30, 0.08)], toi(A, 0.80), V, 3)      # cổ bẻ
    t.dg([(0.74, 0.0), (0.56, 0.0), (0.545, 0.12), (0.63, 0.205), (0.70, 0.08)], toi(A, 0.80), V, 3)
    t.duong([(0.37, 0.205), (0.42, 0.15)], sang(A, 0.2), 2)
    t.duong([(0.63, 0.205), (0.58, 0.15)], sang(A, 0.2), 2)
    for i, v in enumerate(V_KHUY):
        if i in khuy:
            t.khuy(0.50, v + 0.04, 11, DK)
        else:
            t.vet_khuy(0.50, v + 0.04, 10, toi(A, 0.45))
    tui_dap(t, P, 0.09, 0.34, 0.735, 0.865, A)
    tui_dap(t, P, 0.66, 0.91, 0.735, 0.865, A)
    dai_lung(t, P, "#3E2A1A", "dong")
    rib(t, 0.905, 1.0)
    kq["than_truoc"] = t.bong().xong()
    t = Tr("than_sau", A)
    t.hcn(0.20, 0.0, 0.80, 0.065, toi(A, 0.80), V, 3)
    t.duong([(0.5, 0.065), (0.5, 0.60)], V, 2.5)
    dai_lung(t, P, "#3E2A1A", None)
    rib(t, 0.905, 1.0)
    kq["than_sau"] = t.bong().xong()
    t = Tr("than_ben", A)
    t.duong([(0.5, 0.0), (0.5, 0.90)], V, 2.5)
    dai_lung(t, P, "#3E2A1A", None)
    rib(t, 0.905, 1.0, n=20)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        tt = tay(P, ten, kieu="len")
        kq[ten] = tt.xong()
    ve_phan_chan(P, kq)
    return kq


# ------------------------------------------------------------ MẪU 3: áo choàng quý tộc (Thị trưởng)
def ao_choang_quy_toc(P):
    kq = {}
    A = hex_rgb(P["ao"])
    V = vien(A)
    G = DONG
    GS = DONG_SANG
    VG = toi(G, 0.5)
    t = Tr("than_truoc", A)
    # hai vạt áo choàng, viền chỉ vàng chạy dọc hai bên đường giữa
    for u in (0.455, 0.545):
        t.duong([(u, 0.10), (u, 1.0)], G, 6)
        t.duong([(u + (0.008 if u > 0.5 else -0.008), 0.10), (u + (0.008 if u > 0.5 else -0.008), 1.0)], GS, 1.5)
    t.hcn(0.455, 0.10, 0.545, 1.0, sang(A, 0.04), None)
    for u in (0.455, 0.545):
        t.duong([(u, 0.10), (u, 1.0)], G, 6)
    t.elip(0.50, 0.0, 0.065, 0.05, DA, toi(DA, 0.6), 2)
    t.dg([(0.28, 0.0), (0.72, 0.0), (0.72, 0.105), (0.28, 0.105)], A, VG, 3)           # cổ đứng viền vàng
    t.hcn(0.28, 0.0, 0.72, 0.028, G, VG, 3)
    t.hcn(0.28, 0.078, 0.72, 0.105, G, VG, 3)
    for k in range(7):
        t.dg([(0.31 + k * 0.06, 0.042), (0.34 + k * 0.06, 0.053), (0.31 + k * 0.06, 0.064), (0.28 + k * 0.06, 0.053)], GS, VG, 1.5)
    # huy hiệu ngực trái: vòng vàng + ngôi sao + dải lụa
    t.tron(0.27, 0.26, 36, G, VG, 3)
    t.tron(0.27, 0.26, 26, toi(A, 0.62), VG, 2.5)
    import math
    pts = []
    for k in range(10):
        R = 24 if k % 2 == 0 else 10
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((0.27 + R * math.cos(a) / 720.0, 0.26 + R * math.sin(a) / 792.0))
    t.dg(pts, GS, VG, 2)
    t.dg([(0.245, 0.33), (0.27, 0.40), (0.295, 0.33)], toi(G, 0.85), VG, 2)
    # đường chỉ vàng ở vai và hai bên ngực
    t.dut((0.10, 0.12), (0.26, 0.12), G, 2)
    t.dut((0.74, 0.12), (0.90, 0.12), G, 2)
    t.duong([(0.06, 0.12), (0.06, 0.60)], sang(A, 0.0), 1)
    dai_lung(t, P, "#C9A24A", "lon")
    t.hcn(0, 0.925, 1, 1.0, G, VG, 3)
    for k in range(18):
        t.dg([(0.03 + k * 0.055, 0.962), (0.056 + k * 0.055, 0.945), (0.082 + k * 0.055, 0.962), (0.056 + k * 0.055, 0.980)], GS, VG, 1.5)
    kq["than_truoc"] = t.bong().xong()
    t = Tr("than_sau", A)
    for u in (0.04, 0.5, 0.96):
        t.duong([(u, 0.10), (u, 1.0)], G, 6 if u == 0.5 else 4)
    t.hcn(0.28, 0.0, 0.72, 0.075, G, VG, 3)
    t.dg([(0.30, 0.075), (0.70, 0.075), (0.5, 0.20)], toi(A, 0.9), VG, 3)               # nếp mũ áo choàng sau lưng
    dai_lung(t, P, "#C9A24A", None)
    t.hcn(0, 0.925, 1, 1.0, G, VG, 3)
    for k in range(18):
        t.dg([(0.03 + k * 0.055, 0.962), (0.056 + k * 0.055, 0.945), (0.082 + k * 0.055, 0.962), (0.056 + k * 0.055, 0.980)], GS, VG, 1.5)
    kq["than_sau"] = t.bong().xong()
    t = Tr("than_ben", A)
    t.duong([(0.08, 0.0), (0.08, 0.92)], G, 5)
    t.duong([(0.92, 0.0), (0.92, 0.92)], G, 5)
    dai_lung(t, P, "#C9A24A", None)
    t.hcn(0, 0.925, 1, 1.0, G, VG, 3)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        a = Tr(ten, A)
        a.hcn(0, 0.0, 1, 0.045, G, VG, 3)                                        # cầu vai viền vàng
        a.hcn(0, 0.70, 1, 0.80, G, VG, 3)
        a.duong([(0, 0.75), (1, 0.75)], GS, 2)
        a.hcn(0, 0.80, 1, 0.855, toi(A, 0.88), V, 3)
        a.hcn(0, 0.855, 1, 1, DA, toi(DA, 0.6), 3)
        for u in (0.30, 0.50, 0.70):
            a.duong([(u, 0.93), (u, 1.0)], toi(DA, 0.78), 2)
        kq[ten] = a.bong("tay").xong()
    ve_phan_chan(P, kq)
    return kq


# ------------------------------------------------------------ MẪU 4: áo dân làng (dài tay, cổ, cúc, túi, dây thắt)
def ao_dan_lang(P):
    kq = {}
    A = hex_rgb(P["ao"])
    V = vien(A)
    T = hex_rgb(P["trong"])
    bien = int(P.get("bien", 0)) % 4
    DK = hex_rgb(P["dong"])
    day = hex_rgb(P["dai"])
    t = Tr("than_truoc", A)
    # cổ áo: tròn (0,1) hoặc đứng (2,3), nẹp cúc ngắn
    t.elip(0.50, 0.0, 0.085, 0.062, DA, toi(DA, 0.6), 2)
    if bien in (0, 1):
        t.dg([(0.30, 0.0), (0.42, 0.0), (0.47, 0.075), (0.40, 0.135), (0.33, 0.07)], sang(A, 0.2), V, 3)
        t.dg([(0.70, 0.0), (0.58, 0.0), (0.53, 0.075), (0.60, 0.135), (0.67, 0.07)], sang(A, 0.2), V, 3)
    else:
        t.hcn(0.34, 0.0, 0.66, 0.075, sang(A, 0.2), V, 3)
        t.hcn(0.34, 0.052, 0.66, 0.075, toi(A, 0.85), V, 2.5)
    t.duong([(0.50, 0.065), (0.50, 0.33)], V, 2.5)
    t.dut((0.485, 0.08), (0.485, 0.33), sang(A, 0.3), 1.5)
    for v in (0.14, 0.22, 0.30):
        t.khuy(0.50, v, 8, DK if bien % 2 == 0 else sang(A, 0.5))
    # túi áo ngực trái (nhìn từ trước) và túi hông phải
    tui_dap(t, P, 0.12, 0.34, 0.22 if bien < 2 else 0.30, 0.34 if bien < 2 else 0.42, A)
    tui_dap(t, P, 0.66, 0.90, V_TUI[0], V_TUI[1], A)
    tui_dap(t, P, 0.10, 0.34, V_TUI[0], V_TUI[1], A)
    # dây thắt lưng có nút thắt và hai đầu dây
    v0, v1 = V_DAI[0] + 0.012, V_DAI[1] - 0.012
    t.hcn(0, v0, 1, v1, day, vien(day), 3)
    t.dut((0.0, (v0 + v1) / 2), (1.0, (v0 + v1) / 2), sang(day, 0.3), 1.5)
    t.tron(0.50, (v0 + v1) / 2, 17, day, vien(day), 3)
    t.duong([(0.50, v1), (0.43, v1 + 0.09)], day, 7)
    t.duong([(0.50, v1), (0.57, v1 + 0.10)], day, 7)
    gau(t, A)
    kq["than_truoc"] = t.bong().xong()
    t = Tr("than_sau", A)
    t.hcn(0.30, 0.0, 0.70, 0.065, sang(A, 0.2), V, 3)
    t.duong([(0.5, 0.065), (0.5, 0.60)], V, 2.5)
    t.hcn(0, V_DAI[0] + 0.012, 1, V_DAI[1] - 0.012, day, vien(day), 3)
    gau(t, A)
    kq["than_sau"] = t.bong().xong()
    t = Tr("than_ben", A)
    t.duong([(0.5, 0.0), (0.5, 0.92)], V, 2.5)
    t.hcn(0, V_DAI[0] + 0.012, 1, V_DAI[1] - 0.012, day, vien(day), 3)
    gau(t, A)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        kq[ten] = tay(P, ten, kieu="bo" if bien % 2 == 0 else "len").xong()
    ve_phan_chan(P, kq)
    return kq


# ------------------------------------------------------------ MẪU 5: áo khoác ngắn mở (lộ áo trong, ve áo, túi nắp, dây thắt)
def ao_khoac_mo(P):
    kq = {}
    A = hex_rgb(P["ao"])
    V = vien(A)
    T = hex_rgb(P["trong"])
    VT = vien(T)
    DK = hex_rgb(P["dong"])
    day = hex_rgb(P["dai"])
    bien = int(P.get("bien", 0)) % 4
    t = Tr("than_truoc", T)
    mo = 0.43                                           # nửa độ mở của áo khoác ở ngực
    t.dg([(0, 0), (0.5 - mo * 0.6, 0), (0.5 - 0.075, 0.70), (0.5 - 0.075, 1), (0, 1)], A, V, 4)
    t.dg([(1, 0), (0.5 + mo * 0.6, 0), (0.5 + 0.075, 0.70), (0.5 + 0.075, 1), (1, 1)], A, V, 4)
    t.elip(0.50, 0.0, 0.08, 0.06, DA, toi(DA, 0.6), 2)
    t.dg([(0.5 - mo * 0.6, 0), (0.5 - 0.10, 0), (0.5 - 0.15, 0.14), (0.5 - mo * 0.6 + 0.03, 0.20)], toi(A, 0.78), V, 3)    # ve áo
    t.dg([(0.5 + mo * 0.6, 0), (0.5 + 0.10, 0), (0.5 + 0.15, 0.14), (0.5 + mo * 0.6 - 0.03, 0.20)], toi(A, 0.78), V, 3)
    t.duong([(0.5 - 0.10, 0.0), (0.5 - 0.075, 0.70)], sang(A, 0.3), 2.5)
    t.duong([(0.5 + 0.10, 0.0), (0.5 + 0.075, 0.70)], sang(A, 0.3), 2.5)
    for v in (0.16, 0.30, 0.44):                                    # cúc áo trong
        t.tron(0.50, v, 7, sang(T, 0.4), VT, 2)
    t.duong([(0.5, 0.06), (0.5, 0.60)], toi(T, 0.8), 2)
    if bien >= 2:
        t.dut((0.0, 0.10), (0.30, 0.10), sang(A, 0.3), 1.5)
    tui_nap(t, P, 0.08, 0.31, A, nep_nut=False)
    tui_nap(t, P, 0.69, 0.92, A, nep_nut=False)
    v0, v1 = V_DAI[0] + 0.012, V_DAI[1] - 0.012
    t.hcn(0, v0, 1, v1, day, vien(day), 3)
    t.dut((0.0, (v0 + v1) / 2), (1.0, (v0 + v1) / 2), sang(day, 0.3), 1.5)
    t.tron(0.50, (v0 + v1) / 2, 15, day, vien(day), 3)
    t.duong([(0.50, v1), (0.455, v1 + 0.09)], day, 7)
    t.duong([(0.50, v1), (0.545, v1 + 0.10)], day, 7)
    gau(t, A)
    t.hcn(0.425, V_GAU, 0.575, 1.0, toi(T, 0.82), VT, 3)
    kq["than_truoc"] = t.bong().xong()
    t = Tr("than_sau", A)
    t.hcn(0.30, 0.0, 0.70, 0.075, sang(T, 0.1), VT, 3)
    t.duong([(0.5, 0.075), (0.5, 0.60)], V, 3)
    t.duong([(0.5, 0.60), (0.5, 0.925)], V, 3)
    t.hcn(0, v0, 1, v1, day, vien(day), 3)
    gau(t, A)
    kq["than_sau"] = t.bong().xong()
    t = Tr("than_ben", A)
    t.duong([(0.5, 0.0), (0.5, 0.92)], V, 2.5)
    t.dut((0.46, 0.0), (0.46, 0.92), sang(A, 0.3), 1.5)
    t.hcn(0, v0, 1, v1, day, vien(day), 3)
    gau(t, A)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        kq[ten] = tay(P, ten, kieu="bo").xong()
    ve_phan_chan(P, kq)
    return kq


# ------------------------------------------------------------ 4 MẪU HIỆN ĐẠI (Tập 3): mảng màu phẳng sạch, nét viền mảnh, ít chi tiết thừa
def rib_dung(t, A, v0, v1, u0=0.0, u1=1.0, n=40, mau=None):
    """Bo gấu / bo tay dạng gân dọc."""
    B = mau or toi(A, 0.86)
    t.hcn(u0, v0, u1, v1, B, vien(A), 3)
    for i in range(1, n):
        u = u0 + (u1 - u0) * i / n
        t.duong([(u, v0 + 0.008), (u, v1 - 0.008)], toi(B, 0.84), 1.5)


def soc_ngang(t, v, day, mau, u0=0.0, u1=1.0):
    t.hcn(u0, v, u1, v + day, mau, None, 1)


def tay_gon(P, ten, bo=None, soc=None, gan=False):
    """Tay áo hiện đại: bo cổ tay phẳng (hoặc gân), không khuy đồng; soc = màu 2 sọc trên bo."""
    t = tay(P, ten, kieu="len" if gan else "bo")
    c0, c1 = 0.715, 0.850
    if bo is not None:
        B = hex_rgb(bo)
        t.hcn(0, c0, 1, c1, B, vien(B), 3)                         # che khuy đồng của mẫu tay chung
        if gan:
            for i in range(1, 9):
                t.duong([(i / 9, c0 + 0.016), (i / 9, c1 - 0.016)], toi(B, 0.80), 2)
        if soc is not None:
            for v in (c0 + 0.028, c0 + 0.072):
                t.hcn(0, v, 1, v + 0.018, hex_rgb(soc), None, 1)
    return t


def bam_trang(t, u, v, r=9):
    """Cúc bấm trắng: vành mờ, mặt trắng, điểm sáng."""
    W = (246, 248, 250)
    t.tron(u, v, r, W, toi(W, 0.62), 2)
    t.tron(u, v, r * 0.55, toi(W, 0.93), toi(W, 0.8), 1)


# ---- MẪU 6: áo khoác bóng chày / streetwear (thân một màu, tay màu khác, hàng cúc bấm trắng, bo viền 2 sọc)
def varsity_hien_dai(P):
    kq = {}
    A = hex_rgb(P["ao"])
    S = hex_rgb(P["tay"])
    V = vien(A)
    VS = vien(S)
    t = Tr("than_truoc", A)
    t.elip(0.50, 0.0, 0.085, 0.062, DA, toi(DA, 0.6), 2)                     # cổ (da)
    t.hcn(0.285, 0.0, 0.715, 0.078, S, VS, 3)                                # cổ đứng bo
    soc_ngang(t, 0.022, 0.011, A, 0.285, 0.715)
    soc_ngang(t, 0.048, 0.011, A, 0.285, 0.715)
    t.elip(0.50, 0.0, 0.07, 0.05, DA, toi(DA, 0.6), 2)                       # mở cổ phía trong
    t.duong([(0.50, 0.078), (0.50, V_GAU)], V, 2.5)                          # nẹp cúc
    t.dut((0.485, 0.09), (0.485, V_GAU - 0.01), sang(A, 0.28), 1.5)
    for v in (0.17, 0.30, 0.43, 0.56, 0.69, 0.82):
        bam_trang(t, 0.50, v)
    for s in (-1, 1):                                                        # hai túi cơi xéo
        u0, u1 = (0.60, 0.88) if s > 0 else (0.12, 0.40)
        t.dg([(u0, 0.745), (u1, 0.745), (u1, 0.84), (u0, 0.84)] if False else
             ([(u0, 0.735), (u1, 0.775), (u1, 0.835), (u0, 0.795)] if s > 0 else [(u0, 0.775), (u1, 0.735), (u1, 0.795), (u0, 0.835)]),
             toi(A, 0.93), V, 3)
    t.hcn(0, 0.925, 1, 1.0, S, VS, 3)                                        # bo gấu + 2 sọc
    soc_ngang(t, 0.943, 0.011, A)
    soc_ngang(t, 0.968, 0.011, A)
    kq["than_truoc"] = t.bong().xong()
    t = Tr("than_sau", A)
    t.hcn(0.285, 0.0, 0.715, 0.070, S, VS, 3)
    soc_ngang(t, 0.020, 0.011, A, 0.285, 0.715)
    soc_ngang(t, 0.043, 0.011, A, 0.285, 0.715)
    t.duong([(0.5, 0.070), (0.5, V_GAU)], V, 2.5)
    t.duong([(0.0, 0.21), (1.0, 0.21)], V, 2)                                # đường nối vai sau
    t.dut((0.0, 0.225), (1.0, 0.225), sang(A, 0.28), 1.5)
    t.hcn(0, 0.925, 1, 1.0, S, VS, 3)
    soc_ngang(t, 0.943, 0.011, A)
    soc_ngang(t, 0.968, 0.011, A)
    kq["than_sau"] = t.bong().xong()
    t = Tr("than_ben", A)
    t.duong([(0.5, 0.0), (0.5, V_GAU)], V, 2.5)
    t.dut((0.46, 0.0), (0.46, V_GAU - 0.02), sang(A, 0.28), 1.5)
    t.hcn(0, 0.925, 1, 1.0, S, VS, 3)
    soc_ngang(t, 0.943, 0.011, A)
    soc_ngang(t, 0.968, 0.011, A)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        kq[ten] = tay_gon(P, ten, bo=P["tay"], soc=P["ao"]).xong()
    ve_phan_chan(P, kq)
    return kq


# ---- MẪU 7: hoodie (túi kangaroo, mũ + 2 dây rút trắng, bo gấu và cổ tay)
def hoodie_hien_dai(P):
    kq = {}
    A = hex_rgb(P["ao"])
    V = vien(A)
    D = hex_rgb(P["trong"])                                                  # màu dây rút
    mu = toi(A, 0.84)
    t = Tr("than_truoc", A)
    t.dg([(0.20, 0.0), (0.80, 0.0), (0.72, 0.105), (0.60, 0.165), (0.50, 0.178), (0.40, 0.165), (0.28, 0.105)], mu, V, 3)    # viền mũ
    t.dg([(0.34, 0.0), (0.66, 0.0), (0.61, 0.075), (0.50, 0.108), (0.39, 0.075)], DA, toi(DA, 0.6), 2)                          # cổ lộ ra
    t.dg([(0.30, 0.0), (0.70, 0.0), (0.64, 0.10), (0.50, 0.135), (0.36, 0.10)], mu, V, 2.5)
    t.dg([(0.34, 0.0), (0.66, 0.0), (0.61, 0.075), (0.50, 0.108), (0.39, 0.075)], toi(A, 0.45), toi(A, 0.35), 2)
    for s in (-1, 1):                                                        # dây rút: sợi trắng + đầu bịt
        u = 0.5 + s * 0.085
        t.duong([(u, 0.14), (u + s * 0.01, 0.335)], D, 7)
        t.duong([(u, 0.14), (u + s * 0.01, 0.335)], toi(D, 0.8), 1.5)
        t.bo(u + s * 0.01 - 0.014, 0.325, u + s * 0.01 + 0.014, 0.375, toi(D, 0.7), toi(D, 0.5), 2, 4)
        t.tron(u, 0.135, 7, toi(A, 0.5), toi(A, 0.4), 2)                     # lỗ xỏ dây
    t.dg([(0.10, 0.665), (0.90, 0.665), (0.82, 0.905), (0.18, 0.905)], toi(A, 0.93), V, 3)             # túi kangaroo
    t.duong([(0.10, 0.665), (0.205, 0.78)], V, 2.5)
    t.duong([(0.90, 0.665), (0.795, 0.78)], V, 2.5)
    t.dut((0.12, 0.682), (0.88, 0.682), sang(A, 0.28), 1.5)
    rib_dung(t, A, 0.925, 1.0)
    kq["than_truoc"] = t.bong().xong()
    t = Tr("than_sau", A)
    t.dg([(0.14, 0.0), (0.86, 0.0), (0.90, 0.17), (0.74, 0.35), (0.26, 0.35), (0.10, 0.17)], mu, V, 3)  # mũ buông sau lưng
    t.dut((0.18, 0.02), (0.82, 0.02), sang(mu, 0.28), 1.5)
    t.duong([(0.50, 0.35), (0.50, V_GAU)], V, 2.5)
    t.duong([(0.34, 0.35), (0.66, 0.35)], V, 2)
    rib_dung(t, A, 0.925, 1.0)
    kq["than_sau"] = t.bong().xong()
    t = Tr("than_ben", A)
    t.duong([(0.5, 0.0), (0.5, V_GAU)], V, 2.5)
    t.dut((0.46, 0.0), (0.46, V_GAU - 0.02), sang(A, 0.28), 1.5)
    rib_dung(t, A, 0.925, 1.0, n=20)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        kq[ten] = tay_gon(P, ten, bo=toi(A, 0.86) if False else "#%02X%02X%02X" % toi(A, 0.86), gan=True).xong()
    ve_phan_chan(P, kq)
    return kq


# ---- MẪU 8: áo trong sáng + tạp dề dài (dây đeo cổ, dây eo, túi trước to)
def thun_tap_de(P):
    kq = {}
    A = hex_rgb(P["ao"])                                                     # màu tạp dề
    T = hex_rgb(P["trong"])                                                  # áo trong
    V = vien(A)
    VT = vien(T)
    t = Tr("than_truoc", T)
    t.elip(0.50, 0.0, 0.105, 0.072, sang(T, 0.0), VT, 2)                    # cổ tròn áo trong
    t.elip(0.50, 0.0, 0.075, 0.050, DA, toi(DA, 0.6), 2)
    t.dg([(0.24, 0.15), (0.76, 0.15), (0.80, 0.62), (0.80, 1.0), (0.20, 1.0), (0.20, 0.62)], A, V, 4)   # yếm tạp dề
    for s in (-1, 1):                                                        # dây đeo cổ
        x0, x1 = (0.24, 0.33) if s < 0 else (0.67, 0.76)
        t.dg([(x0, 0.15), (x1, 0.15), (0.5 + s * 0.07, 0.0), (0.5 + s * 0.13, 0.0)], toi(A, 0.88), V, 2.5)
    t.hcn(0.20, 0.60, 0.80, 0.665, toi(A, 0.80), V, 3)                       # dây eo
    t.dut((0.21, 0.632), (0.79, 0.632), sang(A, 0.30), 1.5)
    t.bo(0.285, 0.70, 0.715, 0.90, toi(A, 0.90), V, 3.5, 10)                 # túi trước to
    t.dut((0.30, 0.722), (0.70, 0.722), sang(A, 0.30), 1.5)
    t.duong([(0.50, 0.722), (0.50, 0.90)], V, 2)
    t.dut((0.21, 0.955), (0.79, 0.955), sang(A, 0.30), 1.5)
    kq["than_truoc"] = t.bong().xong()
    t = Tr("than_sau", T)
    t.hcn(0.30, 0.0, 0.70, 0.06, sang(T, 0.0), VT, 3)
    t.duong([(0.36, 0.0), (0.64, 0.60)], A, 22)                              # dây đeo chéo sau lưng
    t.duong([(0.64, 0.0), (0.36, 0.60)], A, 22)
    t.hcn(0.0, 0.60, 1.0, 0.665, toi(A, 0.80), V, 3)
    t.dg([(0.50, 0.632), (0.36, 0.585), (0.33, 0.70)], A, V, 3)               # nơ dây eo
    t.dg([(0.50, 0.632), (0.64, 0.585), (0.67, 0.70)], A, V, 3)
    t.dg([(0.47, 0.64), (0.53, 0.64), (0.55, 0.80), (0.50, 0.77), (0.45, 0.80)], toi(A, 0.88), V, 3)
    kq["than_sau"] = t.bong().xong()
    t = Tr("than_ben", T)
    for u0, u1 in ((0.0, 0.10), (0.90, 1.0)):
        t.hcn(u0, 0.15, u1, 1.0, A, V, 3)
    t.hcn(0, 0.60, 1, 0.665, toi(A, 0.80), V, 3)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        kq[ten] = tay_gon(P, ten, bo=P["tay"]).xong()
    ve_phan_chan(P, kq)
    return kq


# ---- MẪU 9: áo thun thể thao (cổ tròn, vai raglan tương phản, 2 sọc ngang ngực)
def ao_thun_the_thao(P):
    kq = {}
    A = hex_rgb(P["ao"])
    S = hex_rgb(P["tay"])                                                    # màu phối vai / sọc
    V = vien(A)
    VS = vien(S)
    yoke = [(0, 0), (1, 0), (1, 0.215), (0.80, 0.245), (0.68, 0.155), (0.32, 0.155), (0.20, 0.245), (0, 0.215)]
    t = Tr("than_truoc", A)
    t.dg(yoke, S, VS, 3)
    t.elip(0.50, 0.0, 0.115, 0.080, S, VS, 3)                                # cổ tròn bo
    t.elip(0.50, 0.0, 0.078, 0.052, DA, toi(DA, 0.6), 2)
    for v in (0.395, 0.470):                                                 # 2 sọc thể thao
        t.hcn(0, v, 1, v + 0.040, S, None, 1)
    t.duong([(0, 0.395), (1, 0.395)], VS, 1.5)
    t.duong([(0, 0.510), (1, 0.510)], VS, 1.5)
    t.dut((0.0, V_GAU - 0.012), (1.0, V_GAU - 0.012), sang(A, 0.0) if False else toi(A, 0.82), 1.5)
    gau(t, A)
    kq["than_truoc"] = t.bong().xong()
    t = Tr("than_sau", A)
    t.dg([(0, 0), (1, 0), (1, 0.20), (0.8, 0.23), (0.2, 0.23), (0, 0.20)], S, VS, 3)
    t.hcn(0.30, 0.0, 0.70, 0.055, toi(S, 0.86), VS, 3)
    for v in (0.395, 0.470):
        t.hcn(0, v, 1, v + 0.040, S, None, 1)
    t.duong([(0.5, 0.23), (0.5, V_GAU)], V, 2.5)
    gau(t, A)
    kq["than_sau"] = t.bong().xong()
    t = Tr("than_ben", A)
    t.hcn(0, 0.0, 1, 0.20, S, VS, 3)
    for v in (0.395, 0.470):
        t.hcn(0, v, 1, v + 0.040, S, None, 1)
    t.duong([(0.5, 0.20), (0.5, V_GAU)], V, 2.5)
    gau(t, A)
    kq["than_ben"] = t.bong().xong()
    for ten in ("tay_truoc", "tay_sau", "tay_ben"):
        kq[ten] = tay_gon(P, ten, bo=P["tay"], soc=P["ao"]).xong()
    ve_phan_chan(P, kq)
    return kq


MAU = {"gile_co_dien": gile_co_dien, "ao_len_khuy": ao_len_khuy, "ao_choang_quy_toc": ao_choang_quy_toc,
       "ao_dan_lang": ao_dan_lang, "ao_khoac_mo": ao_khoac_mo,
       "varsity_hien_dai": varsity_hien_dai, "hoodie_hien_dai": hoodie_hien_dai, "thun_tap_de": thun_tap_de,
       "ao_thun_the_thao": ao_thun_the_thao}


def bang_day_du(bang):
    """Điền màu mặc định: tay = ao, giay..."""
    P = dict(MAU_MAC_DINH)
    P.update({k: v for k, v in bang.items() if v is not None})
    P.setdefault("tay", P["ao"])
    if not P.get("tay"):
        P["tay"] = P["ao"]
    return P


def ma_bang(hoa, bang):
    P = bang_day_du(bang)
    s = json.dumps([PHIEN_BAN, hoa, sorted((k, list(v) if isinstance(v, tuple) else v) for k, v in P.items())], sort_keys=True)
    return "%s_%s" % (hoa, hashlib.sha1(s.encode("utf-8")).hexdigest()[:10])


def ve(hoa, bang, thu_muc):
    """Vẽ 12 ảnh của bộ `hoa` theo `bang` màu vào `thu_muc` (cần Pillow)."""
    P = bang_day_du(bang)
    kq = MAU[hoa](P)
    os.makedirs(thu_muc, exist_ok=True)
    for ten, im in kq.items():
        im.save(os.path.join(thu_muc, ten + ".png"), optimize=True)
    return thu_muc


def tim_python_pillow():
    """Python hệ thống có Pillow (Blender không có): biến môi trường PYTHON_PILLOW, rồi vài chỗ thường gặp."""
    ung = [os.environ.get("PYTHON_PILLOW", "")]
    ung += [os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Python", v, "python.exe") for v in ("Python313", "Python312", "Python311")]
    ung += ["python3", "python"]
    for c in ung:
        if not c:
            continue
        try:
            r = subprocess.run([c, "-c", "import PIL"], capture_output=True, timeout=30)
            if r.returncode == 0:
                return c
        except Exception:
            continue
    raise RuntimeError("không tìm thấy Python có Pillow; đặt PYTHON_PILLOW=<đường dẫn python.exe>")


def dam_bao(hoa, bang):
    """Gọi từ Blender: bảo đảm 12 ảnh của bộ đã có, chưa có thì chạy file này bằng Python hệ thống. Trả về thư mục ảnh."""
    ten = ma_bang(hoa, bang)
    thu_muc = os.path.join(GOC, ten)
    if os.path.exists(os.path.join(thu_muc, "than_truoc.png")) and len(os.listdir(thu_muc)) >= 12:
        return thu_muc
    os.makedirs(GOC, exist_ok=True)
    py = tim_python_pillow()
    payload = json.dumps({"hoa": hoa, "bang": {k: (list(v) if isinstance(v, tuple) else v) for k, v in bang.items()}})
    r = subprocess.run([py, os.path.abspath(__file__), "--json", payload, "--ra", thu_muc], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError("vẽ trang phục lỗi: " + r.stderr[-800:])
    return thu_muc


def to_mau_thu(ra):
    """Tờ mẫu thử: mỗi mẫu một hàng gồm thân trước/sau/bên, tay, chân (để soi bằng mắt)."""
    from PIL import Image
    mau = [("gile_co_dien", dict(ao="#1B2A4A", tay="#D8CBA8", trong="#D8CBA8", quan="#262A36", giay="#5A3A24", dai="#6B4426", kieu_giay="bot")),
           ("ao_len_khuy", dict(ao="#86593A", tay="#734B2E", quan="#2B2A33", giay="#4A3326", khuy=(0, 1, 3))),
           ("ao_choang_quy_toc", dict(ao="#D6C9A6", tay="#D6C9A6", quan="#2D2B33", giay="#2B2220", kieu_giay="bot")),
           ("ao_dan_lang", dict(ao="#B65A3C", tay="#C9B88F", quan="#33303A", giay="#4A3326", dai="#5A3A24", bien=1)),
           ("ao_khoac_mo", dict(ao="#4F7A5C", tay="#4F7A5C", trong="#D8CDAF", quan="#2F2B36", giay="#3E2C22", dai="#6B4426", bien=2)),
           ("varsity_hien_dai", dict(ao="#1B365D", tay="#F8FAFC", trong="#FFFFFF", quan="#1E293B", giay="#FFFFFF")),
           ("hoodie_hien_dai", dict(ao="#F05465", tay="#F05465", trong="#FFFFFF", quan="#2B6CB0", giay="#FFFFFF")),
           ("thun_tap_de", dict(ao="#6F4E37", tay="#F8FAFC", trong="#F8FAFC", quan="#334155", giay="#3E2723")),
           ("ao_thun_the_thao", dict(ao="#F8FAFC", tay="#EA580C", quan="#253047", giay="#FFFFFF"))]
    hang = []
    for hoa, bang in mau:
        kq = MAU[hoa](bang_day_du(bang))
        hang.append(kq)
    cols = ["than_truoc", "than_sau", "than_ben", "tay_truoc", "tay_ben", "chan_truoc_T", "chan_ben_phai", "chan_sau", "chan_day"]
    s = 0.55
    W = int(sum(KICH_THUOC[c][0] for c in cols) * s) + 10 * len(cols)
    H = int(873 * s) + 10
    ts = Image.new("RGB", (W, (H) * len(hang)), (70, 70, 74))
    for r, kq in enumerate(hang):
        x = 5
        for c in cols:
            im = kq[c]
            im = im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)
            ts.paste(im, (x, r * H + 5))
            x += im.size[0] + 10
    ts.save(ra, quality=93)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--thu" in a:
        to_mau_thu(a[a.index("--ra") + 1] if "--ra" in a else os.path.join(GOC, "to_mau_thu.jpg"))
    elif "--json" in a:
        j = json.loads(a[a.index("--json") + 1])
        ve(j["hoa"], {k: (tuple(v) if isinstance(v, list) and k == "khuy" else v) for k, v in j["bang"].items()}, a[a.index("--ra") + 1])
    else:
        print(__doc__)
