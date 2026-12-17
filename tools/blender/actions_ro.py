"""8 hành động theo thời gian cho rig Dương, cộng trên dáng nền NEN của dien_xuat, và đổi mặt đúng giây.

    goc = dang("di_bo", t)                 # {xương: (x, y, z) độ}
    ap_dang(arm, goc)                      # chỉ đặt xoay, KHÔNG xoá keyframe / scale
    doi_mat_moc(arm, "duong", [[0, "vui"], [0.7, "to_mo"]], t)

t tính bằng giây từ đầu shot. Đầu (dau) đi trước thân LEAD giây (Head-Turn Lead).
"""
import math

import dien_xuat

LEAD = 0.14
HANH_DONG = ("dung_tho", "di_bo", "dung_noi", "dua_do_truoc", "cui_nhin", "giat_minh_lui", "chi_tay", "ngai")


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
               "tay_tren.R": (14, 0, 4), "dui.R": (0, 0, -8)}
        _toi(d, lat, k, kd)
        _cong(d, "tay_duoi.L", 0, 0, 6 * math.sin(2 * math.pi * 2.2 * t) * k)     # gãi đầu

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
