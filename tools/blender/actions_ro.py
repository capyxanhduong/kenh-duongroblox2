"""18 hành động theo thời gian cho rig Dương, cộng trên dáng nền NEN của dien_xuat, và đổi mặt đúng giây.

    goc = dang("di_bo", t)                 # {xương: (x, y, z) độ}
    ap_dang(arm, goc)                      # chỉ đặt xoay, KHÔNG xoá keyframe / scale
    doi_mat_moc(arm, "duong", [[0, "vui"], [0.7, "to_mo"]], t)

t tính bằng giây từ đầu shot. Đầu (dau) đi trước thân LEAD giây (Head-Turn Lead).
"""
import math

import dien_xuat

LEAD = 0.14
HANH_DONG = ("dung_tho", "di_bo", "dung_noi", "dua_do_truoc", "cui_nhin", "giat_minh_lui", "chi_tay", "ngai",
             "chay", "ngoi_giuong", "ngoi_ghe", "cam_1_tay", "cam_2_tay", "quay_dau", "om_tai", "dap_ban",
             "ngoi_sup", "voi_mo_cua")
# ngoi_giuong / ngoi_ghe / ngoi_sup / chay: sau ap_dang gọi chinh_rig_ro.cham_dat(arm, độ_cao_mặt_đỡ)


def _em(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _ra(x):
    """Ease-out: bật nhanh rồi êm."""
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def _tron(a, b, k):
    return tuple(i + (j - i) * k for i, j in zip(a, b))


def _cong(d, xuong, x=0.0, y=0.0, z=0.0):
    a = d.get(xuong, (0, 0, 0))
    d[xuong] = (a[0] + x, a[1] + y, a[2] + z)


def _toi(d, dich, k, k_dau):
    """Đưa dáng d tiến tới dich; riêng đầu dùng hệ số k_dau (đi trước)."""
    for xuong, v in dich.items():
        d[xuong] = _tron(d.get(xuong, (0, 0, 0)), v, k_dau if xuong == "dau" else k)


def dang(ten, t, pha=0.0):
    if ten not in HANH_DONG:
        raise KeyError("hành động %r chưa có; có: %s" % (ten, ", ".join(HANH_DONG)))
    d = dict(dien_xuat.NEN)
    tho = math.sin(2 * math.pi * 0.35 * t + pha)

    if ten == "di_bo":
        w = 2 * math.pi * 1.25 * t + pha
        s = math.sin(w)
        d["dui.R"], d["dui.L"] = (26 * s, 0, -3), (-26 * s, 0, 3)
        d["cang.R"] = (-6 - 30 * max(0.0, math.cos(w)), 0, 0)
        d["cang.L"] = (-6 - 30 * max(0.0, -math.cos(w)), 0, 0)
        d["tay_tren.R"], d["tay_tren.L"] = (-28 * s, 0, -10), (28 * s, 0, 10)
        d["tay_duoi.R"], d["tay_duoi.L"] = (18 - 8 * s, 0, 0), (18 + 8 * s, 0, 0)
        _cong(d, "than", -3, 6 * s, 0)
        _cong(d, "dau", 2, -7 * math.sin(w + 2 * math.pi * 1.25 * LEAD), 0)
    elif ten == "dung_noi":
        g = math.sin(2 * math.pi * 1.15 * t + pha)
        d["tay_tren.R"], d["tay_duoi.R"] = (30 + 9 * g, 0, -16), (84 + 12 * g, 0, 0)
        d["tay_tren.L"], d["tay_duoi.L"] = (5 - 3 * g, 0, 18), (16 - 6 * g, 0, 0)
        _cong(d, "than", 0, 5 * math.sin(2 * math.pi * 0.4 * t), 0)
        _cong(d, "dau", 3.5 * math.sin(2 * math.pi * 2.0 * t), 7 * math.sin(2 * math.pi * 0.4 * (t + LEAD)), 4 * g)
    elif ten == "dua_do_truoc":
        k, kd = _ra((t - 0.1) / 0.55), _ra((t - 0.1 + LEAD) / 0.55)
        _toi(d, {"tay_tren.R": (36, 0, -6), "tay_duoi.R": (80, 0, 0), "tay_tren.L": (2, 0, 14),
                 "than": (-6, -5, 0), "dau": (-5, -8, 5)}, k, kd)
    elif ten == "cui_nhin":
        k, kd = _em(t / 0.6), _em((t + LEAD) / 0.6)
        _toi(d, {"than": (-8, 0, 0), "dau": (-9, 4, 5), "tay_tren.R": (5, 0, -18), "tay_duoi.R": (16, 0, 0),
                 "tay_tren.L": (5, 0, 18), "tay_duoi.L": (16, 0, 0)}, k, kd)
    elif ten == "giat_minh_lui":
        lay = _em(t / 0.12) * (1 - _em((t - 0.12) / 0.1))          # lấy đà: hơi chúi tới
        k, kd = _ra((t - 0.45) / 0.28), _ra((t - 0.45 + LEAD) / 0.28)
        _cong(d, "than", -4 * lay)
        _toi(d, {"than": (14, 0, 3), "dau": (10, -6, -7), "tay_tren.R": (58, 0, -46), "tay_duoi.R": (72, 0, 0),
                 "tay_tren.L": (52, 0, 46), "tay_duoi.L": (78, 0, 0), "dui.L": (15, 0, 6), "cang.L": (-22, 0, 0)}, k, kd)
    elif ten == "chi_tay":
        k, kd = _ra((t - 0.1) / 0.4), _ra((t - 0.1 + LEAD) / 0.4)
        _toi(d, {"tay_tren.R": (102, 0, -7), "tay_duoi.R": (6, 0, 0), "tay_tren.L": (-6, 0, 30), "tay_duoi.L": (24, 0, 0),
                 "than": (-5, 8, 0), "dau": (-5, -6, -6)}, k, kd)
        _cong(d, "tay_tren.R", 3 * math.sin(2 * math.pi * 1.8 * t) * k)
    elif ten == "ngai":
        k, kd = _em(t / 0.5), _em((t + LEAD) / 0.5)
        # gãi đầu bằng tay TRÁI (đối xứng cảm xúc "ngai"): tay phải ở phía máy không che mặt
        lat = {"than": (-3, 0, 5), "dau": (-7, -12, 12), "tay_tren.L": (0, 0, 148), "tay_duoi.L": (0, 0, 78),
               "tay_tren.R": (14, 0, -8), "dui.R": (0, 0, -8)}
        _toi(d, lat, k, kd)
        _cong(d, "tay_duoi.L", 0, 0, 6 * math.sin(2 * math.pi * 2.2 * t) * k)     # gãi đầu

    elif ten == "chay":
        w = 2 * math.pi * 2.1 * t + pha
        s = math.sin(w)
        d["dui.R"], d["dui.L"] = (48 * s, 0, -3), (-48 * s, 0, 3)
        d["cang.R"] = (-12 - 68 * max(0.0, math.cos(w)), 0, 0)
        d["cang.L"] = (-12 - 68 * max(0.0, -math.cos(w)), 0, 0)
        d["tay_tren.R"], d["tay_tren.L"] = (-52 * s, 0, -12), (52 * s, 0, 12)
        d["tay_duoi.R"], d["tay_duoi.L"] = (72 - 14 * s, 0, 0), (72 + 14 * s, 0, 0)
        d["than"] = (-17, 8 * s, 0)
        d["dau"] = (13, -8 * math.sin(w + 2 * math.pi * 2.1 * LEAD), 0)
    elif ten == "ngoi_giuong":
        d["dui.R"], d["dui.L"] = (86, 0, -5), (86, 0, 5)
        d["cang.R"] = d["cang.L"] = (0, 0, 0)
        d["than"] = (2 + 2.0 * math.sin(2 * math.pi * 0.7 * t), 0, 0)
        d["tay_tren.R"], d["tay_tren.L"] = (14, 0, -20), (14, 0, 20)
        d["tay_duoi.R"] = d["tay_duoi.L"] = (20, 0, 0)
    elif ten == "ngoi_ghe":
        d["dui.R"], d["dui.L"] = (85, 0, -5), (85, 0, 5)
        d["cang.R"] = d["cang.L"] = (-85, 0, 0)
        d["than"] = (-2, 0, 0)
        d["tay_tren.R"], d["tay_tren.L"] = (20, 0, -17), (20, 0, 17)
        d["tay_duoi.R"] = d["tay_duoi.L"] = (48, 0, 0)
    elif ten == "cam_1_tay":
        k, kd = _ra(t / 0.45), _ra((t + LEAD) / 0.45)
        _toi(d, {"tay_tren.R": (22, 0, -8), "tay_duoi.R": (82, 0, 0), "tay_tren.L": (3, 0, 17),
                 "tay_duoi.L": (10, 0, 0), "than": (0, -4, 0), "dau": (-5, -6, 3)}, k, kd)
    elif ten == "cam_2_tay":
        g = math.sin(2 * math.pi * 1.6 * t + pha)
        d["tay_tren.R"], d["tay_tren.L"] = (36, 0, -6), (36, 0, 6)
        d["tay_duoi.R"], d["tay_duoi.L"] = (72 + 5 * g, 0, 0), (72 + 5 * g, 0, 0)
        d["than"] = (-3, 2.5 * g, 0)
        d["dau"] = (-9, 3 * math.sin(2 * math.pi * 1.6 * (t + LEAD) + pha), 0)
    elif ten == "quay_dau":
        dau = 36 * _ra(t / 0.15)                      # đầu tới đích trong 0,15 s đầu
        than = 26 * _em((t - 0.15) / 0.55)            # thân theo sau, đầu trả bớt để hướng nhìn không đổi
        d["than"] = (0, than, 0)
        d["dau"] = (0, dau - than, 0)
    elif ten == "om_tai":
        k, kd = _ra(t / 0.35), _ra((t + LEAD) / 0.35)
        run = math.sin(2 * math.pi * 5.0 * t) * k
        _toi(d, {"tay_tren.R": (118, 0, -4), "tay_duoi.R": (100, 0, 0), "tay_tren.L": (118, 0, 4),
                 "tay_duoi.L": (100, 0, 0), "than": (-11, 0, 0), "dau": (-8, 0, 0), "cang.R": (-12, 0, 0),
                 "cang.L": (-12, 0, 0)}, k, kd)
        _cong(d, "dau", 0, 3.0 * run, 0)
    elif ten == "dap_ban":
        nhac, dap = _ra(t / 0.15), _em((t - 0.17) / 0.09)           # lấy đà rồi đập
        nay = math.sin(math.pi * min(1.0, max(0.0, (t - 0.26) / 0.18)))
        tren = 4 + 108 * nhac - 76 * dap + 7 * nay                  # 112 độ khi nhấc, 36 độ khi chạm
        d["tay_tren.R"] = (tren, 0, -14)
        d["tay_duoi.R"] = (8 + 46 * nhac - 16 * dap, 0, 0)
        d["than"] = (4 * nhac - 16 * dap, 6 * nhac - 6 * dap, 0)
        d["dau"] = (3 * nhac - 12 * _em((t - 0.17 + LEAD) / 0.09), 0, 0)
        d["tay_tren.L"] = (4, 0, 22)
    elif ten == "ngoi_sup":
        k, kd = _ra(t / 0.55), _ra((t + LEAD) / 0.55)
        _toi(d, {"dui.R": (68, 0, -7), "dui.L": (68, 0, 7), "cang.R": (-128, 0, 0), "cang.L": (-128, 0, 0),
                 "than": (-20, 0, 3), "dau": (-24, 6, 6), "tay_tren.R": (30, 0, -16), "tay_duoi.R": (14, 0, 0),
                 "tay_tren.L": (30, 0, 16), "tay_duoi.L": (14, 0, 0)}, k, kd)
    elif ten == "voi_mo_cua":
        k, kd = _ra(t / 0.5), _ra((t + LEAD) / 0.5)
        _toi(d, {"tay_tren.R": (86, 0, -4), "tay_duoi.R": (4, 0, 0), "tay_tren.L": (-12, 0, 20), "tay_duoi.L": (18, 0, 0),
                 "than": (-10, 10, 0), "dau": (-2, -9, 0), "dui.L": (13, 0, 6), "cang.L": (-14, 0, 0),
                 "dui.R": (-9, 0, -6)}, k, kd)

    # thở và đổi trọng tâm nhẹ cho mọi hành động (không để khung nào đứng im)
    _cong(d, "than", 1.3 * tho, 1.8 * math.sin(2 * math.pi * 0.19 * t + pha * 2.1), 0)
    _cong(d, "dau", 1.5 * math.sin(2 * math.pi * 0.5 * t + pha + 2 * math.pi * 0.5 * LEAD), 0, 0)
    for tay in ("tay_tren.R", "tay_tren.L"):
        _cong(d, tay, 1.6 * tho, 0, 0)
    return d


def ap_dang(arm, goc):
    """Đặt xoay pose. Không đụng scale (tỷ lệ Rô) và không xoá animation (khác dien_xuat.dat_dang)."""
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = [math.radians(v) for v in goc.get(pb.name, (0, 0, 0))]
        pb.location = (0, 0, 0)


def mat_tai(moc_mat, t):
    """Tên mặt đang hiệu lực tại giây t theo danh sách [[t_giay, tên], ...]."""
    ten = moc_mat[0][1]
    for moc, mat in sorted(moc_mat, key=lambda m: m[0]):
        if t + 1e-6 >= moc:
            ten = mat
    return ten


def doi_mat_moc(arm, ma, moc_mat, t, noi=False, pha=0.0):
    """Đổi mặt tức thì đúng giây trong shot, giữ chớp mắt / mấp máy của dien_xuat.mat_luc."""
    ten = mat_tai(moc_mat, t)
    # mat_luc nhận tên CẢM XÚC, ở đây là tên MẶT: mượn một cảm xúc dùng đúng mặt đó, mặt không thuộc cảm xúc nào thì giữ nguyên
    cam_xuc = next((k for k, (m, _) in dien_xuat.CAM_XUC.items() if m == ten), None)
    if cam_xuc:
        ten = dien_xuat.mat_luc(cam_xuc, t, noi, pha)
    elif noi or (t + pha * 1.37) % 3.4 < 0.12:
        k = int(t * 9 + pha * 5) % 5
        if (t + pha * 1.37) % 3.4 < 0.12:
            ten = "nham"
        elif k < 3 and ten in ("vui",):
            ten = dien_xuat.MAT_NOI[(k + int(t * 2.3)) % 3]
    dien_xuat.dat_mat(arm, ma, ten)
