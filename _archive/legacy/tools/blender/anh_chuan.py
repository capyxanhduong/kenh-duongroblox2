"""Ảnh chuẩn kênh để duyệt look-dev: 4 ô nhân vật Dương và 1 ảnh phố đủ dàn nhân vật.
blender -b -P anh_chuan.py -- <thư mục ra> <o_can|o_khung|o_cap|o_toan_than|pho> [1080x1920] [48]
Ghép lưới 2x2: python ghep_anh_chuan.py <thư mục ra>"""
import math
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import goc_pho_ro as pho
import lookdev_ro
import nen
from dien_xuat import dien
from nen import chu

PI = math.pi
NET = 16.0          # khẩu khép: gần như không xoá phông
DONG_PHUC = "dong_phuc_doi"


def bang_ron(y, z=3.7, noi_dung="ĐỘI GHI NHỚ ĐƯỜNG"):
    for x in (-2.05, 1.85):
        pho.khoi((x, y, z / 2 + 0.2), (0.13, 0.13, z + 0.4), "#5A626B", kind="cyl")
    pho.khoi((-0.1, y, z), (3.95, 0.10, 0.66), "#EFE3BC")
    pho.khoi((-0.1, y - 0.04, z), (3.75, 0.08, 0.50), "#17366E")
    chu(noi_dung, (-0.1, y - 0.095, z), (PI / 2, 0, 0), 0.30, (1.0, 0.93, 0.55), extrude=0.012)


# vai -> (mã, cao, vị trí, hướng, cảm xúc). Dương luôn đứng đầu danh sách (phải nạp trước).
CANH = {
    "o_can": dict(
        nguoi=[("duong", 1.75, (0.0, 3.0, 0.0), PI * 1.06, "chao")],
        may=((0.28, 0.92, 1.54), (-0.07, 3.0, 1.45), 51), bang=None),
    "o_khung": dict(
        nguoi=[("duong", 1.75, (0.0, 3.0, 0.0), PI * 0.95, "ngac_nhien"), ("doi_nu", 1.68, (1.25, 6.2, 0.0), PI * 0.9, "liec")],
        may=((-0.22, 0.90, 1.42), (0.02, 3.0, 1.43), 50), bang=None),
    "o_cap": dict(
        nguoi=[("duong", 1.75, (0.56, 3.15, 0.0), PI * 0.82, "nghi_ngo"), ("ong_cu", 1.66, (-0.56, 3.0, 0.0), PI * 1.20, "cuoi_lon")],
        may=((0.05, -0.65, 1.50), (-0.02, 3.1, 1.20), 40), bang=None),
    "o_toan_than": dict(
        nguoi=[("duong", 1.75, (0.0, 3.0, 0.0), PI * 1.04, "binh_thuong")],
        may=((0.22, -1.05, 1.35), (0.0, 3.0, 0.96), 55), bang=None),
    "pho": dict(
        nguoi=[("duong", 1.75, (0.08, 2.35, 0.0), PI, "chao"),
               ("ong_cu", 1.66, (-1.30, 2.75, 0.0), PI * 1.14, "cuoi_nua"),
               ("doi_nu", 1.68, (1.22, 2.80, 0.0), PI * 0.86, "binh_thuong"),
               ("nho_1", 1.22, (-0.62, 1.75, 0.0), PI * 1.06, "chao"),
               ("nho_2", 1.16, (0.82, 1.65, 0.0), PI * 0.92, "binh_thuong"),
               ("doi_nam", 1.76, (-2.15, 4.9, 0.12), PI * 1.14, "quyet_tam"),
               ("bac_si", 1.76, (-0.74, 4.7, 0.0), PI * 1.05, "buon"),
               ("ky_su", 1.80, (0.76, 4.7, 0.0), PI * 0.95, "ngac_nhien"),
               ("me", 1.68, (2.10, 4.9, 0.12), PI * 0.86, "binh_thuong"),
               ("ba_tu", 1.62, (-1.45, 7.1, 0.0), PI * 1.08, "cuoi_lon"),
               ("bao_ve", 1.82, (0.02, 7.3, 0.0), PI, "nghi_ngo"),
               ("thay", 1.82, (1.50, 7.0, 0.0), PI * 0.92, "binh_thuong")],
        may=((0.15, -3.6, 3.45), (0.0, 4.4, 1.22), 35.5), bang=10.4),
}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    ra, ten = a[0], a[1]
    res = [int(v) for v in (a[2] if len(a) > 2 else "1080x1920").split("x")]
    mau = int(a[3]) if len(a) > 3 else 48
    c = CANH[ten]
    pho.dung()
    pho.anh_sang()
    arms = []
    for ma, cao, vt, huong, cx in c["nguoi"]:
        if ma == "duong":
            arm = pho.goi_duong(vt, huong, "duong_dung", 7, 1, cao, DONG_PHUC)
        else:
            arm = pho.goi_phu(ma, cao, vt, huong, "duong_dung", 0)
        dien(arm, ma, cx)
        arms.append(arm)
    lookdev_ro.min_nhua(arms)
    if c["bang"]:
        bang_ron(c["bang"])
    nen.SC.frame_set(7)
    p, nhin, lens = c["may"]
    pho.quay_cac_goc([(ten, p, nhin, lens, c["nguoi"][0][2][:2] + (1.4,), NET)], ra, res, mau)


main()
