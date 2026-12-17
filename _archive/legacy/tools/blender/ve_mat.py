"""Vẽ bảng mặt 2D vector kiểu Rô: 8 trạng thái x 2 (miệng khép / miệng mở khi nói) = 16 ô, ảnh RGBA nét đen dày.
python ve_mat.py [ra.png]      (mặc định tai-nguyen/mat_duong.png cạnh tệp này; cần Pillow)
Ô thứ i = trạng thái*2 + (0 khép, 1 mở); lưới 4 cột x 4 hàng, hàng 0 ở trên cùng. Mỗi ô 512 x 408 điểm ảnh, khớp mặt 0,34 x 0,27 m của đầu.
Chỗ trong suốt hiện màu da của từng nhân vật (xem nen.Nguoi); má ửng, tái xanh là mảng bán trong suốt.
Tám trạng thái theo prompt/nhan-vat.md: binh_thuong, vui, ngac_nhien, so_hai, buon, gian_du, chan_ghet, ngai_ngung.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

TRANG_THAI = ["binh_thuong", "vui", "ngac_nhien", "so_hai", "buon", "gian_du", "chan_ghet", "ngai_ngung"]
CW, CH = 512, 408          # kích thước ô cuối
SS = 4                     # siêu lấy mẫu để nét mịn
DEN = (12, 12, 14, 255)
TRANG = (252, 252, 250, 255)
DO = (170, 40, 40, 255)
XANH = (70, 160, 235, 255)


class Ve:
    def __init__(self):
        self.im = Image.new("RGBA", (CW * SS, CH * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def P(self, u, v):
        return (u * CW * SS, v * CH * SS)

    def lw(self, x):
        return max(1, int(x * SS))

    def elip(self, u, v, ru, rv, fill=None, outline=None, w=0):
        a = self.P(u - ru, v - rv)
        b = self.P(u + ru, v + rv)
        self.d.ellipse([a, b], fill=fill, outline=outline, width=self.lw(w) if outline else 0)

    def duong(self, pts, w=12, col=DEN):
        q = [self.P(*p) for p in pts]
        self.d.line(q, fill=col, width=self.lw(w), joint="curve")
        r = self.lw(w) / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def cung(self, u, v, ru, rv, a0, a1, w=12, col=DEN, n=24):
        pts = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((u + ru * math.cos(a), v + rv * math.sin(a)))
        self.duong(pts, w, col)

    def da_giac(self, pts, fill):
        self.d.polygon([self.P(*p) for p in pts], fill=fill)

    def xong(self):
        return self.im.resize((CW, CH), Image.LANCZOS)


EX = (0.25, 0.75)       # vị trí ngang hai mắt (0..1 của ô)
EY = 0.40


def mat_tron(v, ex=EX, ey=EY, rx=0.155, ry=0.215, po=(0.0, 0.0), pr=(0.062, 0.100), lw=15):
    for k, u in enumerate(ex):
        v.elip(u, ey, rx, ry, fill=TRANG, outline=DEN, w=lw)
        v.elip(u + po[0], ey + po[1], pr[0], pr[1], fill=DEN)
        v.elip(u + po[0] + pr[0] * 0.35, ey + po[1] - pr[1] * 0.38, pr[0] * 0.28, pr[1] * 0.22, fill=TRANG)


def long_may(v, ey, goc=(0.0, 0.0), cao=0.0, w=17, dai=0.17):
    """goc>0: đầu trong nâng lên (buồn); goc<0: đầu trong hạ xuống (giận). Đơn vị radian."""
    for k, u in enumerate(EX):
        s = 1 if k == 0 else -1       # s=+1 mắt trái (đầu trong ở bên phải ô)
        g = goc[k] if isinstance(goc, tuple) else goc
        cx, cy = u, ey - 0.27 - cao
        dx, dy = dai * math.cos(g), dai * math.sin(g)
        v.duong([(cx - s * dx, cy + s * 0 + dy * (-1)), (cx + s * dx, cy + dy)], w)


def mieng(v, kieu, mo, w=15):
    cx, cy = 0.5, 0.80
    if kieu == "mim":
        if mo:
            v.elip(cx, cy - 0.02, 0.085, 0.085, fill=DO, outline=DEN, w=w)
        else:
            v.cung(cx, cy - 0.10, 0.17, 0.13, 30, 150, w)
    elif kieu == "cuoi":
        if mo:
            pts = [(cx - 0.20, cy - 0.10), (cx + 0.20, cy - 0.10)]
            v.cung(cx, cy - 0.10, 0.20, 0.17, 0, 180, w * 0.4, TRANG)
            v.elip(cx, cy - 0.07, 0.20, 0.12, fill=DO)
            v.da_giac([(cx - 0.20, cy - 0.12), (cx + 0.20, cy - 0.12), (cx + 0.17, cy - 0.04), (cx - 0.17, cy - 0.04)], TRANG)
            v.cung(cx, cy - 0.12, 0.20, 0.20, 0, 180, w)
            v.duong([(cx - 0.20, cy - 0.12), (cx + 0.20, cy - 0.12)], w)
        else:
            v.cung(cx, cy - 0.15, 0.24, 0.19, 15, 165, w)
    elif kieu == "O":
        v.elip(cx, cy - 0.05, 0.09 + 0.03 * mo, 0.12 + 0.05 * mo, fill=DO, outline=DEN, w=w)
    elif kieu == "xe":      # méo xệch lo lắng
        v.duong([(cx - 0.22, cy - 0.05), (cx - 0.11, cy - 0.12), (cx, cy - 0.04), (cx + 0.11, cy - 0.12), (cx + 0.22, cy - 0.05)], w)
        if mo:
            v.elip(cx, cy - 0.03, 0.08, 0.05, fill=DO)
    elif kieu == "mếu":
        v.cung(cx, cy + 0.08, 0.20, 0.16, 205, 335, w)
        if mo:
            v.elip(cx, cy - 0.01, 0.07, 0.06, fill=DO, outline=DEN, w=w * 0.7)
    elif kieu == "nhe":     # nhe răng giận dữ
        x0, x1, y0, y1 = cx - 0.20, cx + 0.20, cy - 0.15, cy - 0.01 + 0.03 * mo
        v.da_giac([(x0, y0), (x1, y0), (x1 - 0.02, y1), (x0 + 0.02, y1)], TRANG)
        for k in range(1, 5):
            v.duong([(x0 + (x1 - x0) * k / 5, y0), (x0 + (x1 - x0) * k / 5, y1)], w * 0.5)
        v.duong([(x0, y0), (x1, y0), (x1 - 0.02, y1), (x0 + 0.02, y1), (x0, y0)], w)
    elif kieu == "tre":     # trề xuống
        v.cung(cx, cy + 0.10, 0.19, 0.13, 210, 330, w)
        if mo:
            v.elip(cx, cy - 0.01, 0.06, 0.05, fill=DO)
    elif kieu == "ngai":
        v.duong([(cx - 0.15, cy - 0.06), (cx - 0.07, cy - 0.10), (cx + 0.01, cy - 0.05), (cx + 0.09, cy - 0.09), (cx + 0.16, cy - 0.12)], w)
        if mo:
            v.elip(cx + 0.02, cy - 0.04, 0.05, 0.05, fill=DO)


def o_trang_thai(i, mo):
    v = Ve()
    t = TRANG_THAI[i]
    if t == "binh_thuong":
        mat_tron(v)
        long_may(v, EY, 0.0, 0.0)
        mieng(v, "mim", mo)
    elif t == "vui":
        for u in EX:
            v.cung(u, EY + 0.09, 0.145, 0.19, 200, 340, 22)          # mắt cong cười
        long_may(v, EY, (0.15, 0.15), 0.02)
        mieng(v, "cuoi", mo)
        v.elip(0.07, 0.70, 0.07, 0.05, fill=(255, 130, 130, 110))
        v.elip(0.93, 0.70, 0.07, 0.05, fill=(255, 130, 130, 110))
    elif t == "ngac_nhien":
        mat_tron(v, rx=0.17, ry=0.24, ey=0.41, pr=(0.034, 0.055))
        long_may(v, 0.41, (0.0, 0.0), 0.06)
        mieng(v, "O", 0.5 + 0.5 * mo)
    elif t == "so_hai":
        mat_tron(v, rx=0.165, ry=0.235, ey=0.41, po=(0.0, 0.015), pr=(0.036, 0.058))
        long_may(v, 0.41, (0.35, 0.35), 0.03)
        mieng(v, "xe", mo)
        v.elip(0.89, 0.17, 0.028, 0.055, fill=XANH, outline=DEN, w=6)       # giọt mồ hôi xanh ở thái dương
        v.da_giac([(0.89, 0.07), (0.862, 0.15), (0.918, 0.15)], XANH)
    elif t == "buon":
        mat_tron(v, po=(0.0, 0.07), pr=(0.060, 0.092), ey=0.42)
        long_may(v, 0.42, (0.42, 0.42), 0.0)
        mieng(v, "mếu", mo)
        for u in EX:
            v.duong([(u + (0.035 if u < 0.5 else -0.035), EY + 0.21), (u + (0.05 if u < 0.5 else -0.05), 0.93)], 19, XANH)      # vệt nước mắt xanh
    elif t == "gian_du":
        mat_tron(v, rx=0.14, ry=0.13, ey=0.43, pr=(0.050, 0.075), lw=15)
        long_may(v, 0.43, (-0.45, -0.45), -0.10, w=22)
        mieng(v, "nhe", mo)
        # ký hiệu gân đỏ # ở trán, bên phải
        for dx in (-0.02, 0.02):
            v.duong([(0.80 + dx, 0.03), (0.78 + dx, 0.17)], 9, (215, 35, 35, 255))
        for dy in (0.07, 0.13):
            v.duong([(0.72, dy), (0.88, dy - 0.01)], 9, (215, 35, 35, 255))
    elif t == "chan_ghet":
        v.elip(0.30, 0.64, 0.19, 0.17, fill=(150, 205, 140, 150))          # tái xanh vùng má và mũi
        v.elip(0.70, 0.64, 0.19, 0.17, fill=(150, 205, 140, 150))
        v.elip(0.50, 0.58, 0.07, 0.12, fill=(150, 205, 140, 150))
        for u in EX:     # mắt sụp: nửa dưới tròn, mí phẳng
            a, b = v.P(u - 0.16, 0.40 - 0.16), v.P(u + 0.16, 0.40 + 0.16)
            v.d.pieslice([a, b], 0, 180, fill=TRANG, outline=DEN, width=v.lw(15))
            v.elip(u, 0.47, 0.055, 0.07, fill=DEN)
            v.duong([(u - 0.16, 0.40), (u + 0.16, 0.40)], 17)
        long_may(v, 0.42, (0.1, 0.1), 0.0)
        mieng(v, "tre", mo)
    elif t == "ngai_ngung":
        mat_tron(v, po=(-0.075, 0.02), pr=(0.060, 0.092), ey=0.40)
        long_may(v, 0.40, (0.20, 0.0), 0.03)
        mieng(v, "ngai", mo)
        v.elip(0.10, 0.72, 0.10, 0.075, fill=(255, 120, 130, 135))        # má ửng hồng
        v.elip(0.90, 0.72, 0.10, 0.075, fill=(255, 120, 130, 135))
    return v.xong()


def main():
    ra = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "tai-nguyen", "mat_duong.png")
    os.makedirs(os.path.dirname(ra), exist_ok=True)
    at = Image.new("RGBA", (4 * CW, 4 * CH), (0, 0, 0, 0))
    for i in range(8):
        for mo in (0, 1):
            k = i * 2 + mo
            at.alpha_composite(o_trang_thai(i, mo), ((k % 4) * CW, (k // 4) * CH))
    at.save(ra)
    print("ra", ra, at.size)


if __name__ == "__main__":
    main()
