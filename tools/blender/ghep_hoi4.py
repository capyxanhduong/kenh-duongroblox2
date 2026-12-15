"""Ghép lưới Hồi 4 (3x2, có mã cảnh): C21..C26.
python ghep_hoi4.py <thư mục ảnh luoi_C21..C26.png> <file lưới ra>
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

d, ra = sys.argv[1], sys.argv[2]
c13 = sys.argv[3] if len(sys.argv) > 3 else None
W, H, cot = 540, 960, 3
ds = [("C%02d" % i, os.path.join(d, "luoi_C%02d.png" % i)) for i in range(21, 27)]
if c13:
    ds.append(("C13", c13))
ts = Image.new("RGB", (W * cot, H * 2), (20, 20, 24))
try:
    f = ImageFont.truetype("arial.ttf", 44)
except Exception:
    f = ImageFont.load_default()
for i, (m, p) in enumerate(ds):
    im = Image.open(p).convert("RGB")
    x, y = (i % cot) * W, (i // cot) * H
    ts.paste(im, (x, y))
    dr = ImageDraw.Draw(ts)
    dr.rectangle((x + 8, y + 8, x + 118, y + 62), fill=(0, 0, 0))
    dr.text((x + 16, y + 10), m, fill=(255, 255, 255), font=f)
ts.save(ra, quality=92)
print(ts.size)
