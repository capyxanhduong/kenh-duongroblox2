"""Các cảnh then chốt của kịch bản "con đường làng" theo phong cách góc phố đã duyệt (goc_pho_ro.py).
Dương mặc đồng phục Đội Ghi Nhớ Đường (thẻ THỰC TẬP / 2 THÁNG).
blender -b -P canh_kich_ban.py -- <thư mục ra> <tên cảnh> [540x960] [32]
Tên cảnh: dan_nhan_vat | ong_cu_chi_loi | bac_si_ky_su | doi_ghi_nho_duong | toi_la_duong"""
import math
import os
import sys

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import goc_pho_ro as pho
import nen
from nen import chu
from dien_xuat import dien

PI = math.pi
DONG_PHUC = "dong_phuc_doi"


def bang_ron(y, z=3.95, noi_dung="ĐỘI GHI NHỚ ĐƯỜNG"):
    """Băng tên treo ngang phố trên hai cột."""
    for x in (-2.05, 1.85):
        pho.khoi((x, y, z / 2 + 0.2), (0.13, 0.13, z + 0.4), "#5A626B", kind="cyl")
    pho.khoi((-0.1, y, z), (3.95, 0.10, 0.66), "#F7E7B0")
    pho.khoi((-0.1, y - 0.04, z), (3.75, 0.08, 0.50), "#17366E")
    chu(noi_dung, (-0.1, y - 0.095, z), (PI / 2, 0, 0), 0.30, (1.0, 0.93, 0.55), extrude=0.012)


# Dương: (vị trí, hướng, động tác, biểu cảm) | phụ: (mã, cao, vị trí, hướng, động tác, biểu cảm) | góc máy
CANH = {
    # "người nhớ đường đi tới đó": ông cụ chỉ lối
    "ong_cu_chi_loi": dict(
        duong=((0.95, 4.9, 0.0), PI * 0.88, "duong_dung", 2),
        phu=[("ong_cu", 1.66, (-0.38, 3.1, 0.0), PI * 1.22, "duong_chi_tay", 1),
             ("me", 1.68, (-2.45, 8.4, 0.12), PI * 1.35, "duong_dung", 0), ("thay", 1.82, (0.2, 12.5, 0.0), 0.1, "duong_di_bo", 0)],
        goc=("ong_cu_chi_loi", (0.62, -0.1, 1.22), (-0.18, 5.0, 1.45), 33, (-0.35, 3.1, 1.35), 2.2)),
    # "không phải bác sĩ hay kỹ sư"
    "bac_si_ky_su": dict(
        duong=((-2.35, 9.0, 0.12), PI * 1.3, "duong_dung", 0),
        phu=[("bac_si", 1.76, (-0.55, 3.55, 0.0), PI * 1.05, "duong_di_bo", 0), ("ky_su", 1.80, (0.58, 3.85, 0.0), PI * 0.92, "duong_di_bo", 0),
             ("ba_tu", 1.60, (-2.2, 7.0, 0.12), PI * 1.40, "duong_dung", 1), ("nho_1", 1.22, (1.3, 8.0, 0.0), 0.15, "duong_di_bo", 1)],
        goc=("bac_si_ky_su", (0.12, -0.55, 1.15), (0.0, 5.0, 1.42), 33, (0.0, 3.7, 1.35), 2.4)),
    # "mà là đội ghi nhớ đường"
    "doi_ghi_nho_duong": dict(
        duong=((0.02, 3.55, 0.0), PI, "duong_dung", 1),
        phu=[("doi_nam", 1.76, (-0.98, 4.25, 0.0), PI * 1.10, "duong_dung", 1), ("doi_nu", 1.68, (0.98, 4.35, 0.0), PI * 0.90, "duong_chi_tay", 1),
             ("bao_ve", 1.82, (2.55, 7.6, 0.12), PI * 0.75, "duong_dung", 0), ("nho_2", 1.16, (-2.4, 7.2, 0.12), PI * 1.35, "duong_dung", 1)],
        goc=("doi_ghi_nho_duong", (0.05, -1.15, 0.85), (0.0, 5.0, 1.90), 31, (0.0, 3.6, 1.3), 3.2),
        bang=7.4),
    # "tôi bỗng khựng lại": cận, mặt và người cùng diễn
    "khung_lai": dict(
        duong=((0.02, 2.5, 0.0), PI * 1.04, "duong_dung", 0),
        phu=[("doi_nam", 1.76, (-1.35, 5.6, 0.0), PI * 1.12, "duong_dung", 0), ("doi_nu", 1.68, (1.15, 6.4, 0.0), PI * 0.9, "duong_di_bo", 0)],
        dien={"duong": "ngac_nhien", "doi_nam": "to_mo", "doi_nu": "liec"},
        goc=("khung_lai", (0.12, 0.55, 1.50), (0.0, 2.5, 1.45), 46, (0.02, 2.42, 1.58), 1.6)),
    # hai người diễn với nhau: ông cụ cười kể, Dương nghi ngờ
    "ong_cu_ke_chuyen": dict(
        duong=((0.52, 3.15, 0.0), PI * 0.78, "duong_dung", 0),
        phu=[("ong_cu", 1.66, (-0.52, 3.05, 0.0), PI * 1.24, "duong_dung", 0), ("me", 1.68, (-2.3, 8.0, 0.12), PI * 1.3, "duong_dung", 0)],
        dien={"duong": "nghi_ngo", "ong_cu": "cuoi_lon", "me": "chao"},
        goc=("ong_cu_ke_chuyen", (0.06, -0.15, 1.45), (0.0, 3.1, 1.30), 40, (0.0, 3.05, 1.45), 2.2)),
    # bác sĩ tiu nghỉu, kỹ sư sửng sốt khi nghe nghề nào lương cao nhất
    "nghe_luong_cao": dict(
        duong=((-2.35, 9.0, 0.12), PI * 1.3, "duong_dung", 0),
        phu=[("bac_si", 1.76, (-0.50, 3.15, 0.0), PI * 1.10, "duong_dung", 0), ("ky_su", 1.80, (0.55, 3.30, 0.0), PI * 0.88, "duong_dung", 0)],
        dien={"duong": "cuoi_nua", "bac_si": "buon", "ky_su": "hoang"},
        goc=("nghe_luong_cao", (0.05, -0.2, 1.40), (0.02, 3.2, 1.34), 40, (0.0, 3.2, 1.45), 2.4)),
    # "Tôi là Dương, thực tập sinh"
    "toi_la_duong": dict(
        duong=((0.05, 3.0, 0.0), PI * 1.06, "duong_dung", 1),
        phu=[("doi_nam", 1.76, (-1.5, 7.0, 0.0), PI * 1.15, "duong_dung", 1), ("doi_nu", 1.68, (1.25, 8.0, 0.0), PI * 0.9, "duong_di_bo", 1),
             ("ong_cu", 1.66, (-2.3, 11.0, 0.12), PI * 1.3, "duong_dung", 1)],
        goc=("toi_la_duong", (0.42, 0.55, 1.34), (-0.06, 3.4, 1.28), 36, (0.05, 3.0, 1.45), 1.8),
        bang=11.5),
}


def dan_nhan_vat(ra, res, mau):
    """Xếp hàng toàn bộ dàn nhân vật để duyệt."""
    pho.dung()
    pho.anh_sang()
    hang_truoc = [("ong_cu", 1.66), ("doi_nam", 1.76), (None, 1.75), ("doi_nu", 1.68), ("bao_ve", 1.82)]
    hang_sau = [("bac_si", 1.76), ("ky_su", 1.80), ("me", 1.68), ("ba_tu", 1.60)]
    # Dương phải nạp TRƯỚC: hàm thay áo tìm vật liệu theo tên, nạp sau người khác sẽ thay nhầm áo của người nạp trước
    pho.goi_duong((0.0, 3.15, 0.0), PI, "duong_dung", 7, 1, 1.75, DONG_PHUC)
    for i, (ma, cao) in enumerate(hang_truoc):
        if ma is not None:
            pho.goi_phu(ma, cao, (-1.55 + i * 0.775, 3.35, 0.0), PI, "duong_dung", 1)
    for i, (ma, cao) in enumerate(hang_sau):
        pho.goi_phu(ma, cao, (-1.2 + i * 0.80, 4.75, 0.75), PI, "duong_dung", 1)
    pho.khoi((0.0, 4.85, 0.36), (3.8, 0.9, 0.76), "#D8C9A8")
    nen.SC.frame_set(1)
    pho.quay_cac_goc([("dan_nhan_vat", (0.0, -4.9, 2.1), (0.0, 3.8, 1.25), 39, (0.0, 3.6, 1.3), 8.0)], ra, res, mau)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    ra, ten = a[0], a[1]
    res = [int(v) for v in (a[2] if len(a) > 2 else "540x960").split("x")]
    mau = int(a[3]) if len(a) > 3 else 32
    if ten == "dan_nhan_vat":
        dan_nhan_vat(ra, res, mau)
        return
    c = CANH[ten]
    pho.dung()
    pho.anh_sang()
    p, h, dong, mat = c["duong"]
    nguoi = {"duong": pho.goi_duong(p, h, dong, 7, mat, 1.75, DONG_PHUC)}
    for nv in c["phu"]:
        nguoi[nv[0]] = pho.goi_phu(*nv)
    for ma, cam_xuc in c.get("dien", {}).items():
        dien(nguoi[ma], ma, cam_xuc)
    if "bang" in c:
        bang_ron(c["bang"])
    nen.SC.frame_set(7)
    pho.quay_cac_goc([c["goc"]], ra, res, mau)


main()
