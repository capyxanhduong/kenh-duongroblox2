"""Ghép lưới Hồi 2 (3x2, có mã cảnh) và lớp dịu lóa qua kính lúp ở C13.
python ghep_hoi2.py <thư mục ảnh luoi_C08..C13.png> <file lưới ra> [--c15 <ảnh C15 thật của Hồi 3>] [--c13-ra <file C13 ghép lại>]
C13: luoi_C13_a.png (lóa gắt) + luoi_C13_b.png (lớp dịu, có vành kính lúp đồng vàng) ghép theo c13_mask.json.
  Không có --c15: bên trong kính lấy lớp dịu (bản Hồi 2 đã duyệt).
  Có --c15: bên trong kính là ảnh C15 thật (phòng máy Hồi 3) phủ sắc xanh kính nhạt, vết nứt vẽ lại ở góc kính -> ô C13 khớp phòng máy.
"""
import argparse
import json
import os

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("thu_muc")
ap.add_argument("ra")
ap.add_argument("--c15", default="")
ap.add_argument("--c13-ra", dest="c13_ra", default="")
g = ap.parse_args()
d, ra = g.thu_muc, g.ra
W, H = 540, 960
with open(os.path.join(d, "c13_mask.json"), encoding="utf-8") as f:
    m = json.load(f)
a = Image.open(os.path.join(d, "luoi_C13_a.png")).convert("RGB")
b = Image.open(os.path.join(d, "luoi_C13_b.png")).convert("RGB")
b = ImageChops.multiply(b, Image.new("RGB", b.size, (228, 244, 255)))      # lớp kính xanh mờ ngả sắc lạnh
r = m["r"]


def disc(rr, lam_mem=1.2):
    mk = Image.new("L", a.size, 0)
    ImageDraw.Draw(mk).ellipse((m["cx"] - rr, m["cy"] - rr, m["cx"] + rr, m["cy"] + rr), fill=255)
    return mk.filter(ImageFilter.GaussianBlur(lam_mem))


c13 = Image.composite(b, a, disc(r))                                        # cả vành kính từ lớp dịu: vành đồng nổi trên nền lóa
if g.c15:
    c15 = Image.open(g.c15).convert("RGB")
    rt = r * m.get("r_trong", 0.78)
    side = int(2 * rt)
    cx0, cy0, w0 = 270, 400, 330                                            # vùng thấu kính ở giữa ảnh C15
    crop = c15.crop((cx0 - w0 // 2, cy0 - w0 // 2, cx0 + w0 // 2, cy0 + w0 // 2)).resize((side, side), Image.LANCZOS)
    crop = crop.filter(ImageFilter.GaussianBlur(1.2))
    crop = ImageChops.multiply(crop, Image.new("RGB", crop.size, (214, 238, 255)))
    crop = Image.blend(crop, Image.new("RGB", crop.size, (184, 216, 232)), 0.22)    # sắc kính xanh nhạt #B8D8E8
    crop = ImageEnhance.Brightness(crop).enhance(0.92)
    lop = c13.copy()
    lop.paste(crop, (int(m["cx"] - rt), int(m["cy"] - rt)))
    c13 = Image.composite(lop, c13, disc(rt - 1.5))
    dr = ImageDraw.Draw(c13)
    for p, q in m.get("nut", []):                                           # vết nứt mảnh ở góc kính
        dr.line((p[0], p[1], q[0], q[1]), fill=(43, 42, 46), width=2)
out13 = g.c13_ra or os.path.join(d, "luoi_C13.png")
c13.save(out13)
ma = ["C%02d" % i for i in range(8, 14)]
cot = 3
ts = Image.new("RGB", (W * cot, H * 2), (20, 20, 24))
try:
    ft = ImageFont.truetype("arial.ttf", 44)
except Exception:
    ft = ImageFont.load_default()
for i, c in enumerate(ma):
    p = out13 if c == "C13" else os.path.join(d, "luoi_%s.png" % c)
    im = Image.open(p).convert("RGB")
    x, y = (i % cot) * W, (i // cot) * H
    ts.paste(im, (x, y))
    dr = ImageDraw.Draw(ts)
    dr.rectangle((x + 8, y + 8, x + 118, y + 62), fill=(0, 0, 0))
    dr.text((x + 16, y + 10), c, fill=(255, 255, 255), font=ft)
ts.save(ra, quality=92)
print(ts.size)
