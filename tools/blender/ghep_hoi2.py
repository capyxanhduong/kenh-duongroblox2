"""Ghép lưới Hồi 2 (3x2, có mã cảnh) và lớp dịu lóa qua kính lúp ở C13.
python ghep_hoi2.py <thư mục ảnh luoi_C08..C13.png> <file lưới ra>
C13: luoi_C13_a.png (lóa gắt) + luoi_C13_b.png (lớp dịu) ghép trong vòng kính lúp (cả vành) theo c13_mask.json -> luoi_C13.png
"""
import json
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

d, ra = sys.argv[1], sys.argv[2]
W, H = 540, 960
with open(os.path.join(d, "c13_mask.json"), encoding="utf-8") as f:
    m = json.load(f)
a = Image.open(os.path.join(d, "luoi_C13_a.png")).convert("RGB")
b = Image.open(os.path.join(d, "luoi_C13_b.png")).convert("RGB")
b = ImageChops.multiply(b, Image.new("RGB", b.size, (228, 244, 255)))      # lớp kính xanh mờ ngả sắc lạnh
mk = Image.new("L", a.size, 0)
r = m["r"] * 1.0                                   # cả vành kính lấy từ lớp dịu: vành tối nổi trên nền lóa
ImageDraw.Draw(mk).ellipse((m["cx"] - r, m["cy"] - r, m["cx"] + r, m["cy"] + r), fill=255)
mk = mk.filter(ImageFilter.GaussianBlur(1.2))
Image.composite(b, a, mk).save(os.path.join(d, "luoi_C13.png"))
ma = ["C%02d" % i for i in range(8, 14)]
cot = 3
ts = Image.new("RGB", (W * cot, H * 2), (20, 20, 24))
try:
    f = ImageFont.truetype("arial.ttf", 44)
except Exception:
    f = ImageFont.load_default()
for i, c in enumerate(ma):
    im = Image.open(os.path.join(d, "luoi_%s.png" % c)).convert("RGB")
    x, y = (i % cot) * W, (i // cot) * H
    ts.paste(im, (x, y))
    dr = ImageDraw.Draw(ts)
    dr.rectangle((x + 8, y + 8, x + 118, y + 62), fill=(0, 0, 0))
    dr.text((x + 16, y + 10), c, fill=(255, 255, 255), font=f)
ts.save(ra, quality=92)
print(ts.size)
