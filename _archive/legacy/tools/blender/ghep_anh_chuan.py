"""Ghép ảnh chuẩn kênh: python ghep_anh_chuan.py <thư mục ra của anh_chuan.py>"""
import os
import sys

from PIL import Image, ImageDraw

ra = sys.argv[1]
luoi = Image.new("RGB", (1080, 1920), "white")
for i, ten in enumerate(("o_can", "o_khung", "o_cap", "o_toan_than")):
    o = Image.open(os.path.join(ra, ten + ".png")).convert("RGB").resize((540, 960), Image.LANCZOS)
    luoi.paste(o, ((i % 2) * 540, (i // 2) * 960))
d = ImageDraw.Draw(luoi)
d.rectangle((537, 0, 542, 1920), fill="white")
d.rectangle((0, 957, 1080, 962), fill="white")
luoi.save(os.path.join(ra, "00_duong_chuan_va_bieu_cam.jpg"), quality=94)
Image.open(os.path.join(ra, "pho.png")).convert("RGB").save(os.path.join(ra, "00_pho_va_dan_nhan_vat_chuan.jpg"), quality=94)
print("ghép xong")
