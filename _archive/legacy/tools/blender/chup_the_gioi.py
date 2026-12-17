"""Chụp ảnh duyệt thế giới: 10 góc bao quát từng khu (ngoài trời và trong nhà), cùng vật liệu và ánh sáng như bản Final.
blender -b -P chup_the_gioi.py -- <thư mục ra> [rộng x cao = 1080x1920] [số mẫu = 32] [số thứ tự cần chụp, vd 1,4]"""
import os
import sys

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
a = sys.argv[sys.argv.index("--") + 1:]
RA = a[0]
RES = a[1] if len(a) > 1 else "1080x1920"
MAU = a[2] if len(a) > 2 else "32"
CHON = [int(x) for x in a[3].split(",")] if len(a) > 3 else None

g = {"__file__": os.path.join(D, "dung.py"), "__name__": "dung_lai"}
sys.argv = ["x", "--", "--ra", RA, "--res", RES, "--mau", MAU]
exec(compile(open(os.path.join(D, "dung.py"), encoding="utf-8-sig").read().replace("\nmain()", "\n"), "dung.py", "exec"), g)
sc = g["dung"](g["tham_so"]())
dien, may, dong, tg = g["dien"], g["may"], g["dong"], g["tg"]
T = tg.PHONG["T"]
K = tg.PHONG["K"]
B = tg.PHONG["B"]

# (tên tệp, cảnh lấy thời điểm diễn, cảnh lấy ánh sáng, vị trí máy, điểm nhìn, tiêu cự)
GOC_NHIN = [
    ("01_toan_thi_tran", "C08", "C08", (-92, -72, 52), (-8, 8, 0), 30),
    ("02_pho_chinh", "C08", "C08", (38, 4.6, 3.2), (62, -6.5, 2.0), 32),
    ("03_tru_so", "C11", "C08", (-34.0, 3.2, 3.6), (-29.6, -19, 3.0), 29),
    ("04_hem_cu", "C02", "C08", (30, 1.0, 6.0), (30, -32, 1.2), 32),
    ("05_ngo_cut", "C14", "C08", (-8, -2.0, 3.8), (-8.4, -22, 1.4), 28),
    ("06_ho_va_duong_ven_ho", "C08", "C08", (24, 27, 11.0), (-4, 62, 0), 28),
    ("07_bai_co_tram_bom", "C08", "C08", (-20.5, 35.0, 2.7), (-34, 47, 1.0), 26),
    ("08_phong_ban_do", "C16", "C16", (T[0] - 4.2, T[1] - 4.55, 3.0), (T[0] + 1.0, T[1] + 0.6, 0.9), 22),
    ("09_kho_luu_tru", "C23", "C23", (K[0] + 4.6, K[1] - 4.4, 2.7), (K[0] - 1.6, K[1] + 3.0, 1.1), 22),
    ("10_phong_doi_chieu", "C29", "C27", (B[0] + 3.8, B[1] - 3.0, 2.5), (B[0] - 0.8, B[1] + 1.5, 0.9), 24),
]

os.makedirs(RA, exist_ok=True)
for i, (ten, ma_dien, ma_sang, pos, look, lens) in enumerate(GOC_NHIN, 1):
    if CHON and i not in CHON:
        continue
    t0, t1 = dien.TG[ma_dien]
    g["dat_thoi_gian"]((t0 + t1) / 2)
    s0, s1 = dien.TG[ma_sang]
    may.dat_anh(ma_sang, (s0 + s1) / 2)
    may.dat_grade(ma_sang, (s0 + s1) / 2)
    cam = may.CAM
    cam.location = Vector(pos)
    cam.rotation_quaternion = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y")
    cam.data.lens = lens
    may.dat_rim(ma_sang, (s0 + s1) / 2)
    dong.ap((t0 + t1) / 2, cam, may.ngoai_troi(ma_sang), lens)
    sc.render.filepath = os.path.join(RA, ten)
    bpy.ops.render.render(write_still=True)
    print("GOC", ten, flush=True)
