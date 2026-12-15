"""Diễn xuất kiểu Rô cho nhân vật dùng rig Dương: một cảm xúc = mặt 2D (bộ 24, ve_mat_ro.py) + dáng toàn thân.
    from dien_xuat import dien;  dien(arm, "duong", "ngac_nhien")
arm là armature của nhân vật; mã là tên tệp trong tai-nguyen/mat_ro/. Góc xoay tính bằng độ, XYZ.
Quy ước xương: tay_tren x+ đưa tay ra trước/lên; z âm (tay R), dương (tay L) là dang ra; than x âm = cúi; cang x âm = gập gối; dau y = quay đầu."""
import math
import os

import bpy

from ve_mat_ro import TEN, COT, HANG

D = os.path.dirname(os.path.abspath(__file__))
MAT = os.path.join(D, "tai-nguyen", "mat_ro")

# Dáng nền kiểu Rô (chủ sở hữu chỉ ra 2026-12-15): tay giãn ra ~18°, khuỷu hơi cong, chân giãn và chùng nhẹ.
# Không đứng thẳng khép chân buông tay. Cảm xúc nào đặt xương nào thì ghi đè xương đó.
NEN = {"tay_tren.R": (4, 0, -18), "tay_tren.L": (4, 0, 18), "tay_duoi.R": (8, 0, 0), "tay_duoi.L": (8, 0, 0),
       "dui.R": (3, 0, -6), "dui.L": (3, 0, 6), "cang.R": (-6, 0, 0), "cang.L": (-6, 0, 0)}

# cảm xúc: (mặt, {xương: (x, y, z)})
CAM_XUC = {
    # dáng theo khung Rô mflANEFGv4o 43,2s: tay phải gập khuỷu đưa đồ ra trước, tay trái buông giãn, chân dạng
    "cam_do": ("binh_thuong", {"tay_tren.R": (4, 0, -12), "tay_duoi.R": (78, 0, 0), "tay_tren.L": (0, 0, 15), "tay_duoi.L": (4, 0, 0),
                               "dui.R": (0, 0, -8), "dui.L": (0, 0, 8), "cang.R": (-3, 0, 0), "cang.L": (-3, 0, 0)}),
    "binh_thuong": ("binh_thuong", {"dau": (0, 6, 3), "than": (0, 4, 0)}),
    "chao": ("vui", {"tay_tren.R": (0, 0, -142), "tay_duoi.R": (18, 0, -22), "tay_tren.L": (6, 0, 12), "dau": (0, 8, -10), "than": (0, 6, 5)}),
    "cuoi_lon": ("cuoi_tit", {"than": (11, 0, 0), "dau": (14, 0, -6), "tay_tren.R": (18, 0, -38), "tay_duoi.R": (62, 0, 0),
                              "tay_tren.L": (18, 0, 38), "tay_duoi.L": (62, 0, 0)}),
    "tu_man": ("tu_man", {"than": (6, -8, 0), "dau": (12, 10, -7), "tay_tren.R": (-6, 0, -42), "tay_duoi.R": (55, 0, 0),
                          "tay_tren.L": (-6, 0, 42), "tay_duoi.L": (55, 0, 0)}),
    "cuoi_nua": ("cuoi_nua", {"dau": (4, -18, 10), "than": (0, 10, -3), "tay_tren.R": (34, 0, 10), "tay_duoi.R": (108, 0, 0)}),
    "ngac_nhien": ("ngac_nhien", {"than": (13, 0, 0), "dau": (9, 0, 0), "tay_tren.R": (46, 0, -40), "tay_duoi.R": (66, 0, 0),
                                  "tay_tren.L": (46, 0, 40), "tay_duoi.L": (66, 0, 0), "dui.L": (14, 0, 0), "cang.L": (-22, 0, 0)}),
    "hoang": ("hoang", {"than": (9, 0, 4), "dau": (5, 0, -8), "tay_tren.R": (118, 0, -18), "tay_duoi.R": (48, 0, 0),
                        "tay_tren.L": (104, 0, 22), "tay_duoi.L": (60, 0, 0), "dui.R": (20, 0, 0), "cang.R": (-34, 0, 0)}),
    "khoc_oa": ("khoc_oa", {"than": (-8, 0, 3), "dau": (10, 0, 8), "tay_tren.R": (18, 0, -22), "tay_duoi.R": (20, 0, 0),
                            "tay_tren.L": (18, 0, 22), "tay_duoi.L": (20, 0, 0), "cang.R": (-10, 0, 0), "cang.L": (-10, 0, 0)}),
    "rung_rung": ("rung_rung", {"than": (-6, 0, 0), "dau": (-12, 6, 10), "tay_tren.R": (46, 0, 16), "tay_duoi.R": (96, 0, 0),
                                "tay_tren.L": (46, 0, -16), "tay_duoi.L": (96, 0, 0)}),
    "buon": ("buon", {"than": (-13, 0, 0), "dau": (-19, 10, 5), "tay_tren.R": (10, 0, -1), "tay_tren.L": (10, 0, 1)}),
    "gian": ("gian", {"than": (-9, 0, 0), "dau": (-8, 0, 0), "tay_tren.R": (-14, 0, -24), "tay_duoi.R": (24, 0, 0),
                      "tay_tren.L": (-14, 0, 24), "tay_duoi.L": (24, 0, 0)}),
    "quat": ("quat", {"than": (-17, 10, 0), "dau": (9, -8, 0), "tay_tren.R": (98, 0, -8), "tay_duoi.R": (8, 0, 0),
                      "tay_tren.L": (-30, 0, 20), "tay_duoi.L": (40, 0, 0), "dui.L": (18, 0, 0), "cang.L": (-20, 0, 0)}),
    "dau": ("dau", {"than": (-20, 0, -8), "dau": (-6, 0, 12), "tay_tren.R": (40, 0, 22), "tay_duoi.R": (88, 0, 0),
                    "tay_tren.L": (6, 0, 30), "cang.R": (-26, 0, 0), "dui.R": (16, 0, 0)}),
    "nghi_ngo": ("nghi_ngo", {"than": (4, -10, 0), "dau": (-3, 14, 13), "tay_tren.R": (44, 0, 22), "tay_duoi.R": (112, 0, 0),
                              "tay_tren.L": (16, 0, -20), "tay_duoi.L": (70, 0, 0)}),
    "met": ("met", {"than": (-19, 0, 0), "dau": (-15, 0, 10), "tay_tren.R": (22, 0, -2), "tay_tren.L": (22, 0, 2), "cang.R": (-12, 0, 0), "cang.L": (-12, 0, 0)}),
    "liec": ("liec", {"dau": (0, -20, 0), "than": (0, 6, 0)}),
    "ngai": ("ngai", {"than": (-3, 0, -5), "dau": (-7, 12, -12), "tay_tren.R": (0, 0, -148), "tay_duoi.R": (0, 0, -78),
                      "tay_tren.L": (14, 0, -4), "dui.L": (0, 0, 8)}),
    "quyet_tam": ("quyet_tam", {"than": (-4, 8, 0), "dau": (3, -6, 0), "tay_tren.R": (46, 0, -14), "tay_duoi.R": (104, 0, 0),
                                "tay_tren.L": (-10, 0, 18)}),
    "to_mo": ("to_mo", {"than": (-16, 0, 6), "dau": (10, 8, 15), "tay_tren.R": (-26, 0, -8), "tay_tren.L": (-26, 0, 8)}),
    "chan_ghet": ("chan_ghet", {"than": (10, 18, 0), "dau": (4, 22, -8), "tay_tren.R": (52, 0, -20), "tay_duoi.R": (70, 0, 0)}),
}


def vat_lieu_mat(arm):
    for o in arm.children_recursive:
        if o.type == "MESH":
            for s in o.material_slots:
                if s.material and s.material.name.startswith("mat_duong"):
                    return s.material
    raise KeyError("không thấy vật liệu mặt của " + arm.name)


def dat_mat(arm, ma, mat):
    """Đổi sang bảng 24 mặt của nhân vật `ma` và chọn ô `mat`."""
    nt = vat_lieu_mat(arm).node_tree
    if nt.animation_data:                       # bỏ driver 5 mặt cũ
        for fc in list(nt.animation_data.drivers):
            nt.animation_data.drivers.remove(fc)
    nt.nodes["anh"].image = bpy.data.images.load(os.path.join(MAT, ma + ".png"), check_existing=True)
    i = TEN.index(mat)
    mp = nt.nodes["o_mat"]
    mp.inputs["Scale"].default_value = (1 / COT, 1 / HANG, 1)
    mp.inputs["Location"].default_value = ((i % COT) / COT, (HANG - 1 - i // COT) / HANG, 0)


def dat_dang(arm, xuong):
    """Đặt dáng bằng tay (bỏ action đang gắn)."""
    arm.animation_data_clear()
    goc = dict(NEN)
    goc.update(xuong)
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = [math.radians(v) for v in goc.get(pb.name, (0, 0, 0))]
        pb.location = (0, 0, 0)


def dien(arm, ma, cam_xuc, giu_dang=False):
    """giu_dang=True: chỉ đổi mặt, giữ nguyên dáng/động tác đang có (ví dụ đang đi bộ)."""
    mat, xuong = CAM_XUC[cam_xuc]
    dat_mat(arm, ma, mat)
    if not giu_dang:
        dat_dang(arm, xuong)


# ---------------------------------------------------------------- cho nhân vật SỐNG theo thời gian
MAT_NOI = ("noi_a", "noi_o", "noi_e")
NOI_DUOC = {"binh_thuong", "vui", "to_mo", "liec"}                    # mặt mắt thường: được thay bằng miệng nói
KHONG_CHOP = {"nham", "tu_man", "cuoi_tit", "khoc_oa", "dau", "ngac_nhien", "hoang"}    # đã nhắm sẵn hoặc đang trợn mắt


def mat_luc(cam_xuc, t, noi=False, pha=0.0):
    """Mặt tại giây t: chớp mắt khoảng 3,4 s một lần (0,12 s); đang nói thì miệng đổi 9 lần/giây, xen nghỉ bằng mặt cảm xúc."""
    mat = CAM_XUC[cam_xuc][0]
    if mat not in KHONG_CHOP and (t + pha * 1.37) % 3.4 < 0.12:
        return "nham"
    if noi and mat in NOI_DUOC:
        k = int(t * 9 + pha * 5) % 5
        if k < 3:
            return MAT_NOI[(k + int(t * 2.3)) % 3]
    return mat


def song(arm, ma, cam_xuc, t, noi=False, pha=0.0, giu_dang=False):
    """Gọi MỖI KHUNG: mặt (chớp, nói) + dáng cảm xúc có thở, đổi trọng tâm, đầu nhúc nhích.
    pha khác nhau cho mỗi người (0, 1, 2...) để không ai cử động y hệt nhau. Chuyển cảm xúc thì đổi đúng vào từ nhấn trong lời."""
    dat_mat(arm, ma, mat_luc(cam_xuc, t, noi, pha))
    if giu_dang:
        return
    d = dict(NEN)
    d.update(CAM_XUC[cam_xuc][1])

    def cong(xuong, dx=0.0, dy=0.0, dz=0.0):
        x, y, z = d.get(xuong, (0, 0, 0))
        d[xuong] = (x + dx, y + dy, z + dz)
    tho = math.sin(2 * math.pi * 0.35 * t + pha)
    lac = math.sin(2 * math.pi * 0.19 * t + pha * 2.1)
    cong("than", 1.2 * tho, 3.0 * lac, 1.2 * lac)
    cong("dau", 1.5 * math.sin(2 * math.pi * 0.55 * t + pha) + (3.5 * math.sin(2 * math.pi * 2.2 * t) if noi else 0.0),
         5.0 * math.sin(2 * math.pi * 0.23 * t + pha * 1.7), 2.0 * lac)
    for tay, s in (("tay_tren.R", 1), ("tay_tren.L", -1)):
        cong(tay, 2.5 * tho + (5.0 * math.sin(2 * math.pi * 1.3 * t + s) if noi else 0.0), 0, 0)
    dat_dang(arm, d)
