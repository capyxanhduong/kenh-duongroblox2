"""Máy quay 37 cảnh (C01..C37) và ánh sáng từng cảnh. Máy là hàm của thời gian: trong cảnh nội suy tuyến tính giữa A và B.
Hai kiểu: 'abs' (vị trí máy A->B và điểm nhìn A->B, có thể là toạ độ hoặc ('ac', tên, (dx_phai, dy_truoc, dz)));
          'orb' (quay quanh mục tiêu: fr = tỉ lệ chiều cao người trong khung HOẶC d = khoảng cách, az độ so với hướng người, el độ).
Khung dọc 9:16, cảm biến dọc 36 mm: chiều cao khung tại khoảng cách d = d * 36 / tiêu cự.
"""
import math

from mathutils import Matrix, Quaternion, Vector

import dien
import nen
import the_gioi as tg
from nen import huong

CAO = 1.72
PHONG = tg.PHONG


def _p():
    cxT, cyT = PHONG["T"]
    cxK, cyK = PHONG["K"]
    cxB, cyB = PHONG["B"]
    return cxT, cyT, cxK, cyK, cxB, cyB


def tao_shots():
    cxT, cyT, cxK, cyK, cxB, cyB = _p()
    A = lambda n, o=(0, 0, 1.0): ("ac", n, o)
    P = lambda n: ("pt", n)
    S = {}

    def ab(ma, pa, pb, la, lb, lens=45, anh="sang", sub=None, roll=0.0, lu=1.0, ru=0.0):
        S[ma] = dict(k="abs", pa=pa, pb=pb, la=la, lb=lb, lens=lens, anh=anh, sub=sub, roll=roll, lu=lu, ru=ru)

    def ob(ma, tgt, a, b, lens=45, anh="sang", sub=None, roll=0.0, ru=0.0):
        S[ma] = dict(k="orb", tgt=tgt, a=a, b=b, lens=lens, anh=anh, sub=sub, roll=roll, ru=ru)

    # ---- mở: thị trấn, luật, cụ già, cả phố quên, nhà biến mất (C01-C07)
    ab("C01", (-90, -30, 70), (-30, 4.2, 3.2), (10, 6, 1.0), (22, 6.2, 1.6), (24, 40), "som")               # cẩu lao từ trời xuống phố
    ab("C02", (10, 6.6, 0.35), (24, 3.9, 0.40), (34, 2.0, 1.2), (31, 0.5, 1.2), 28, "som", ru=0.01)          # lướt thấp sát mặt đường
    ob("C03", A("cu", (0, 0, 1.0)), dict(fr=.36, az=100, el=-6), dict(fr=.40, az=82, el=-3), 45, "xien", "cu")  # cụ: góc thấp, quay chậm
    ab("C04", A("dan5", (0.3, 6.0, 1.5)), A("dan5", (0.3, 13.0, 1.7)), A("dan5", (0, 0, 1.4)), A("dan5", (0, 0, 1.4)), (28, 60.7), "nhat")                # dolly zoom: cả phố khựng
    ab("C05", (30, -4, 9.0), (30, -14, 1.8), (30, -34, 1.5), (30, -34, 2.0), 35, "chieu")                     # cẩu hạ vào hẻm tới nhà gỗ
    ab("C06", (30, -20, 1.0), (30, -23, 1.1), (30, -34, 2.2), (30, -34, 2.4), 45, ("chieu", "som"), ru=0.008)  # nhà tan, trời sáng dần
    ab("C07", (30, -39, 4.0), (30, -47, 8.0), (30, -20, 1.8), (30, -14, 2.0), 28, "nhat")                  # nhìn thẳng xuống chỗ trống, quay chậm
    # ---- nghề ghi nhớ đường (C08-C15)
    ob("C08", A("dan5", (0, 0, 1.0)), dict(fr=.40, az=20, el=3), dict(fr=.40, az=38, el=3), 45, "sang", "dan5")  # dân ngoái lại lo lắng
    ab("C09", (-90.6, -62.4, 2.6), (-90.3, -61.0, 1.15), (-90, -59.7, 1.7), (-90, -60.0, 0.85), 45, "sang")   # từ bảng lương xuống chồng tiền rơi
    ab("C10", ("ac", "bacsi", (4.8, 0.5, 1.4)), ("ac", "kysu", (4.8, 0.5, 1.4)), A("bacsi", (0, 0, 1.1)), A("kysu", (0, 0, 1.1)), 35, "sang", ru=0.012)  # trượt ngang theo hai người
    ab("C11", (-30, -6.0, 0.35), (-30, -7.6, 0.55), (-30, -18.9, 3.9), (-30, -18.9, 5.0), 28, "sang")         # góc thấp lên biển hiệu, đội đứng trước
    ab("C12", (-30, -1.0, 14), (-30, -5.5, 8.5), (-30, -10, 0.5), (-30, -12, 0.5), 28, "som")                 # từ trên cao: cả đội toả ra
    ob("C13", A("nv1", (0, 0, 0.9)), dict(fr=.40, az=0, el=8), dict(fr=.40, az=18, el=6), 28, "som", "nv1", ru=0.012)  # máy đi lùi trước mặt người đạp xe
    ab("C14", (-7.0, -11.8, 1.9), (-7.3, -12.6, 1.8), (-9.45, -17.0, 2.3), (-9.45, -17.0, 2.3), 35, "xien")   # qua vai nhân viên nhìn biển ngõ
    ab("C15", (-8.0, -14.60, 2.15), (-7.98, -14.64, 1.95), ("ac", "nv5", (0, 0.44, 1.12)), ("ac", "nv5", (0, 0.44, 1.12)), 45, "sang")  # sổ: chữ hiện dần
    # ---- bản đồ quý, người nhớ lại nhờ bản đồ (C16-C19)
    ab("C16", (cxT - 2, cyT - 0.8, 2.1), (cxT - 2.6, cyT + 3.2, 1.6), (cxT - 2, cyT + 4.77, 2.1), (cxT - 1.1, cyT + 4.77, 1.55), 45, "tr")  # đẩy vào: góc bản đồ sụt
    ob("C17", (cxT + 6.2, cyT + 0.4, 1.1), dict(d=1.9, az=60, el=4), dict(d=1.7, az=112, el=14), 45, "tr")   # quay quanh bản đồ và thỏi vàng
    ab("C18", (cxT + 3.0, cyT - 2.8, 1.6), (cxT + 4.0, cyT - 0.8, 1.7), A("baove", (0, 0, 1.5)), (cxT + 6.1, cyT + 0.4, 1.1), 45, "tr", lu=1.6)  # qua vai bảo vệ khoá tủ
    ob("C19", (14.8, 8.2, 1.0), dict(d=7.0, az=185, el=4), dict(d=6.0, az=170, el=4), 45, "sang")             # khách nhìn bản đồ, người dân chỉ đường
    # ---- Dương xuất hiện (C20-C23)
    ob("C20", A("duong", (0, 0, 1.0)), dict(fr=.40, az=12, el=-4), dict(fr=.40, az=-22, el=-2), 35, "sang", "duong")  # góc thấp trước mặt: Dương chào
    ob("C21", A("duong", (0, 0.14, 1.28)), dict(d=1.15, az=22, el=4), dict(d=0.95, az=10, el=6), 45, "sang", "duong")  # đại cận thẻ THỰC TẬP / 2 THÁNG
    ob("C22", A("duong", (0, 0, 0.9)), dict(fr=.32, az=90, el=22), dict(fr=.32, az=112, el=26), 35, "sang", "duong", ru=0.01)  # cao, trượt ngang: hồ phía sau
    ab("C23", (cxK + 0.2, cyK - 3.9, 1.75), (cxK + 2.4, cyK - 3.2, 1.8), (cxK, cyK - 4.85, 1.7), A("duong", (0, 0, 1.2)), 45, "tr", lu=2.2)  # từ tờ lịch sang Dương bê hộp
    # ---- phát hiện (C24-C29)
    ab("C24", (cxK - 1.9, cyK + 1.8, 0.25), (cxK - 1.3, cyK + 2.2, 0.3), (cxK - 0.6, cyK + 3.0, 1.0), (cxK - 0.4, cyK + 2.9, 1.5), 28, "tr", ru=0.012)  # góc thấp sát sàn
    ab("C25", (cxK - 1.8, cyK + 1.7, 1.2), (cxK - 1.4, cyK + 2.1, 1.15), (cxK - 0.75, cyK + 3.1, 1.03), (cxK - 0.75, cyK + 3.1, 1.03), 45, "tr")      # đại cận nhãn 1995 và bụi
    ab("C26", (cxK + 1.0, cyK + 0.5, 1.4), (cxK + 2.5, cyK - 0.5, 1.8), (cxK - 0.75, cyK + 4.0, 1.0), (cxK - 0.75, cyK + 4.0, 1.0), 35, "tr", roll=(4, 2), ru=0.02)  # nghiêng nhẹ, giật
    ab("C27", (cxB - 0.4, cyB - 2.2, 4.0), (cxB + 1.3, cyB - 1.8, 1.7), A("duong", (0, 0.2, 1.0)), (cxB + 0.7, cyB + 1.5, 1.0), 35, "tr", lu=1.0)  # từ trên bàn trượt sang màn hình
    ab("C28", (cxB - 0.5, cyB + 2.7, 1.35), (cxB - 0.45, cyB + 2.2, 1.3), (cxB - 0.4, cyB + 0.55, 1.22), (cxB - 0.4, cyB + 0.55, 1.22), (45, 75), "tr", "duong")  # đẩy+zoom: khựng lại
    ab("C29", (cxB - 0.4, cyB + 0.9, 2.7), (cxB - 0.4, cyB + 1.0, 2.2), P("dau_ngon"), P("dau_ngon"), 45, "tr")                      # bám đầu ngón tay trên bản đồ
    # ---- con đường hiện ra trong trí nhớ (C30-C32)
    ab("C30", (-30, 42.0, 6.0), (-30, 56, 8.5), P("dau_duong"), P("dau_duong"), 28, "hoi")                    # bay theo con đường mọc dần ra hồ
    ab("C31", (cxB - 0.4, cyB + 0.95, 2.6), (cxB - 0.4, cyB + 1.05, 2.2), P("dau_ngon"), P("dau_ngon"), 45, "tr")  # ngón tay gạch dưới nhãn
    ab("C32", (-30.0, 41.5, 1.5), (-30.0, 57, 2.0), (-30, 66, 1.4), (-30, 66, 1.6), 35, "hoi", ru=0.01)       # bay thấp giữa những bóng ma đang đi
    # ---- thực tế: bãi cỏ (C33-C37)
    ob("C33", A("duong", (0, 0, 0.9)), dict(fr=.32, az=90, el=22), dict(fr=.32, az=112, el=26), 35, "xam", "duong", ru=0.01)  # lặp bố cục C22 nhưng lạnh, không còn ai
    ab("C34", ("ac", "duong", (-0.6, -2.0, 1.6)), ("ac", "duong", (-0.2, -3.4, 2.1)), (-30, 48, 0.8), (-30, 48, 0.8), 35, "xam")   # sau lưng Dương nhìn quanh
    ab("C35", (-20, 36.4, 0.45), (-27, 40.0, 0.5), (-40, 52, 0.7), (-34, 52, 0.7), 45, "xam", ru=0.006)       # luồn thấp qua ngọn cỏ lay
    ob("C36", P("tay_xom"), dict(d=1.9, az=70, el=55), dict(d=1.6, az=50, el=60), 45, "xam")                   # tay gạt cỏ lộ đất trần
    ab("C37", (-30, 31.5, 1.8), (-30, 23.5, 3.4), (-30, 42, 1.4), (-30, 46, 1.1), 45, "xam")                  # Dương giơ bản đồ 1995 trước bãi cỏ, máy lùi lên cao
    return S


SHOTS = {}

ANH = {   # màu mặt trời, cường độ, độ cao (độ), hướng (độ), màu trời, cường độ trời
    "som": ((1.0, .78, .55), 3.0, 18, 120, (.72, .78, .92), 1.0),
    "sang": ((1.0, .95, .85), 3.6, 45, 140, (.6, .75, .95), 1.0),
    "xien": ((1.0, .85, .65), 3.4, 28, 200, (.65, .75, .92), 1.0),
    "chieu": ((1.0, .70, .40), 3.0, 14, 250, (.85, .70, .62), 1.0),
    "nhat": ((.90, .92, .95), 2.2, 50, 140, (.78, .82, .88), 1.0),
    "xam": ((.78, .82, .88), 1.8, 55, 140, (.62, .66, .72), 1.0),
    "hoi": ((1.0, .82, .45), 3.0, 30, 160, (.95, .80, .55), 1.0),
    "tr": ((1.0, 1.0, 1.0), 0.5, 60, 140, (.35, .35, .38), 0.6),
}

SUN = None
WORLD = None
CAM = None


def khoi_tao(w, h):
    """Tạo máy, mặt trời, trời."""
    import bpy
    global SUN, WORLD, CAM, SHOTS
    SHOTS = tao_shots()
    cd = bpy.data.cameras.new("may")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 2000
    CAM = bpy.data.objects.new("may", cd)
    nen.SC.collection.objects.link(CAM)
    nen.SC.camera = CAM
    sd = bpy.data.lights.new("mat_troi", "SUN")
    sd.angle = math.radians(2.0)
    SUN = bpy.data.objects.new("mat_troi", sd)
    nen.SC.collection.objects.link(SUN)
    WORLD = bpy.data.worlds.new("troi")
    WORLD.use_nodes = True
    nen.SC.world = WORLD


def ma_tai(t):
    last = None
    for ma, (a, b) in dien.TG.items():
        if a <= t < b:
            return ma
        last = ma
    return last


def _ref(r, t):
    if isinstance(r, tuple) and len(r) == 2 and r[0] == "pt":
        return Vector(dien.PTS.get(r[1], Vector((0, 0, 1)))), 0.0
    if isinstance(r, tuple) and len(r) == 3 and r[0] == "ac":
        c = dien.NGUOI[r[1]]
        pos = Vector(c.goc.location)
        h = c.goc.rotation_euler.z
        fw = huong(h)
        rt = Vector((fw.y, -fw.x, 0))
        o = r[2]
        return pos + rt * o[0] + fw * o[1] + Vector((0, 0, o[2])), h
    return Vector(r), 0.0


def _lerp(a, b, u):
    return a + (b - a) * u


def _bien(v, u):
    return _lerp(v[0], v[1], u) if isinstance(v, (tuple, list)) else v


def _rung(t, a):
    if a <= 0:
        return Vector((0, 0, 0))
    return Vector((math.sin(t * 7.3) + 0.6 * math.sin(t * 13.1 + 1.0), math.sin(t * 6.1 + 2.0) + 0.5 * math.sin(t * 11.7),
                   0.5 * math.sin(t * 9.3 + 4.0))) * a


def tinh_may(ma, t):
    """Trả (vị trí, điểm nhìn, tiêu cự, roll độ, u)."""
    sp = SHOTS[ma]
    t0, t1 = dien.TG[ma]
    u = max(0.0, min(1.0, (t - t0) / max(t1 - t0, 1e-6)))
    lens = _bien(sp["lens"], u)
    roll = _bien(sp["roll"], u)
    if sp["k"] == "abs":
        pa, _ = _ref(sp["pa"], t)
        pb, _ = _ref(sp["pb"], t)
        la, _ = _ref(sp["la"], t)
        lb, _ = _ref(sp["lb"], t)
        return pa.lerp(pb, u) + _rung(t, sp.get("ru", 0)), la.lerp(lb, min(1.0, u * sp.get("lu", 1.0))), lens, roll, u
    tgt, h = _ref(sp["tgt"], t)
    a, b = sp["a"], sp["b"]
    az = math.radians(_lerp(a["az"], b["az"], u))
    el = math.radians(_lerp(a["el"], b["el"], u))
    if "fr" in a:
        fr = _lerp(a["fr"], b["fr"], u)
        d = CAO * lens / (36.0 * fr)
    else:
        d = _lerp(a["d"], b["d"], u)
    fw = huong(h + az)
    pos = tgt + fw * (d * math.cos(el)) + Vector((0, 0, d * math.sin(el)))
    return pos + _rung(t, sp.get("ru", 0)), tgt, lens, roll, u


PUSH = 0.08   # mặc định của kênh Rô: đẩy vào chậm khoảng 8% trong mỗi cảnh, không rung


def dat_may(ma, t):
    pos, look, lens, roll, u = tinh_may(ma, t)
    if not SHOTS[ma].get("khong_day"):
        pos = pos.lerp(look, PUSH * u)
    CAM.location = pos
    d = look - pos
    q = d.to_track_quat("-Z", "Y")
    if abs(roll) > 1e-6:
        q = q @ Quaternion((0, 0, 1), math.radians(roll))
    CAM.rotation_mode = "QUATERNION"
    CAM.rotation_quaternion = q
    CAM.data.lens = lens
    return pos, look, lens, u


def dat_anh(ma, t=None):
    spec = SHOTS[ma]["anh"]
    if isinstance(spec, (tuple, list)):
        t0, t1 = dien.TG[ma]
        u = 0.0 if t is None else max(0.0, min(1.0, (t - t0) / max(t1 - t0, 1e-6)))
        A_, B_ = ANH[spec[0]], ANH[spec[1]]
        c = tuple(_lerp(A_[0][i], B_[0][i], u) for i in range(3))
        e = _lerp(A_[1], B_[1], u)
        el = _lerp(A_[2], B_[2], u)
        az = _lerp(A_[3], B_[3], u)
        tc = tuple(_lerp(A_[4][i], B_[4][i], u) for i in range(3))
        te = _lerp(A_[5], B_[5], u)
    else:
        c, e, el, az, tc, te = ANH[spec]
    SUN.data.color = c
    SUN.data.energy = e
    SUN.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    bg = WORLD.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (tc[0] ** 2.2, tc[1] ** 2.2, tc[2] ** 2.2, 1)
    bg.inputs[1].default_value = te


def mau_chua(chu_ki=5):
    """Mẫu vị trí máy ngoài trời (x, y) để thế giới tránh đặt nhà/cây (hàm chua)."""
    out = []
    for ma, (a, b) in dien.TG.items():
        if ma not in SHOTS:
            continue
        for i in range(chu_ki + 1):
            t = a + (b - a) * i / chu_ki
            dien.ap_dung(t)
            pos, look, lens, roll, u = tinh_may(ma, t)
            if pos.x < 150:
                out.append((pos.x, pos.y))
    return out
