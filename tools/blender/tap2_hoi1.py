"""Tập 2 "Tháp Ánh Sáng Của Người Bất Tử": Hồi 1, quảng trường giả (quang_truong_gia) và cụm C01–C03.
Dựng đúng prompt/giao-an-phim-ngan-duong.md (Tầng 1) và Bảng Đạo Diễn 8 cột của tập; Dương theo chuan-duong.md.

blender -b --factory-startup --python-exit-code 1 -P tap2_hoi1.py -- --ra <thư mục> \
        [--canh C01,C02,C03] [--u 0,1] [--res 540x960] [--mau 16] [--kiem] [--luu-blend]

  --canh      cảnh cần dựng ảnh tĩnh (mặc định cả ba)
  --u         vị trí trong cảnh, 0 = đầu, 1 = cuối (đường máy nội suy giữa hai đầu, êm đầu êm cuối)
  --kiem      chạy check_intersect (BVH) và check_safe_frame (vùng an toàn 9:16) cho từng cảnh, ghi kiem-t2-hoi1.json
  --luu-blend lưu quang_truong_gia.blend (cảnh dùng chung Hồi 1) vào thư mục ra
Thời lượng cảnh dưới đây là DỰ KIẾN theo số chữ của lời đọc (chưa có file giọng, chưa có mốc từ). Có giọng thì chạy
faster-whisper rồi sửa TG trong CANH.
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import check_intersect
import check_safe_frame
import tap2_chung as chung
import goc_pho_ro as pho
import anh_sang_ro as AS
import dang_duong
import lookdev_ro
import nen
import vat_lieu_ro as VL
from dien_xuat import dat_dang, dat_mat, dien

hx = pho.hx
rnd = random.Random(2)

# ------------------------------------------------------------ bảng màu Hồi 1 (Bảng 8 cột, mục 2)
DA_QT = "#7D8A9E"          # đá xám xanh mát; gờ đậm #536073
GO = "#A68B6B"             # nhà gỗ
AO_ONG = "#6E5239"         # áo ông nội
DINH = "#FFD54F"           # đỉnh tháp
SO_SANG = "#FFE680"        # bảng số phát sáng
TX, TY = 0.0, 22.0         # tâm tháp
MAT_CONG = 13.6            # y mặt trước nhà cổng
BANG_SO = None
DEN = {}                   # đèn của preset DEM_XANH (anh_sang_ro.ap_dung trả về)
LAMP = []                  # (bóng đèn cột, đèn điểm)
CUONG_DO = 1.0             # nhân mọi đèn của preset (chỉnh nhanh)
TROI_CUONG = 1.0           # nhân độ sáng chiếu sáng của bầu trời
BANG_TAM = None
CUA = []                   # hai cánh cửa đá
CUA_CT = []                # nẹp, đinh tán, tay nắm (chỉ hiện khi cửa đóng)
NV = {}                    # nhân vật theo tên


def khoi(loc, size, mau, rot=(0, 0, 0), rough=0.6, emit=0.0, kieu=None, kind="cube", alpha=1.0):
    return nen.vat("k", kind, loc, size, rot, rgb=hx(mau), rough=rough, emit=emit, kieu=kieu, alpha=alpha)


_VLC = {}


def vl(o, ham, *a, ti=1.0, **kw):
    """Gắn vật liệu thủ tục của vat_lieu_ro lên vật `o`. Object coords là khối đơn vị nên tỷ lệ = kích thước thật x ti
    (ti số hoặc bộ 3). Cùng loại + cùng kích thước thì dùng chung một vật liệu."""
    t3 = tuple(ti) if isinstance(ti, (tuple, list)) else (ti,) * 3
    s3 = tuple(round(abs(v) * k, 2) for v, k in zip(o.scale, t3))
    key = (ham.__name__, a, tuple(sorted(kw.items())), s3)
    if key not in _VLC:
        _VLC[key] = ham(*a, ti_le=s3, **kw)
    o.material_slots[0].material = _VLC[key]
    return o


def toi_mau(h, k):
    c = hx(h)
    return "#%02X%02X%02X" % tuple(int(round(min(1.0, v * k) * 255)) for v in c)


# ------------------------------------------------------------ nhóm vật để xoay cả dãy nhà
def vat_moi(truoc):
    return [o for o in bpy.data.objects if o not in truoc]


def xoay_nhom(ds, goc):
    bpy.context.view_layer.update()
    m = Matrix.Rotation(goc, 4, "Z")
    for o in ds:
        o.matrix_world = m @ o.matrix_world


# ------------------------------------------------------------ mặt đất và quảng trường
def mat_dat():
    nen_qt = khoi((0, 8, -0.28), (42, 50, 0.5), DA_QT, rough=0.85)                    # nền quảng trường: đá lát nhiều sắc độ (shader)
    vl(nen_qt, VL.da_lat, "#7D8A9E", "#536073", ti=0.4)
    khoi((0, 8, -0.60), (260, 260, 0.50), "#3E4A5C", rough=0.95)
    d1 = khoi((TX, TY, -0.02), (14.8, 14.8, 0.04), "#6C7A91", rough=0.8, kind="cyl")  # đĩa quanh chân tháp
    vl(d1, VL.da_lat, "#6C7A91", "#46536A", ti=0.35)
    d2 = khoi((TX, TY, 0.0), (10.6, 10.6, 0.04), "#536073", rough=0.8, kind="cyl")
    vl(d2, VL.da_lat, "#536073", "#3A4558", ti=0.3)
    for k in range(48):                                                              # tia nắng lát đá toả từ tháp, dẫn mắt ra tiền cảnh
        a = k * math.pi / 24
        if math.sin(a) > 0.2:
            continue
        r_cuoi = 30.0
        if abs(math.cos(a)) > 1e-3:
            r_cuoi = min(r_cuoi, 13.2 / abs(math.cos(a)))
        if math.sin(a) < -1e-3:
            r_cuoi = min(r_cuoi, (TY + 12.5) / abs(math.sin(a)))
        dai = r_cuoi - 10.2
        if dai < 2.0:
            continue
        r = 10.2 + dai / 2
        khoi((TX + r * math.cos(a), TY + r * math.sin(a), 0.012), (0.24, dai, 0.03), "#A5B2C6",
             rot=(0, 0, a - math.pi / 2), rough=0.75)
    for i in range(-5, 6):                                                           # đá bó lối đi giữa quảng trường
        for s_ in (-1, 1):
            khoi((s_ * 1.45, 1.0 + i * 1.15 + 5.8, 0.03), (0.2, 1.05, 0.07), "#9FB0C8", rough=0.7)
    khoi((0, MAT_CONG - 1.55, 0.09), (5.6, 1.0, 0.18), "#8A98AC", rough=0.75, kieu="tuong")
    khoi((0, MAT_CONG - 0.95, 0.20), (5.2, 0.9, 0.40), "#7A889C", rough=0.75)


def den_cot(x, y, cao=3.6):
    khoi((x, y, cao / 2), (0.14, 0.14, cao), "#3A3530", kind="cyl")
    khoi((x, y, 0.15), (0.34, 0.34, 0.3), "#4A443C", kind="cyl")
    khoi((x, y, cao + 0.05), (0.56, 0.56, 0.12), "#3A3530")
    bong = khoi((x, y, cao + 0.42), (0.46, 0.46, 0.62), "#FFD479", emit=1.6, rough=0.4)
    khoi((x, y, cao + 0.82), (0.62, 0.62, 0.10), "#3A3530")
    ld = bpy.data.lights.new("den_pho", "POINT")                 # tắt (0 W) ở cảnh ban ngày, bật ở cảnh tối
    ld.energy, ld.color, ld.shadow_soft_size = 0.0, hx("#FFD479"), 0.3
    lo = bpy.data.objects.new("den_pho", ld)
    nen.SC.collection.objects.link(lo)
    lo.location = (x, y, cao + 0.4)
    LAMP.append((bong, ld))


# ------------------------------------------------------------ nhà quanh quảng trường
VAN = ["#8E4B24", "#7C3F1C", "#9A5630"]
GACH = ["#B5573A", "#A04830", "#C26446"]
MAU_NHA = ["#7C3F1C", "#8A4A24", "#6E3818", "#93522B", "#7C3F1C", "#85461F", "#703A19"]      # gỗ nâu đỏ đậm
CUA_MAU = ["#1F3A6E", "#2E6E5C", "#8A2E22", "#2B5C9A", "#2E7D4F"]
HIEN = ["#C9422B", "#2B6CB0", "#E0A526", "#2E8B57", "#C9422B"]
BIEN = [("TIỆM ĐÈN", "#1B2E5E"), ("QUÁN TRÀ", "#1B2E5E"), ("TIỆM THUỐC", "#1B2E5E"), ("BÁNH MÌ", "#1B2E5E"),
        ("HIỆU VẢI", "#1B2E5E"), ("TIỆM GỐM", "#1B2E5E"), ("NHÀ TRỌ", "#1B2E5E")]          # biển navy viền vàng
pho.MAU_KINH, pho.PHAT_KINH, pho.MAU_VET_KINH = "#FFD97D", 1.3, "#FFF0B8"                   # cửa sổ sáng đèn vàng ấm
pho.MAU_NGOI = ("#C9422B", "#B03822")                                                        # ngói đỏ gạch tươi
pho.MAU_VIEN_BIEN = "#E0B040"                                                                # viền biển vàng


def day_nha(n, xf, y_dau, rong_ds, bien_lech=0):
    """Một dãy nhà mặt tiền thẳng hàng; rong_ds là bề rộng từng căn."""
    y = y_dau
    for i, w in enumerate(rong_ds):
        tang = 1 + (i * 2 + (3 if n > 0 else 1)) % 3
        kieu = ("phang", "gach", "van")[(i + bien_lech) % 3]
        phu = GACH if kieu == "gach" else (VAN if kieu == "van" else ())
        co_bien = (i + bien_lech) % 2 == 0
        mau_go = MAU_NHA[(i * 3 + bien_lech) % len(MAU_NHA)]
        truoc = set(bpy.data.objects)
        pho.nha(n, xf, y, y + w, tang, mau_go, kieu, phu,
                CUA_MAU[(i + bien_lech) % len(CUA_MAU)],
                hien=HIEN[(i + bien_lech) % len(HIEN)] if i % 3 != 1 else None,
                ten=BIEN[(i + bien_lech) % len(BIEN)] if co_bien else None, mai=True)
        tuong = max(vat_moi(truoc), key=lambda o: o.scale.x * o.scale.y * o.scale.z)      # khối tường chính của căn nhà
        if kieu == "gach":
            vl(tuong, VL.gach, GACH[(i + bien_lech) % 3], "#3A2218", xoay=VL.MAT_YZ)
        else:
            vl(tuong, VL.van_go, mau_go, toi_mau(mau_go, 0.72), ti=(1.0, 4.0, 1.0))          # ván gỗ nâu đỏ
        y += w + 0.05
    return y


def nha_quanh():
    ben = [4.2, 4.6, 4.0, 4.8, 4.4, 4.2, 4.6, 4.5, 4.0, 4.2]
    day_nha(1, -12.6, -12.0, ben, 0)           # lớp trước, ôm sát quảng trường (trái, quay sang phải)
    day_nha(-1, 12.6, -12.0, list(reversed(ben)), 1)   # lớp trước (phải, quay sang trái)
    day_nha(1, -16.6, -12.0, list(reversed(ben)), 4)   # lớp sau, nhô cao hơn sau mái lớp trước
    day_nha(-1, 16.6, -12.0, ben, 5)
    truoc = set(bpy.data.objects)              # dãy sau lưng máy (nam), quay vào quảng trường
    day_nha(1, -14.6, -14.0, [4.6, 4.2, 4.8, 4.4, 4.0, 4.6, 4.2, 4.2], 2)
    xoay_nhom(vat_moi(truoc), math.pi / 2)
    truoc = set(bpy.data.objects)              # dãy sau tháp (bắc), mặt tiền quay về phía máy
    day_nha(1, -32.6, -14.0, [4.4, 4.8, 4.2, 4.6, 4.4, 4.0, 4.8, 4.0], 3)
    xoay_nhom(vat_moi(truoc), -math.pi / 2)


# ------------------------------------------------------------ Tháp Ánh Sáng
def thap():
    """Cao khoảng 32 m (thân 27 m + chóp), đường kính chân 11,4 m. Đá khối bo, gờ nổi, cửa sổ phát sáng."""
    da = "#7D8A9E"
    vl(khoi((TX, TY, 2.0), (11.4, 11.4, 4.0), "#6C7A91", rough=0.8, kind="cyl"),
       VL.da_cong_trinh, "#6C7A91", "#46536A", ti=0.28)                                  # chân tháp: đá công trình 2 sắc độ
    vl(khoi((TX, TY, 14.0), (9.0, 9.0, 20.0), da, rough=0.8, kind="cyl"),
       VL.da_cong_trinh, "#8A98AC", "#536073", ti=0.28)                                  # thân tháp
    for z in (4.0, 8.0, 12.0, 16.0, 20.0, 24.0):
        khoi((TX, TY, z), (9.7, 9.7, 0.45), "#536073", rough=0.8, kind="cyl")
    for k in range(12):                                          # trụ nổi quanh thân
        a = k * math.pi / 6
        if abs(a - 1.5 * math.pi) < 0.35:
            continue
        khoi((TX + 4.55 * math.cos(a), TY + 4.55 * math.sin(a), 14.0), (0.62, 0.9, 20.0), "#6A788E",
             rot=(0, 0, a), rough=0.8)
    for k in range(12):                                          # khe sáng giữa các trụ
        a = (k + 0.5) * math.pi / 6
        if abs(a - 1.5 * math.pi) < 0.5:
            continue
        for z in (6.0, 10.0, 14.0, 18.0, 22.0):
            if (k * 3 + int(z)) % 4 == 0:
                continue
            khoi((TX + 4.52 * math.cos(a), TY + 4.52 * math.sin(a), z), (0.16, 0.55, 1.5), SO_SANG,
                 rot=(0, 0, a), emit=1.1, rough=0.4)
    vl(khoi((TX, TY, 26.0), (11.8, 11.8, 3.2), "#6C7A91", rough=0.8, kind="cyl"),
       VL.da_cong_trinh, "#7D8A9E", "#46536A", ti=0.3)                                    # vòng đỉnh
    khoi((TX, TY, 27.7), (12.4, 12.4, 0.5), "#536073", rough=0.8, kind="cyl")
    for k in range(12):
        a = k * math.pi / 6
        khoi((TX + 5.92 * math.cos(a), TY + 5.92 * math.sin(a), 26.0), (0.2, 1.7, 1.9), DINH,
             rot=(0, 0, a), emit=2.6, rough=0.4)
    dome = khoi((TX, TY, 27.95), (12.3, 12.3, 10.0), "#FFE08A", rough=0.15, emit=1.3, kind="cau")  # vòm kính phát sáng, chân vòm = mép ban công để thấy từ dưới lên
    dome.visible_shadow = False                                                                    # đèn điểm bên trong vẫn chiếu ra được
    # lồng kính phát sáng + chóp mái nhọn trên vòm (đỉnh tháp thấy rõ từ dưới quảng trường)
    khoi((TX, TY, 33.4), (3.4, 3.4, 0.5), "#536073", rough=0.6, kind="cyl")                       # bệ lồng kính
    kinh_l = khoi((TX, TY, 35.0), (2.6, 2.6, 2.7), "#FFF0B0", rough=0.1, emit=3.0, kind="cyl")     # lõi sáng
    kinh_l.visible_shadow = False
    for k in range(8):                                                                           # 8 thanh khung vàng quanh lõi
        a = k * math.pi / 4
        khoi((TX + 1.42 * math.cos(a), TY + 1.42 * math.sin(a), 35.0), (0.14, 0.14, 2.8), "#B8963F", rough=0.4)
    khoi((TX, TY, 36.5), (3.2, 3.2, 0.3), "#B8963F", rough=0.4, kind="cyl")                       # vành trên
    khoi((TX, TY, 38.1), (3.6, 3.6, 3.2), "#3E4C66", rough=0.5, kind="cone")                      # chóp mái xanh đá
    khoi((TX, TY, 39.9), (0.8, 0.8, 0.8), DINH, rough=0.3, emit=2.6, kind="cau")                  # hạt sáng trên cùng


def cong():
    """Nhà cổng chân tháp: cổng đá cao 3,2 m, bảng số phát sáng phía trên."""
    global BANG_SO, BANG_TAM
    y = MAT_CONG
    vl(khoi((0, y + 1.6, 3.6), (5.8, 3.2, 7.2), "#7D8A9E", rough=0.8), VL.da_cong_trinh, "#7D8A9E", "#536073", ti=0.3)
    khoi((0, y - 0.04, 1.6), (2.5, 0.08, 3.2), "#14110E", rough=0.9)                         # lòng cổng tối
    for s in (-1, 1):
        khoi((s * 1.72, y - 0.46, 1.9), (0.92, 0.95, 3.8), "#8A98AC", rough=0.75, kieu="tuong")
        khoi((s * 1.72, y - 0.46, 3.95), (1.1, 1.1, 0.3), "#7A889C", rough=0.75)
        khoi((s * 2.55, y - 0.30, 3.05), (0.34, 0.34, 0.5), "#FFD479", emit=1.4, rough=0.4)   # đèn lồng hai bên
        khoi((s * 2.55, y - 0.30, 3.40), (0.46, 0.46, 0.10), "#3A3530")
    khoi((0, y - 0.46, 3.62), (4.5, 0.95, 0.64), "#8A98AC", rough=0.75, kieu="tuong")        # lanh tô
    khoi((0, y - 0.55, 3.98), (1.0, 0.70, 0.30), "#7A889C", rough=0.75)                      # đá chốt
    for i in range(7):                                                                        # răng cưa mép mái
        khoi((-2.4 + i * 0.8, y + 0.2, 7.55), (0.52, 0.55, 0.7), "#7D8A9E", rough=0.8)
    khoi((0, y - 0.22, 7.15), (5.9, 0.3, 0.26), "#536073", rough=0.8)
    BANG_TAM = khoi((0, y - 0.20, 5.55), (4.4, 0.24, 1.9), "#262432", rough=0.5)              # tấm nền bảng số
    for dz in (-1.02, 1.02):
        khoi((0, y - 0.34, 5.55 + dz), (4.6, 0.12, 0.12), "#B8963F", rough=0.45)
    for dx in (-2.30, 2.30):
        khoi((dx, y - 0.34, 5.55), (0.12, 0.12, 2.16), "#B8963F", rough=0.45)
    BANG_SO = nen.chu("999", (0, y - 0.36, 5.55), (math.pi / 2, 0, 0), size=1.45, rgb=hx(SO_SANG), extrude=0.10)
    BANG_SO.data.materials.clear()
    BANG_SO.data.materials.append(nen.mat(hx(SO_SANG), rough=0.5, emit=3.4))
    for s in (-1, 1):                                                                         # hai cánh cửa đá
        CUA.append(khoi((s * 0.6, y - 0.2, 1.6), (1.2, 0.2, 3.2), "#4F5C70", rough=0.75, kieu="tuong"))
        for z in (0.55, 1.6, 2.65):                                                           # nẹp sắt và đinh tán (chỉ hiện khi cửa đóng)
            CUA_CT.append(khoi((s * 0.6, y - 0.33, z), (1.12, 0.07, 0.16), "#3D3A36", rough=0.5))
        for z in (0.55, 2.65):
            for dx in (-0.4, 0.0, 0.4):
                CUA_CT.append(khoi((s * 0.6 + dx, y - 0.38, z), (0.10, 0.05, 0.10), "#B8963F", rough=0.4))
        CUA_CT.append(khoi((s * 0.18, y - 0.36, 1.55), (0.16, 0.07, 0.30), "#B8963F", rough=0.4))      # tay nắm
        CUA_CT.append(khoi((s * 0.6, y - 0.30, 1.6), (0.07, 0.07, 3.0), "#3A4558", rough=0.6))         # gờ giữa cánh


def dat_cua(mo):
    """mo = 0 đóng, 1 mở hết (xoay ra ngoài khoảng 95 độ quanh bản lề)."""
    th = mo * math.radians(95)
    y = MAT_CONG - 0.2
    for o in CUA_CT:
        o.hide_render = o.hide_viewport = mo > 0.01
    for cua, s in zip(CUA, (-1, 1)):
        bl = Vector((s * 1.2, y, 0))
        cua.location = (bl.x - s * 0.6 * math.cos(th), bl.y - 0.6 * math.sin(th), 1.6)
        cua.rotation_euler = (0, 0, th if s > 0 else -th)


# ------------------------------------------------------------ cờ phướn rủ dọc hai bên cổng, bồn cây
def phuon_cong():
    mau = (("#C9422B", "#E0B040"), ("#1F3A6E", "#E0B040"))
    for s in (-1, 1):
        for k, (x, hm) in enumerate(((4.4, 3.2), (5.8, 2.7))):
            xs, (nen_, vien) = s * x, mau[(k + (0 if s < 0 else 1)) % 2]
            khoi((xs, MAT_CONG - 1.5, 3.4), (0.10, 0.10, 6.8), "#536073", kind="cyl")                 # cột
            khoi((xs, MAT_CONG - 1.5, 6.9), (0.22, 0.22, 0.22), "#E0B040", kind="cau", emit=0.3)
            khoi((xs, MAT_CONG - 1.5, 6.35), (1.05, 0.07, 0.07), "#536073")                           # thanh ngang treo cờ
            khoi((xs, MAT_CONG - 1.58, 6.35 - hm / 2 - 0.05), (0.88, 0.04, hm), nen_, rough=0.65)      # cờ rủ dọc
            khoi((xs, MAT_CONG - 1.62, 6.30), (0.94, 0.05, 0.10), vien)
            khoi((xs, MAT_CONG - 1.62, 6.35 - hm - 0.05), (0.94, 0.05, 0.12), vien)
            khoi((xs, MAT_CONG - 1.62, 6.35 - hm / 2), (0.30, 0.05, hm * 0.55), vien, rough=0.5)         # dải vàng giữa cờ


def bon_cay(x, y):
    khoi((x, y, 0.28), (1.25, 1.25, 0.56), "#7C3F1C", rough=0.7)
    khoi((x, y, 0.58), (1.35, 1.35, 0.10), "#E0B040", rough=0.4)
    for dx, dy, dz, sc in ((0, 0, 0.55, 0.62), (-0.30, 0.1, 0.45, 0.48), (0.32, -0.1, 0.48, 0.5), (0.05, 0.28, 0.62, 0.42)):
        pho.bo_tron((x + dx, y + dy, 0.62 + dz), (sc * 1.5, sc * 1.5, sc * 1.2), "#38A832", sc * 0.5)


# ------------------------------------------------------------ đồ sinh hoạt
def do_vat():
    for x, y in ((-6.3, -4.0), (6.3, -4.0), (-6.3, 3.5), (6.3, 3.5), (-6.3, 11.0), (6.3, 11.0)):
        den_cot(x, y)
    phuon_cong()
    for x, y in ((-5.2, 11.8), (5.2, 11.8), (-9.0, -6.0), (9.0, -6.0), (-9.4, 6.5), (9.4, 6.5)):
        bon_cay(x, y)
    pho.sap_trai_cay(-9.6, 5.0)
    pho.sap_trai_cay(9.8, 9.5)
    for x, y, to in ((-10.0, -2.0, 1.5), (10.2, -1.0, 1.4), (-10.0, 9.0, 1.6), (10.0, 14.0, 1.5)):
        pho.cay_diu(x, y, to)
    for s in (-1, 1):
        pho.chau_cay(s * 3.5, MAT_CONG - 1.3, "#F7D32B" if s < 0 else "#F2557A", 1.2)
        pho.thung_go(s * 8.6, 1.0, 1.0, 0.3 * s)
        pho.thung_go(s * 8.9, 1.7, 0.8, -0.2 * s)
    pho.chau_cay(-8.0, 11.5, "#F2557A")
    pho.chau_cay(8.2, 3.0, "#F7D32B", 1.1)


# ------------------------------------------------------------ ánh sáng Hồi 1: preset DEM_XANH của anh_sang_ro
def anh_sang():
    """Trời + trăng + đèn ấm + Face Fill theo preset DEM_XANH (đèn đặt quanh nhóm nhân vật ở y = 4); đỉnh tháp hắt xuống mái nhà."""
    DEN.update(AS.ap_dung("DEM_XANH", cuong_do=CUONG_DO, troi_cuong=TROI_CUONG, tam=(0.0, 4.0, 0.0), scene=nen.SC))
    L = bpy.data.lights.new("dinh_thap", "POINT")
    L.energy, L.color, L.shadow_soft_size = 9000, hx(DINH), 1.5
    o = bpy.data.objects.new("dinh_thap", L)
    nen.SC.collection.objects.link(o)
    o.location = (TX, TY - 2.0, 29.0)


def dat_anh_sang(chap_chon=False):
    """Đèn cột sáng ổn định (đêm xanh); chap_chon = C07: nắng trăng yếu đi, hai đèn cột chập chờn."""
    for L in DEN["nang"]:
        if "e0" not in L:
            L["e0"] = L.energy
        L.energy = L["e0"] * (0.55 if chap_chon else 1.0)
    for i, (bong, ld) in enumerate(LAMP):
        k = {1: 1.0, 3: 0.5, 4: 0.12}.get(i, 3.0) if chap_chon else 3.0
        ld.energy = 650.0 * k / 3.0
        bong.material_slots[0].material = nen.mat(hx("#FFD479"), rough=0.4, emit=k)


# ------------------------------------------------------------ nhân vật
class Nv:
    """Bọc armature cho check_intersect / check_safe_frame (cần .goc và .vis)."""
    def __init__(self, arm, cao, ma=None):
        self.goc, self.vis, self.cao, self.ma = arm, True, cao, ma


def phu(ma, cao, vt, huong, dong_tac="duong_dung"):
    arm = pho.goi_phu(ma, cao, vt, huong, dong_tac, 0)
    return arm


def hien(arm, bat):
    for o in lookdev_ro.luoi_cua(arm):
        o.hide_render = o.hide_viewport = not bat


CHAP = {"than": (-12, 0, 0), "dau": (-14, 0, 0), "tay_tren.R": (46, 0, 16), "tay_duoi.R": (96, 0, 0),
        "tay_tren.L": (46, 0, -16), "tay_duoi.L": (96, 0, 0)}                       # chắp tay cúi đầu kính cẩn
DAN_C07 = ("dan_T1", "dan_T3", "dan_T4", "dan_P1", "dan_P3", "dan_P5")      # sáu dân làng của C07
DAN = [("me", 1.68), ("ba_tu", 1.62), ("thay", 1.82), ("tai_xe", 1.80), ("bao_ve", 1.82), ("ky_su", 1.80),
       ("doi_nam", 1.76), ("doi_nu", 1.68), ("bac_si", 1.76)]


def dan_nhan_vat():
    """Dương gọi TRƯỚC mọi người khác (hàm thay áo sửa nhầm áo người nạp trước)."""
    duong = pho.goi_duong((-1.6, 3.2, 0.0), 0.0, "duong_dung", 7, 1, dang_duong.CAO_DUONG, "thun_do_soc",
                          kieu_toc="rig", ao_mau=AO_DUONG, quan_mau=QUAN_DUONG, giay_mau=GIAY_DUONG,
                          phu_kien=(("khan_co", KHAN_DUONG),))          # áo khoác xanh rêu, quần tối, giày kín, khăn cổ vàng nghệ
    dien(duong, "duong", "binh_thuong")
    dat_dang(duong, {"dau": (16, 0, 0), "than": (4, 0, 0)})        # ngẩng nhìn tháp, quay lưng về máy
    NV["duong"] = Nv(duong, 1.75)
    ys = [3.0, 4.5, 6.0, 7.5, 9.0, 10.5]
    k = 0
    for ben, x, h0 in (("T", -1.8, -math.pi / 2), ("P", 1.8, math.pi / 2)):
        for i, y in enumerate(ys):
            ma, cao = DAN[(k * 2 + (0 if ben == "T" else 1)) % len(DAN)]
            al = 0.10 + 0.30 * (i / 5)                       # càng xa càng quay dần về phía cổng
            h = (h0 + al if ben == "T" else h0 - al) + rnd.uniform(-0.10, 0.10)
            arm = phu(ma, cao * rnd.uniform(0.97, 1.03), (x + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.18, 0.18), 0.0), h)
            dien(arm, ma, "binh_thuong")
            dat_dang(arm, CHAP)
            NV["dan_%s%d" % (ben, i)] = Nv(arm, cao, ma)
            k += 1
    cu = phu("ong_cu", 1.70, (0.0, 9.0, 0.0), 0.0, "duong_di_bo")      # cụ già bước vào cổng (C01)
    dien(cu, "ong_cu", "binh_thuong", giu_dang=True)
    NV["cu"] = Nv(cu, 1.70)
    gan_khuy(cu)
    # nhóm của C02: hai đứa trẻ quay lưng về máy, hai người lớn chỉ tay lên quầng sáng
    # hai em tách ra hai bên để mở khe nhìn ra hai người lớn; mỗi em một dáng riêng, không đối xứng
    DANG_BE = {
        "be1": {"tay_tren.R": (150, 0, -10), "tay_duoi.R": (8, 0, 0), "tay_tren.L": (6, 0, 14),   # chỉ thẳng lên đỉnh tháp
                "dau": (24, 0, 0), "than": (6, 0, 0), "dui.R": (4, 0, -9)},
        "be2": {"tay_tren.L": (120, 0, 22), "tay_duoi.L": (100, 0, 0), "tay_tren.R": (10, 0, -10),  # che nắng bằng một tay
                "dau": (26, -8, 0), "than": (8, 0, 0), "dui.L": (14, 0, 6), "cang.L": (-20, 0, 0)},
    }
    for ten, ma, cao, vt, hg in (("be1", "nho_1", 1.22, (-1.55, 0.9, 0.0), 0.14), ("be2", "nho_2", 1.16, (0.50, 0.8, 0.0), -0.10)):
        arm = phu(ma, cao, vt, hg)
        dien(arm, ma, "ngac_nhien")
        dat_dang(arm, DANG_BE[ten])
        NV[ten] = Nv(arm, cao)
    for ten, ma, cao, vt, mat, tay, dau in (
            ("lon1", "me", 1.68, (-0.55, 4.3, 0.0), "noi_o", "tay_tren.R", (12, 16, 0)),
            ("lon2", "thay", 1.82, (0.65, 4.9, 0.0), "vui", "tay_tren.L", (30, -20, 0))):   # thay (áo trắng) ngước theo tay chỉ
        dx, dy = 0.0 - vt[0], 0.8 - vt[1]
        arm = phu(ma, cao, vt, nen.heading_tu(dx, dy))
        dien(arm, ma, "binh_thuong")
        dat_dang(arm, {tay: (158, 0, -16 if tay.endswith("R") else 16), "dau": dau})
        dat_mat(arm, ma, mat)
        NV[ten] = Nv(arm, cao)
    lookdev_ro.min_nhua([n.goc for n in NV.values()])


# ------------------------------------------------------------ cảnh C04–C06: ông nội, kính lúp, số 1000
AO_DUONG, QUAN_DUONG, GIAY_DUONG, KHAN_DUONG = "#4B6B38", "#2A2F3E", "#4A3326", "#D9A93A"   # Dương ở thị trấn cổ tích
KHUY = "#8A6238"          # khuy nâu sáng hơn áo
KHUY_VIEN = "#2A1A0E"
KINH = "#B8D8E8"
DONG = "#B8963F"
KL_GOC = None          # empty gốc của kính lúp (chỉ hiện ở C04)
KL_VAT = []


def tail_tay(arm, ten):
    return arm.matrix_world @ arm.pose.bones[ten].tail


def dat_vi_tri(arm, vt, huong):
    arm.location = vt
    arm.rotation_euler = (0, 0, huong)


def ao_nau(arm):
    """Áo ông nội màu nâu (AO_ONG), cùng cách làm với thap_anh_sang.ao_tron."""
    ao = nen.mat(hx(AO_ONG), rough=0.66)
    for vat in lookdev_ro.luoi_cua(arm):
        for slot in vat.material_slots:
            if slot.material and slot.material.name.startswith(("in_than", "in_tay", "mau_3_138_31")):
                slot.link = "OBJECT"
                slot.material = ao


def gan_khuy(arm):
    """Hàng khuy tròn nâu trên ngực áo ông: viền tối + mặt nâu, bám xương `than` nên đi theo khi ông cúi."""
    for i, z in enumerate((6.8, 7.4, 8.0, 8.6)):
        for ten, d, day, y, mau in (("vien", 0.46, 0.10, 1.12, KHUY_VIEN), ("mat", 0.34, 0.12, 1.16, KHUY)):
            o = nen.vat("khuy_%s%d" % (ten, i), "cyl", (0.0, y, z), (d, d, day), (math.pi / 2, 0, 0),
                        rgb=hx(mau), rough=0.5, cha=arm)
            bpy.context.view_layer.update()
            W = o.matrix_world.copy()
            o.parent_type, o.parent_bone = "BONE", "than"
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.location, o.rotation_euler, o.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
            bpy.context.view_layer.update()
            o.matrix_parent_inverse = o.matrix_world.inverted() @ W


def tao_kinh_lup():
    """Kính lúp đồng: vành, mặt kính xanh nhạt, 2 đường nứt mảnh nằm trong mặt kính, cán thẳng đứng.
    Gốc empty ở tâm mặt kính; đầu cán dưới cùng ở (0, 0, -0.26)."""
    global KL_GOC, KL_VAT
    KL_GOC = nen.khop("kinh_lup_goc")
    KL_VAT = [KL_GOC]
    KL_VAT.append(nen.vat("kinh_lup_vien", "cyl", (0, 0.008, 0), (0.19, 0.19, 0.014), (math.pi / 2, 0, 0),
                          rgb=hx(DONG), rough=0.35, cha=KL_GOC))
    KL_VAT.append(nen.vat("kinh_lup_kinh", "cyl", (0, -0.002, 0), (0.16, 0.16, 0.006), (math.pi / 2, 0, 0),
                          rgb=hx(KINH), rough=0.05, alpha=0.4, cha=KL_GOC))
    for p1, p2 in (((0.045, -0.008, 0.050), (0.012, -0.008, 0.016)), ((0.032, -0.008, 0.034), (0.055, -0.008, 0.012))):
        KL_VAT.append(nen.thanh("kinh_lup_nut", p1, p2, 0.004, hx("#2B2A2E"), cha=KL_GOC))
    KL_VAT.append(nen.thanh("kinh_lup_can", (0.0, 0.0, -0.095), (0.0, 0.0, -0.26), 0.035, hx(DONG), cha=KL_GOC))


def cam_nhin(cam, vt, dich, lens):
    cam.location = vt
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y")
    cam.data.lens = lens


def pose_c04(u):
    """Trao kính lúp: ông hướng ngực về phía máy, cúi nhẹ, tay xa chạm sát tay Dương; cán kính cắm vào đầu khối tay Dương."""
    cu, du = NV["cu"].goc, NV["duong"].goc
    dat_vi_tri(du, (1.2, 4.5, 0.0), math.pi - 0.35)
    dat_mat(du, "duong", "ngac_nhien")
    rot_d = {"tay_tren.R": (50, 0, -14), "tay_duoi.R": (46, 0, 0), "dau": (-6, 0, 0)}
    dat_dang(du, rot_d)
    dat_vi_tri(cu, (0.15, 4.3, 0.0), nen.heading_tu(0.45, -0.9))
    ao_nau(cu)
    dat_mat(cu, "ong_cu", "buon")
    rot_o = {"than": (-10, 0, 0), "dau": (-14, 40, 0)}
    h_d = chung.diem_duoi(du, "R", chung.goc_hop(rot_d))
    kq = []
    for ben, con in (("R", "tay_tren.L"), ("L", "tay_tren.R")):          # thử cả hai tay, lấy tay với tới tốt hơn
        r0 = dict(rot_o)
        r0[con] = (4, 0, 18 if con.endswith("L") else -18)
        sol, sai = chung.giai_tay(cu, ben, chung.goc_hop(r0), h_d + Vector((-0.2, 0.0, -0.02)))
        r0.update(sol)
        kq.append((sai, ben, r0))
    sai, ben, rot_o = min(kq, key=lambda t: t[0])
    dat_dang(cu, rot_o)
    bpy.context.view_layer.update()
    print("C04 ong dung tay %s, sai lech %.3f m; h_d=%s" % (ben, sai, tuple(round(v, 2) for v in h_d)), flush=True)
    h_d = tail_tay(du, "tay_duoi.R")
    KL_GOC.location = h_d + Vector((0.0, 0.0, 0.24))      # đầu cán ngập nhẹ vào đầu khối tay Dương
    for o in KL_VAT:
        o.hide_render = o.hide_viewport = False
    t = Vector((0.75, 4.4, 1.15))
    cam_nhin(nen.SC.camera, t + Vector((0.9, -2.0, 0.2)), t, 28)          # máy phía trước ông: thấy ngực, khuy và động tác trao


def pose_c05(u):
    """Ông đứng sát sau vai Dương, ghé tai thì thầm; một tay đặt nhẹ lên đỉnh vai Dương (không vắt ngang ngực); mặt Dương buồn rồi sững lại."""
    cu, du = NV["cu"].goc, NV["duong"].goc
    dat_vi_tri(du, (0.9, 4.6, 0.0), math.pi)
    dat_mat(du, "duong", "buon" if u < 0.5 else "ngac_nhien")
    rot_d = {"dau": (-3, 0, 12), "tay_tren.L": (6, 0, 4), "tay_tren.R": (6, 0, -4)}      # tay Dương khép sát thân, không che tay ông
    dat_dang(du, rot_d)
    dat_vi_tri(cu, (0.0, 4.85, 0.0), nen.heading_tu(0.6, -0.7))
    ao_nau(cu)
    dat_mat(cu, "ong_cu", "nghi_ngo")
    rd = chung.goc_hop(rot_d)
    vai = min((chung.diem_xuong(du, "tay_tren." + b, rd, dau=True) for b in "RL"), key=lambda p: p.x)      # vai phía ông đứng (x nhỏ hơn)
    kq = []
    for ben, con in (("R", "tay_tren.L"), ("L", "tay_tren.R")):
        r0 = {"than": (-12, 0, 0), "dau": (-6, -42, 0), con: (4, 0, 18 if con.endswith("L") else -18)}
        sol, sai = chung.giai_tay(cu, ben, chung.goc_hop(r0), vai + Vector((-0.02, 0.0, 0.07)))
        r0.update(sol)
        kq.append((sai, ben, r0))
    sai, ben, rot_o = min(kq, key=lambda t: t[0])
    dat_dang(cu, rot_o)
    print("C05 ong dung tay %s, sai lech %.3f m" % (ben, sai), flush=True)
    for o in KL_VAT:
        o.hide_render = o.hide_viewport = True
    cam_nhin(nen.SC.camera, (0.5, 2.0, 1.45), (0.5, 4.5, 1.45), 35)


def pose_c06(u):
    """Trung cảnh từ sau lưng Dương: ông bước vào cổng; cửa đóng sầm; bảng 999 thành 1000 sáng lóe (góc thấp)."""
    cu, du = NV["cu"].goc, NV["duong"].goc
    dat_vi_tri(du, (0.9, 4.6, 0.0), 0.0)
    dat_mat(du, "duong", "binh_thuong")
    dat_dang(du, {"dau": (-8, 0, 0)})
    dat_vi_tri(cu, (0.0, 8.6 + 4.2 * min(u / 0.85, 1.0), 0.0), 0.0)
    ao_nau(cu)
    hien(cu, u < 0.86)                       # ông khuất vào cổng khi cửa đã khép gần kín
    for o in KL_VAT:
        o.hide_render = o.hide_viewport = True
    cam_nhin(nen.SC.camera, (0.25, 1.2, 0.55), (0.0, 13.0, 4.2), 28)


def pose_c07(u):
    """Phố chợ tối sau khi cửa đóng: Dương tiền cảnh góc trái siết kính lúp, mặt quyết tâm; dân làng túm tụm lo lắng phía sau;
    đèn cột chập chờn, tháp và bảng 1000 sáng ở cuối phố."""
    du = NV["duong"].goc
    dat_vi_tri(du, (0.0, 3.0, 0.0), nen.heading_tu(0.9, -1.0))
    dat_mat(du, "duong", "quyet_tam")
    dat_dang(du, {"than": (4, 0, 0), "dau": (-3, 0, 0), "tay_tren.R": (20, 0, -10), "tay_duoi.R": (62, 0, 0), "tay_tren.L": (8, 0, 16)})
    bpy.context.view_layer.update()
    KL_GOC.location = tail_tay(du, "tay_duoi.R") + Vector((0.0, 0.0, 0.24))      # nắm chặt cán, kính dựng lên trước ngực
    for o in KL_VAT:
        o.hide_render = o.hide_viewport = False
    cx, cy = 2.1, 7.4                                                               # nhóm dân làng quây quanh một điểm
    cam_xuc = ("ngai", "hoang", "buon", "nghi_ngo", "ngai", "hoang")
    for k, ten in enumerate(DAN_C07):
        a = k * math.pi / 3 + 0.4
        vt = (cx + 0.95 * math.cos(a), cy + 0.85 * math.sin(a), 0.0)
        arm = NV[ten].goc
        ma = NV[ten].ma
        dat_vi_tri(arm, vt, nen.heading_tu(cx - vt[0], cy - vt[1]))
        dien(arm, ma, cam_xuc[k])
        dat_dang(arm, {"tay_tren.R": (76, 0, -22), "tay_duoi.R": (118, 0, 0), "tay_tren.L": (58 if k % 2 else 20, 0, 22),
                       "tay_duoi.L": (112 if k % 2 else 10, 0, 0), "dau": (12, (-14, 14)[k % 2], 0), "than": (6, 0, 0)})
    cam_nhin(nen.SC.camera, (0.4, -1.2, 1.25), (1.0, 7.5, 1.45), 28)


def cua_c06(u):
    if u < 0.80:
        return 1.0
    return max(0.0, 1.0 - (u - 0.80) / 0.12)


# ------------------------------------------------------------ đường máy: hai đầu, êm đầu êm cuối
CANH = {
    # tg = giây dự kiến; pos/nhin/lens: (đầu, cuối)
    "C01": dict(tg=7.6, lens=(22, 22), pos=((0, -4.5, 0.85), (0, -4.5, 0.85)),
                nhin=((0, 14.0, 7.0), (0, 22.0, 21.5)), cua=1.0, hien=("cu",) + tuple("dan_T%d" % i for i in range(6)) + tuple("dan_P%d" % i for i in range(6)),
                cu_y=(8.8, 13.3), sub=("cu", 1.70, 1.50), cat={}, ghi="Tilt Up chậm từ cổng đá lên đỉnh tháp"),
    "C02": dict(tg=11.0, lens=(22, 22), pos=((-0.9, -2.0, 1.05), (-0.2, -2.0, 1.05)),
                nhin=((0.0, 22.0, 10.9), (0.0, 22.0, 10.9)), cua=0.0,
                hien=("be1", "be2", "lon1", "lon2") + tuple("dan_T%d" % i for i in range(2, 6)) + tuple("dan_P%d" % i for i in range(3, 6)),
                sub=("lon1", 1.68, 1.50), cat={"be1": 1, "be2": 1}, ghi="Track ngang êm theo cánh tay chỉ lên trời"),
    "C03": dict(tg=7.0, lens=(24, 24), pos=((0.0, 4.6, 2.4), (0.0, 6.75, 2.6)),
                nhin=((0, MAT_CONG, 4.2), (0, MAT_CONG, 4.62)), cua=0.0, hien=(),
                sub=None, cat={}, ghi="Slow Push-in vào số 999"),
    "C04": dict(tg=6.0, lens=(85, 85), pos=None, nhin=None, cua=0.0, hien=("cu", "duong"), sub=None, cat={},
                ten="C04_tay_kinh_lup", pose=pose_c04, ghi="Insert: tay ông đặt kính lúp vào tay Dương"),
    "C05": dict(tg=7.0, lens=(35, 35), pos=None, nhin=None, cua=0.0, hien=("cu", "duong"), sub=None, cat={},
                ten="C05_ong_chau", pose=pose_c05, ghi="Cận ngang mắt: ông thì thầm, Dương sững lại"),
    "C07": dict(tg=8.0, lens=(28, 28), pos=None, nhin=None, cua=0.0, hien=("duong",) + DAN_C07, sub=None, cat={},
                ten="C07_pho_cho_toi", pose=pose_c07, so="1000", sang=3.4, toi=True,
                ghi="Phố chợ tối, đèn chập chờn, dân túm tụm; Dương siết kính lúp, quyết tâm"),
    "C06": dict(tg=8.0, lens=(28, 28), pos=None, nhin=None, cua=cua_c06, hien=("cu", "duong"), sub=None, cat={},
                ten="C06_so_1000", pose=pose_c06, so="1000", sang=7.0, ghi="Ông vào cổng, cửa đóng, 999 thành 1000"),
}


def ease(u):
    return u * u * (3 - 2 * u)


def dat_trang_thai(ma, u):
    sc = nen.SC
    c = CANH[ma]
    for ten, n in NV.items():
        hien(n.goc, ten in c["hien"])
    dat_cua(c["cua"](u) if callable(c["cua"]) else c["cua"])
    dat_anh_sang(c.get("toi", False))
    BANG_SO.data.body = c.get("so", "999")
    BANG_SO.data.materials[0] = nen.mat(hx(SO_SANG), rough=0.5, emit=c.get("sang", 3.4))
    for o in KL_VAT:
        o.hide_render = o.hide_viewport = True
    if "pose" in c:
        c["pose"](u)
        bpy.context.view_layer.update()
        return
    if "cu_y" in c:
        y = c["cu_y"][0] + (c["cu_y"][1] - c["cu_y"][0]) * u
        NV["cu"].goc.location = (0.0, y, 0.0)
    e = ease(u)
    cam = sc.camera
    p0, p1 = Vector(c["pos"][0]), Vector(c["pos"][1])
    t0, t1 = Vector(c["nhin"][0]), Vector(c["nhin"][1])
    pos = p0.lerp(p1, e)
    cam.location = pos
    q0 = (t0 - p0).to_track_quat("-Z", "Y")
    q1 = (t1 - p1).to_track_quat("-Z", "Y")
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q0.slerp(q1, e)
    cam.data.lens = c["lens"][0] + (c["lens"][1] - c["lens"][0]) * e
    bpy.context.view_layer.update()


def tao_may():
    sc = nen.SC
    cd = bpy.data.cameras.new("may_t2")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36.0
    cd.clip_start, cd.clip_end = 0.1, 400.0
    cd.dof.use_dof = False                      # Tầng 1: không xoá phông hậu cảnh
    cam = bpy.data.objects.new("may_t2", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam


def cau_hinh_render(res, mau):
    AS.cau_hinh_render(res, mau, scene=nen.SC)          # EEVEE, AO không làm tối trời, bloom nhẹ, use_dof = False


# ------------------------------------------------------------ kiểm tra
def kiem_canh(ma, ds_u, bo):
    sc = nen.SC
    c = CANH[ma]
    cam = sc.camera
    kq = {"giao_cat": [], "khung": [], "bang_so": []}
    nguoi = {k: n for k, n in NV.items() if k in c["hien"]}
    for u in ds_u:
        dat_trang_thai(ma, u)
        gc = bo.kiem_khung(nguoi, cam=cam)
        if gc:
            kq["giao_cat"].append((u, gc[:6]))
        for ten, n in nguoi.items():                       # mặt và đỉnh đầu từng người trong khung
            mat_uv = world_to_camera_view(sc, cam, Vector(n.goc.location) + Vector((0, 0, n.cao * 0.87)))
            if mat_uv.z <= 0 or not (-0.05 <= mat_uv.x <= 1.05 and -0.05 <= mat_uv.y <= 1.05):
                continue                                   # người ngoài khung: không xét
            ngoai = {ten} if ten in c["cat"] else set()
            r = check_safe_frame.kiem_khung_an_toan(sc, cam, nguoi, ten, ma_canh=ten, ngoai_le=ngoai,
                                                     cao_dau=n.cao, cao_mat=n.cao * 0.87)
            if r["muc"] != "OK":
                kq["khung"].append((u, ten, r["muc"], r["ly_do"], r["head_uv"], r["face_uv"]))
        if ma == "C03":
            ps = [BANG_SO.matrix_world @ Vector(v) for v in BANG_SO.bound_box]
            uv = [world_to_camera_view(sc, cam, p) for p in ps]
            top = 1 - max(p.y for p in uv)
            day = 1 - min(p.y for p in uv)
            trai, phai = min(p.x for p in uv), max(p.x for p in uv)
            ok = 0.15 <= top and day <= 0.58 and trai >= 0.05 and phai <= 0.85
            kq["bang_so"].append((u, dict(cao_tu_tren=round(top, 3), den_tren=round(day, 3), trai=round(trai, 3), phai=round(phai, 3), ok=ok)))
    return kq


# ------------------------------------------------------------ chính
LUOI_U = {"C01": 0.2, "C02": 0.5, "C03": 0.5, "C04": 0.5, "C05": 0.8, "C06": 0.9, "C07": 0.5}      # khung đại diện từng cảnh


def tham_so():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--ra", required=True)
    p.add_argument("--canh", default="C01,C02,C03,C04,C05,C06,C07")
    p.add_argument("--u", default="0,1")
    p.add_argument("--res", default="540x960")
    p.add_argument("--mau", type=int, default=16)
    p.add_argument("--kiem", action="store_true")
    p.add_argument("--luoi", action="store_true", help="mỗi cảnh một ảnh ở u trong LUOI_U, tên luoi_<mã>.png (để ghép lưới duyệt)")
    p.add_argument("--luu-blend", action="store_true", dest="luu")
    return p.parse_args(a)


def main():
    a = tham_so()
    res = tuple(int(v) for v in a.res.split("x"))
    nen.khoi_tao()
    mat_dat()
    nha_quanh()
    thap()
    cong()
    do_vat()
    anh_sang()
    dan_nhan_vat()
    tao_kinh_lup()
    tao_may()
    cau_hinh_render(res, a.mau)
    nen.SC.frame_set(7)
    os.makedirs(a.ra, exist_ok=True)
    if a.luu:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.ra, "quang_truong_gia.blend"), copy=True)
    ds_canh = [x for x in a.canh.split(",") if x]
    ds_u = [float(x) for x in a.u.split(",") if x]
    if a.kiem:
        bo = check_intersect.BoKiemGiaoCat(nen.SC)
        kq = {}
        for ma in ds_canh:
            kq[ma] = kiem_canh(ma, sorted(set(ds_u + [0.0, 0.5, 1.0])), bo)
            print("KIEM", ma, "giao_cat=%d" % len(kq[ma]["giao_cat"]), "khung=%d" % len(kq[ma]["khung"]), flush=True)
            for loai in ("giao_cat", "khung", "bang_so"):
                for it in kq[ma][loai]:
                    print("   ", loai, it, flush=True)
        with open(os.path.join(a.ra, "kiem-t2-hoi1.json"), "w", encoding="utf-8") as f:
            json.dump(kq, f, ensure_ascii=False, indent=1, default=str)
        return
    if a.luoi:
        for ma in ds_canh:
            dat_trang_thai(ma, LUOI_U[ma])
            nen.SC.render.filepath = os.path.join(a.ra, "luoi_%s" % ma)
            bpy.ops.render.render(write_still=True)
            print("ANH", ma, LUOI_U[ma], flush=True)
        return
    for ma in ds_canh:
        for u in ds_u:
            dat_trang_thai(ma, u)
            nen.SC.render.filepath = os.path.join(a.ra, "%s_u%.2f" % (CANH[ma].get("ten", ma), u))
            bpy.ops.render.render(write_still=True)
            print("ANH", ma, u, flush=True)


if __name__ == "__main__":
    main()
