"""Vẽ bộ 24 biểu cảm kiểu Rô cho từng nhân vật: mắt trắng to có con ngươi biết liếc, lông mày dày, miệng đổi hình mạnh,
dấu cảm xúc (nước mắt, mồ hôi, gân giận, má hồng). Học từ khung cận trong 3 video mẫu; nét tự vẽ, không chép ảnh.
python ve_mat_ro.py            -> tai-nguyen/mat_ro/<mã>.png (lưới 6 cột x 4 hàng)
Toạ độ vẽ theo đơn vị của rig: x ngang -1,3..1,3; z cao 9,29..11,65 (khớp UV đầu của duong_rig.blend)."""
import math
import os

try:                     # Blender không có Pillow; dien_xuat chỉ cần danh sách tên mặt
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

D = os.path.dirname(os.path.abspath(__file__))
RA = os.path.join(D, "tai-nguyen", "mat_ro")
COT, HANG = 6, 4
CW, CH, SS = 624, 566, 3

TEN = ["binh_thuong", "vui", "cuoi_tit", "cuoi_nua", "tu_man", "ngac_nhien",
       "hoang", "khoc_oa", "rung_rung", "buon", "gian", "quat",
       "dau", "nghi_ngo", "met", "liec", "ngai", "quyet_tam",
       "nham", "noi_a", "noi_o", "noi_e", "to_mo", "chan_ghet"]

DA = (251, 198, 148)
DEN = (26, 14, 12)
TRANG = (252, 250, 246)
LUOI = (232, 96, 96)
MIENG = (112, 22, 24)
NUOC = (86, 176, 245)

# nét riêng và màu lông mày của từng người
NV = {
    "duong": ((122, 14, 14), ()),
    "ong_cu": ((176, 176, 182), ("nhan", "ria_bac")),
    "bac_si": ((34, 30, 36), ("kinh",)),
    "ky_su": ((82, 44, 20), ()),
    "bao_ve": ((34, 30, 36), ("ria",)),
    "doi_nam": ((82, 44, 20), ("tan_nhang",)),
    "doi_nu": ((34, 30, 36), ("mi",)),
    "me": ((34, 30, 36), ("mi",)),
    "ba_tu": ((160, 160, 166), ("nhan", "mi")),
    "thay": ((34, 30, 36), ("kinh",)),
    "tai_xe": ((34, 30, 36), ("ria",)),
    "nho_1": ((34, 30, 36), ("ma_hong",)),
    "nho_2": ((82, 44, 20), ("mi", "ma_hong")),
}

EX, EZ = 0.46, 10.62          # tâm mắt


class O:
    def __init__(self):
        self.im = Image.new("RGBA", (CW * SS, CH * SS), DA + (255,))
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.k = CW * SS / 2.6

    def P(self, x, z):
        return ((x + 1.3) * self.k, (11.65 - z) / 2.36 * CH * SS)

    def elip(self, x, z, rx, rz, fill=None, vien=None, day=0.0):
        a, b = self.P(x - rx, z + rz), self.P(x + rx, z - rz)
        self.d.ellipse([a[0], a[1], b[0], b[1]], fill=fill, outline=vien, width=int(day * self.k) if vien else 0)

    def net(self, pts, day=0.07, mau=DEN):
        q = [self.P(*p) for p in pts]
        w = max(1, int(day * self.k))
        self.d.line(q, fill=mau, width=w, joint="curve")
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=mau)

    def cung(self, x, z, rx, rz, a0, a1, day=0.08, mau=DEN, n=28):
        self.net([(x + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], day, mau)

    def da_giac(self, pts, mau):
        self.d.polygon([self.P(*p) for p in pts], fill=mau)

    def bezier(self, p0, p1, p2, n=24):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


# ---------------------------------------------------------------- mắt
def mat(o, rx=0.235, rz=0.30, nguoi=(0.0, -0.02), cr=(0.125, 0.165), z=EZ, mi_tren=0.0, long_lanh=False, ben=(1, 1)):
    """Mắt trắng viền đen, con ngươi + đốm sáng. mi_tren: 0..1 mí sụp che từ trên xuống."""
    for s, co in zip((-1, 1), ben):
        x = s * EX
        o.elip(x, z, rx * co, rz * co, fill=TRANG, vien=DEN, day=0.055)
        px, pz = x + nguoi[0], z + nguoi[1]
        o.elip(px, pz, cr[0] * co, cr[1] * co, fill=DEN)
        o.elip(px + cr[0] * 0.38, pz + cr[1] * 0.38, cr[0] * 0.34, cr[1] * 0.28, fill=TRANG)
        if long_lanh:
            o.elip(px - cr[0] * 0.40, pz - cr[1] * 0.35, cr[0] * 0.20, cr[1] * 0.17, fill=TRANG)
        if mi_tren > 0:
            cat = z + rz - 2 * rz * mi_tren
            o.da_giac([(x - rx - 0.05, z + rz + 0.07), (x + rx + 0.05, z + rz + 0.07), (x + rx + 0.05, cat), (x - rx - 0.05, cat)], DA + (255,))
            o.net([(x - rx - 0.01, cat), (x + rx + 0.01, cat)], 0.065)


def mat_cong(o, len_=True, z=EZ):
    """Mắt nhắm cong: len_=True là cười ^^ ; False là nhắm thư thái."""
    for s in (-1, 1):
        if len_:
            o.cung(s * EX, z - 0.09, 0.21, 0.20, 25, 155, 0.085)
        else:
            o.cung(s * EX, z + 0.09, 0.21, 0.17, 205, 335, 0.080)


def mat_tit(o, z=EZ):
    """Mắt nhắm tịt > < (đau, khóc)."""
    for s in (-1, 1):
        x = s * EX
        o.net([(x + s * 0.22, z + 0.17), (x - s * 0.17, z), (x + s * 0.22, z - 0.15)], 0.085)


# ---------------------------------------------------------------- lông mày
def may(o, mau, trong=0.0, ngoai=0.0, cong=0.06, z=11.14, day=0.095, rieng=None):
    """trong/ngoai: độ cao đầu trong, đầu ngoài so với chuẩn (+ là nhướn). rieng: ((trong,ngoai) trái, (trong,ngoai) phải)."""
    for i, s in enumerate((-1, 1)):
        t, n = rieng[i] if rieng else (trong, ngoai)
        a, b = (s * 0.20, z + t), (s * 0.74, z + n)
        giua = (s * 0.47, z + (t + n) / 2 + cong)
        o.net(o.bezier(a, giua, b), day, mau)


# ---------------------------------------------------------------- miệng
def cuoi_dong(o, z=9.98, rong=0.40, sau=0.22, day=0.085):
    o.net(o.bezier((-rong, z), (0, z - sau * 2), (rong, z)), day)


def mieng_ha(o, z=10.04, rong=0.42, sau=0.50, rang=True, luoi=True):
    """Miệng há hình chữ D: răng trên, lưỡi."""
    tren = o.bezier((-rong, z), (0, z - 0.05), (rong, z))
    duoi = o.bezier((rong, z), (0, z - sau * 1.75), (-rong, z))
    o.da_giac(tren + duoi, MIENG + (255,))
    if luoi:
        o.elip(0, z - sau * 0.62, rong * 0.46, sau * 0.20, fill=LUOI)
    if rang:
        o.da_giac(o.bezier((-rong * 0.86, z - 0.03), (0, z - 0.08), (rong * 0.86, z - 0.03)) + [(rong * 0.66, z - 0.15), (-rong * 0.66, z - 0.15)], TRANG + (255,))
    o.net(tren + duoi, 0.065)


def mieng_tron(o, z=9.88, rx=0.17, rz=0.22):
    o.elip(0, z, rx, rz, fill=MIENG, vien=DEN, day=0.065)
    o.elip(0, z - rz * 0.52, rx * 0.55, rz * 0.26, fill=LUOI)


def mieng_rang(o, z=9.88, rong=0.40, cao=0.15, vuong=0.0):
    """Nghiến răng / quát: hình bầu dẹt có kẻ răng."""
    pts = [(-rong, z + cao * 0.5), (-rong * 0.55, z + cao + vuong), (rong * 0.55, z + cao + vuong), (rong, z + cao * 0.5),
           (rong * 0.80, z - cao), (-rong * 0.80, z - cao)]
    o.da_giac(pts, TRANG + (255,))
    for k in range(-2, 3):
        o.net([(k * rong * 0.32, z + cao * 0.95 + vuong), (k * rong * 0.32, z - cao * 0.95)], 0.025)
    o.net([(-rong * 0.88, z + 0.01), (rong * 0.88, z + 0.01)], 0.035)
    o.net(pts + [pts[0]], 0.07)


def mieng_song(o, z=9.90, rong=0.36, a=0.07):
    o.net([(-rong + i * rong / 4, z + (a if i % 2 else -a) * (0.55 if i in (0, 8) else 1)) for i in range(9)], 0.07)


# ---------------------------------------------------------------- dấu cảm xúc
def mo_hoi(o, x=1.02, z=10.98):
    o.da_giac([(x, z + 0.24), (x - 0.095, z), (x + 0.095, z)], NUOC + (255,))
    o.elip(x, z - 0.02, 0.10, 0.10, fill=NUOC)
    o.elip(x + 0.03, z - 0.01, 0.03, 0.045, fill=TRANG)


def suoi_mat(o, z0=10.40, z1=9.40):
    for s in (-1, 1):
        x = s * EX
        o.da_giac([(x - 0.12, z0), (x + 0.12, z0), (x + s * 0.17 + 0.09, z1), (x + s * 0.17 - 0.09, z1)], NUOC + (225,))
        o.net([(x - s * 0.02, z0 - 0.05), (x + s * 0.13, z1 + 0.1)], 0.03, TRANG + (200,))


def giot_le(o, ben=1):
    x = ben * (EX + 0.15)
    o.elip(x, 10.24, 0.075, 0.10, fill=NUOC)
    o.da_giac([(x, 10.42), (x - 0.06, 10.27), (x + 0.06, 10.27)], NUOC + (255,))


def gan(o, x=0.98, z=11.38):
    do = (214, 30, 30, 255)
    for dx, dz, a0 in ((-0.1, 0.09, 270), (0.1, 0.09, 180), (-0.1, -0.09, 0), (0.1, -0.09, 90)):
        o.cung(x + dx, z + dz, 0.085, 0.075, a0, a0 + 90, 0.045, do)


def ma_hong(o, a=135, to=1.0):
    for s in (-1, 1):
        o.elip(s * 0.86, 10.12, 0.23 * to, 0.13 * to, fill=(240, 92, 108, a))
        for k in range(-1, 2):
            o.net([(s * 0.86 + k * 0.09 - 0.03, 10.08), (s * 0.86 + k * 0.09 + 0.03, 10.18)], 0.02, (214, 62, 80, a))


# ---------------------------------------------------------------- 24 mặt
def ve(ten, brow):
    o = O()
    B = brow + (255,)
    if ten == "binh_thuong":
        mat(o); may(o, B); cuoi_dong(o, rong=0.34, sau=0.15)
    elif ten == "vui":
        mat(o); may(o, B, 0.08, 0.05, 0.09); mieng_ha(o)
    elif ten == "cuoi_tit":
        mat_cong(o); may(o, B, 0.12, 0.08, 0.10); mieng_ha(o, 10.10, 0.52, 0.62); ma_hong(o, 90)
    elif ten == "cuoi_nua":
        mat(o, mi_tren=0.34, nguoi=(0.05, -0.05)); may(o, B, rieng=((-0.02, 0.02), (0.16, 0.12)))
        o.net(o.bezier((-0.30, 9.90), (0.10, 9.76), (0.46, 10.10)), 0.085)
        o.net([(0.40, 10.16), (0.53, 10.03)], 0.05)
    elif ten == "tu_man":
        mat_cong(o, False); may(o, B, 0.10, 0.08, 0.12); o.net(o.bezier((-0.16, 9.94), (0.02, 9.84), (0.24, 9.98)), 0.08)
    elif ten == "ngac_nhien":
        mat(o, 0.275, 0.36, (0, 0), (0.062, 0.080)); may(o, B, 0.26, 0.22, 0.12); mieng_tron(o, 9.78, 0.20, 0.27)
    elif ten == "hoang":
        mat(o, 0.28, 0.36, (0, 0.0), (0.055, 0.070)); may(o, B, 0.30, 0.04, 0.0)
        pts = [(-0.38, 9.96), (-0.20, 10.04), (0.0, 9.95), (0.20, 10.04), (0.38, 9.96), (0.28, 9.60), (0.0, 9.54), (-0.28, 9.60)]
        o.da_giac(pts, MIENG + (255,)); o.elip(0, 9.65, 0.16, 0.07, fill=LUOI); o.net(pts + [pts[0]], 0.065)
        mo_hoi(o); mo_hoi(o, -1.05, 10.70)
        for k in range(3):
            o.net([(-0.18 + k * 0.18, 11.58), (-0.18 + k * 0.18, 11.38)], 0.03, (110, 120, 190, 220))
    elif ten == "khoc_oa":
        suoi_mat(o); mat_tit(o); may(o, B, 0.22, -0.04, -0.02)
        pts = o.bezier((-0.52, 9.66), (-0.30, 10.20), (0.0, 10.02)) + o.bezier((0.0, 10.02), (0.30, 10.20), (0.52, 9.66)) + o.bezier((0.52, 9.66), (0.0, 9.28), (-0.52, 9.66))
        o.da_giac(pts, MIENG + (255,)); o.elip(0, 9.60, 0.24, 0.10, fill=LUOI); o.net(pts + [pts[0]], 0.07)
    elif ten == "rung_rung":
        mat(o, 0.265, 0.33, (0, -0.03), (0.175, 0.225), long_lanh=True); may(o, B, 0.20, -0.04, -0.03)
        for s in (-1, 1):
            o.cung(s * EX, EZ - 0.20, 0.23, 0.14, 200, 340, 0.075, NUOC + (255,))
        giot_le(o, -1); giot_le(o, 1); mieng_song(o, 9.86, 0.24, 0.045)
    elif ten == "buon":
        mat(o, 0.23, 0.29, (0, -0.10), (0.12, 0.155), mi_tren=0.30); may(o, B, 0.17, -0.07, -0.02); o.cung(0, 9.70, 0.30, 0.20, 35, 145, 0.085)
    elif ten == "gian":
        mat(o, 0.23, 0.25, (0, -0.02), (0.095, 0.115), mi_tren=0.24); may(o, B, -0.30, 0.10, 0.0, 11.10, 0.13); o.cung(0, 9.68, 0.34, 0.22, 40, 140, 0.095)
    elif ten == "quat":
        mat(o, 0.25, 0.28, (0, 0), (0.07, 0.09), mi_tren=0.14); may(o, B, -0.32, 0.18, -0.02, 11.12, 0.14); mieng_rang(o, 9.84, 0.54, 0.27, 0.04); gan(o)
    elif ten == "dau":
        mat_tit(o); may(o, B, -0.16, 0.12, -0.02, 11.08); mieng_rang(o, 9.86, 0.40, 0.14); mo_hoi(o)
        for s in (-1, 1):
            o.net([(s * 0.80, 10.30), (s * 0.98, 10.22)], 0.03, (170, 96, 70, 230))
    elif ten == "nghi_ngo":
        mat(o, nguoi=(0.12, 0.0), mi_tren=0.30); may(o, B, rieng=((-0.12, -0.02), (0.24, 0.20)))
        o.net([(-0.22, 9.88), (0.30, 9.97)], 0.085)
    elif ten == "met":
        mat(o, 0.23, 0.27, (0, -0.07), (0.10, 0.13), mi_tren=0.55); may(o, B, 0.02, -0.08, 0.0)
        for s in (-1, 1):
            o.cung(s * EX, EZ - 0.28, 0.22, 0.13, 215, 325, 0.045, (150, 90, 96, 220))
        o.elip(0.02, 9.84, 0.11, 0.075, fill=MIENG, vien=DEN, day=0.05)
    elif ten == "liec":
        mat(o, nguoi=(0.135, 0.01)); may(o, B, 0.03, 0.0, 0.05); o.net(o.bezier((-0.22, 9.93), (0.02, 9.87), (0.28, 9.96)), 0.08)
    elif ten == "ngai":
        ma_hong(o, 175, 1.15); mat(o, nguoi=(-0.11, -0.09)); may(o, B, 0.14, -0.02, 0.0); mieng_song(o, 9.88, 0.22, 0.035); mo_hoi(o, 1.08, 10.80)
    elif ten == "quyet_tam":
        mat(o, 0.235, 0.27, (0, 0), (0.135, 0.165), mi_tren=0.12, long_lanh=True); may(o, B, -0.17, 0.08, 0.02, 11.10, 0.12)
        o.net(o.bezier((-0.36, 10.02), (0.05, 9.74), (0.40, 10.05)), 0.095)
    elif ten == "nham":
        mat_cong(o, False); may(o, B); cuoi_dong(o, rong=0.30, sau=0.12)
    elif ten == "noi_a":
        mat(o); may(o, B, 0.06, 0.03, 0.08); mieng_ha(o, 10.02, 0.31, 0.38, rang=True)
    elif ten == "noi_o":
        mat(o); may(o, B, 0.10, 0.06, 0.08); mieng_tron(o, 9.86, 0.14, 0.17)
    elif ten == "noi_e":
        mat(o); may(o, B, 0.03, 0.0, 0.06); mieng_rang(o, 9.90, 0.33, 0.10)
    elif ten == "to_mo":
        mat(o, 0.265, 0.34, (0.0, 0.03), (0.145, 0.19), long_lanh=True); may(o, B, rieng=((0.08, 0.06), (0.24, 0.20))); mieng_tron(o, 9.86, 0.10, 0.11)
    elif ten == "chan_ghet":
        for s in (-1, 1):
            o.elip(s * 0.66, 10.14, 0.34, 0.20, fill=(140, 200, 130, 120))
        mat(o, nguoi=(-0.06, 0.0), mi_tren=0.48); may(o, B, -0.04, 0.02, -0.02)
        o.net(o.bezier((-0.34, 9.76), (-0.02, 10.04), (0.36, 9.80)), 0.085)
        o.elip(0.17, 9.77, 0.12, 0.10, fill=LUOI, vien=DEN, day=0.04)
    return o


def net_rieng(o, net):
    if "ma_hong" in net:
        ma_hong(o, 105, 0.85)
    if "tan_nhang" in net:
        for s in (-1, 1):
            for dx, dz in ((-0.12, 0), (0.02, 0.08), (0.14, -0.02)):
                o.elip(s * 0.80 + dx, 10.20 + dz, 0.027, 0.027, fill=(150, 90, 60, 220))
    if "nhan" in net:
        for z in (11.42, 11.54):
            o.net([(-0.32, z), (0, z + 0.03), (0.32, z)], 0.03, (160, 104, 74, 200))
        for s in (-1, 1):
            o.net([(s * 0.76, 10.62), (s * 0.94, 10.68)], 0.028, (160, 104, 74, 210))
            o.net([(s * 0.62, 10.18), (s * 0.70, 9.92)], 0.028, (160, 104, 74, 210))
    if "mi" in net:
        for s in (-1, 1):
            for dx, dz in ((0.20, 0.20), (0.26, 0.08)):
                o.net([(s * (EX + dx * 0.85), EZ + dz), (s * (EX + dx * 1.4), EZ + dz * 1.45)], 0.045)
    if "kinh" in net:
        for s in (-1, 1):
            o.elip(s * EX, EZ, 0.36, 0.39, vien=(44, 36, 36), day=0.065)
        o.net([(-0.11, EZ + 0.05), (0.11, EZ + 0.05)], 0.06, (44, 36, 36, 255))
    if "ria" in net or "ria_bac" in net:
        mau = (232, 232, 236, 255) if "ria_bac" in net else (34, 26, 24, 255)
        o.net([(-0.46, 10.10), (-0.22, 10.21), (-0.03, 10.16)], 0.105, mau)
        o.net([(0.46, 10.10), (0.22, 10.21), (0.03, 10.16)], 0.105, mau)


def main():
    os.makedirs(RA, exist_ok=True)
    for ma, (brow, net) in NV.items():
        at = Image.new("RGBA", (CW * COT, CH * HANG), DA + (255,))
        for i, ten in enumerate(TEN):
            o = ve(ten, brow)
            net_rieng(o, net)
            at.paste(o.im.resize((CW, CH), Image.LANCZOS), ((i % COT) * CW, (i // COT) * CH))
        at.save(os.path.join(RA, ma + ".png"), optimize=True)
        print("vẽ", ma, flush=True)


if __name__ == "__main__":
    main()
