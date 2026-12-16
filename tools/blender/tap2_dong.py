"""Tập 2: dựng chuyển động 26 cảnh theo mốc trong video/thap-anh-sang/canh.json.

blender -b --factory-startup --python-exit-code 1 -P tap2_dong.py -- --hoi 1 --ra <thư mục> [--canh C01,C02] [--mau 16]
        [--res 540x960] [--buoc N] [--de]

--kiem: chỉ chạy check_intersect + check_safe_frame trên dáng chuyển động (mỗi 6 khung), không render.
Mỗi khung ghi <ra>/k/f%05d.png (chỉ số khung toàn phim, 24 fps); khung đã có thì bỏ qua (chạy lại được), --de để ghi đè.
C13 ghi hai lớp <ra>/c13/a_*.png, b_*.png + m_*.json; ghép ở tools/blender/tap2_video.py. --buoc N chỉ render mỗi N khung (soi nhanh).
Giữ nguyên bối cảnh, dàn nhân vật, đèn, vật liệu và hàm pose đã duyệt của tap2_hoi1..4; lớp này chỉ thêm máy quay,
chớp mắt, thở, mấp máy miệng và các sự kiện theo giọng đọc. use_dof = False.
"""
import argparse
import importlib
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import anh_sang_ro as AS
import check_intersect
import check_safe_frame
import dien_xuat
import nen
import tap2_chung as chung
import tap2_v2 as v2
from ve_mat_ro import TEN, COT, HANG

FPS = 24
CANH_JSON = os.path.abspath(os.path.join(D, "..", "..", "video", "thap-anh-sang", "canh.json"))

# ------------------------------------------------------------ nhớ kết quả giải tay (pose gọi lại mỗi khung với cùng đầu vào)
_giai_that = chung.giai_tay
_NHO = {}


def giai_tay_nho(arm, ben, rot_goc, dich):
    key = (arm.name, ben, tuple(sorted((k, tuple(round(x, 1) for x in v)) for k, v in rot_goc.items())),
           tuple(round(x, 3) for x in dich), tuple(round(x, 3) for x in arm.location), round(arm.rotation_euler.z, 3))
    if key not in _NHO:
        _NHO[key] = _giai_that(arm, ben, rot_goc, dich)
    sol, sai = _NHO[key]
    return dict(sol), sai


chung.giai_tay = giai_tay_nho


def ease(u):
    return u * u * (3 - 2 * u)


def doan(t, a, b):
    """0..1 khi t đi từ a tới b."""
    return min(1.0, max(0.0, (t - a) / max(b - a, 1e-6)))


# ------------------------------------------------------------ mặt và dáng sống (cộng lên pose đã duyệt, trả lại nguyên trạng sau)
_TRA = []


def mat_hien_tai(arm):
    mp = dien_xuat.vat_lieu_mat(arm).node_tree.nodes["o_mat"]
    loc = mp.inputs["Location"].default_value
    i = int(round(loc[0] * COT)) + (HANG - 1 - int(round(loc[1] * HANG))) * COT
    return mp, tuple(loc), TEN[i]


def chon_o(mp, ten):
    i = TEN.index(ten)
    mp.inputs["Location"].default_value = ((i % COT) / COT, (HANG - 1 - i // COT) / HANG, 0)


def tra_lai():
    """Trả pose và mặt về như trước lớp sống của khung trước (tránh cộng dồn)."""
    while _TRA:
        o, thuoc, gia_tri = _TRA.pop()
        setattr(o, thuoc, gia_tri)


def cong(arm, xuong, dx=0.0, dy=0.0, dz=0.0):
    pb = arm.pose.bones.get(xuong)
    if pb is None:
        return
    cu = tuple(pb.rotation_euler)
    _TRA.append((pb, "rotation_euler", cu))
    pb.rotation_euler = (cu[0] + math.radians(dx), cu[1] + math.radians(dy), cu[2] + math.radians(dz))


def song(arm, t, pha, noi=False, chi_dau=False):
    """Chớp mắt, mấp máy miệng, thở, nhúc nhích đầu. chi_dau: người đang cầm/chạm đồ, giữ yên thân và tay."""
    mp, loc, mat = mat_hien_tai(arm)
    moi = None
    if noi:
        k = int(t * 9 + pha * 5) % 5
        if k < 3:
            moi = dien_xuat.MAT_NOI[(k + int(t * 2.3)) % 3]
    if moi is None and mat not in dien_xuat.KHONG_CHOP and (t + pha * 1.37) % 3.4 < 0.12:
        moi = "nham"
    if moi:
        _TRA.append((mp.inputs["Location"], "default_value", loc))
        chon_o(mp, moi)
    tho = math.sin(2 * math.pi * 0.35 * t + pha)
    lac = math.sin(2 * math.pi * 0.19 * t + pha * 2.1)
    gat = 3.0 * math.sin(2 * math.pi * 2.2 * t) if noi else 0.0
    cong(arm, "dau", 1.5 * math.sin(2 * math.pi * 0.55 * t + pha) + gat, (1.0 if chi_dau else 4.0) * math.sin(2 * math.pi * 0.23 * t + pha * 1.7), 1.5 * lac)
    if chi_dau:
        return
    cong(arm, "than", 1.2 * tho, 2.5 * lac, 1.0 * lac)
    for tay, s in (("tay_tren.R", 1), ("tay_tren.L", -1)):
        cong(arm, tay, 2.5 * tho + (4.0 * math.sin(2 * math.pi * 1.3 * t + s) if noi else 0.0))


def buoc_di(arm, t, pha, bien=24.0, nhip=1.7):
    s = math.sin(2 * math.pi * nhip * t + pha)
    cong(arm, "dui.R", bien * s)
    cong(arm, "dui.L", -bien * s)
    cong(arm, "cang.R", -bien * 0.6 * max(0.0, -s))
    cong(arm, "cang.L", -bien * 0.6 * max(0.0, s))
    cong(arm, "tay_tren.R", -bien * 0.7 * s)
    cong(arm, "tay_tren.L", bien * 0.7 * s)


# ------------------------------------------------------------ máy quay: biên độ đẩy (m) dọc hướng nhìn, giữa cảnh = khung đã duyệt
DAY = {"C04": 0.16, "C05": 0.30, "C06": 0.35, "C07": 0.60, "C08": 0.06, "C09": 0.12, "C12": 0.14, "C13": 0.02,
       "C14": 0.14, "C16": 0.35, "C17": 0.45, "C18": 0.20, "C21": 0.80, "C22": 0.10, "C23": 0.30,
       "C24": 0.90, "C25": 0.40}


def day_may(d):
    cam = nen.SC.camera
    bpy.context.view_layer.update()
    cam.location = Vector(cam.location) + (cam.rotation_quaternion @ Vector((0, 0, -1))) * d


# ------------------------------------------------------------ dựng cảnh của từng Hồi (đúng thứ tự main() đã duyệt)
def dung(hoi, res, mau):
    m = importlib.import_module("tap2_hoi%d" % hoi)
    nen.khoi_tao()
    if hoi == 1:
        for f in (m.mat_dat, m.nha_quanh, m.thap, m.cong, m.do_vat, m.anh_sang, m.dan_nhan_vat, m.tao_kinh_lup, m.tao_may):
            f()
    elif hoi == 2:
        for f in (m.san_ngoai, m.tuong_thap, m.cau_thang, m.cua_thep, m.nen_sang, m.may_khong_lo, m.manh_moi, m.anh_sang,
                  m.duong_moi, m.tao_kinh_lup, m.tao_may):
            f()
    elif hoi == 3:
        h1 = m.h1
        for f in (h1.mat_dat, h1.nha_quanh, h1.thap, h1.cong, h1.do_vat):
            f()
        ngoai = set(bpy.data.objects)
        m.phong()
        m.may_thau_kinh()
        for k in range(8):
            truoc = set(bpy.data.objects)
            m.long_kinh(22.5 + 45 * k)
            moi = [o for o in bpy.data.objects if o not in truoc and o.type == "MESH"]
            m.LONG[k]["grip"] = next(o for o in moi if abs(o.scale.z / max(o.scale.x, 1e-6) - 0.22 / 0.07) < 0.05)
        m.day_cap()
        m.tram_cau_dao()
        m.dat_cau_dao("len")
        m.thu_phat_sang_ngoai(list(ngoai), [o for o in bpy.data.objects if o not in ngoai])
        m.anh_sang()
        m.nguoi_moi()
        m.dat_tram(math.pi)
        chung.tao_may("may_t2h3")
        nen.SC.camera.data.clip_start = 0.04
    else:
        h1 = m.h1
        h1.mat_dat()
        h1.nha_quanh()
        truoc = set(bpy.data.objects)
        h1.thap()
        h1.cong()
        thap = [o for o in bpy.data.objects if o not in truoc]
        h1.do_vat()
        ngoai = list(bpy.data.objects)
        m.tat_phat_sang_ngoai(ngoai, {h1.BANG_SO})
        m.lam_toi_vat_lieu(thap, [o for o in ngoai if o not in set(thap)], 0.30)
        for f in (m.tao_sao, m.anh_sang, m.tao_nguoi, h1.tao_kinh_lup, m.lam_diu_kinh, m.tao_cua_mo):
            f()
        chung.tao_may("may_t2h4")
        nen.SC.camera.data.clip_start = 0.05
    AS.cau_hinh_render(res, mau, scene=nen.SC)
    nen.SC.render.use_persistent_data = True
    nen.SC.frame_set(7)
    return m


# ------------------------------------------------------------ một khung
def bang_so(h1, chu):
    if h1.BANG_SO.data.body != chu:
        h1.BANG_SO.data.body = chu


def khung(m, hoi, c, u, t):
    """c: mục của canh.json; u: 0..1 trong cảnh; t: giây toàn phim."""
    ma = c["ma"]
    sk = c.get("su_kien", {})
    sc = nen.SC
    tra_lai()
    v2.tra_canh(ma, m, hoi)
    sc.frame_set(7 + int(t * FPS) % 24)                                     # người đang gắn action đi bộ thì bước theo
    if hoi == 4:
        m.rnd = random.Random(int(ma[1:]))                                  # pose dùng ngẫu nhiên: giữ cố định trong cảnh
    elif hoi == 3:
        m.rnd = random.Random(7)
    m.dat_trang_thai(ma, u)
    cam = sc.camera

    # ---- sự kiện theo giọng
    if ma == "C06":
        t_dong = sk.get("cua_dong", c["ket_thuc"] - 1.2)
        mo = 1.0 - doan(t, t_dong - 0.9, t_dong)
        m.dat_cua(mo)
        n = m.NV["cu"].goc
        k = doan(t, c["bat_dau"], t_dong - 1.0)          # vào hẳn trong cổng trước khi cánh cửa khép
        y = 8.6 + 5.6 * k
        z = 0.185 * ease(doan(y, 11.15, 11.45)) + 0.22 * ease(doan(y, 11.85, 12.2))        # bước lên hai bậc thềm cổng
        n.location = (0.0, y, z)
        m.hien(n, y < 13.05 and t < t_dong - 0.25)
        lat = t >= t_dong
        bang_so(m, "1000" if lat else "999")
        m.BANG_SO.data.materials[0] = nen.mat(m.hx(m.SO_SANG), rough=0.5, emit=7.0 if t_dong <= t < t_dong + 0.6 else 3.4)
    if ma == "C07":
        for i, (bong, ld) in enumerate(m.LAMP):
            if i in (3, 4) and math.sin(t * 23 + i * 2.0) + math.sin(t * 7.3 + i) > 1.1:
                ld.energy *= 0.25
    if ma == "C11":                                                         # leo liên tục thay vì nhảy bậc
        du = m.NV["duong"].goc
        z0, a0 = du.location.z, math.atan2(du.location.y, du.location.x)
        k = 122.0 + 3.0 * u
        a = m.th(k)
        du.location = (3.5 * math.cos(a), 3.5 * math.sin(a), z0 + (m.z_bac(k) - m.z_bac(123 + min(int(u * 2.0 + 0.5), 2))))
        du.rotation_euler.z += math.atan2(math.sin(a - a0), math.cos(a - a0))
        buoc_di(du, t, 0.0, 22.0, 1.3)
    if ma == "C15":
        day_may((ease(u) - 0.55) * 2.4)
    if ma == "C20" and t < sk.get("tat_den", c["bat_dau"]):                 # đỉnh tháp còn sáng tới chữ "phụt"
        m.tat_phat_sang_ngoai(False)
    if ma == "C21":
        nhay = 0.15 if t > c["bat_dau"] + 0.8 or int(t * 8) % 2 else 1.2
        m.h1.BANG_SO.data.materials[0] = nen.mat(m.hx(m.h1.SO_SANG), rough=0.5, emit=nhay)
    if ma == "C22":
        cam.rotation_quaternion = (Vector((0.4, 9.0, 5.6 + 2.6 * ease(u))) - Vector(cam.location)).to_track_quat("-Z", "Y")
    if ma == "C24":
        for i in range(8):
            buoc_di(m.NV["dan%d" % i].goc, t, i * 0.9, 16.0, 2.2)
        for ten in ("ong", "cu0", "cu1", "cu2"):
            n = m.NV[ten].goc
            if not (n.animation_data and n.animation_data.action):
                buoc_di(n, t, len(ten), 16.0, 1.4)
    if ma == "C26":                                                         # lùi rộng, nâng cao, tới đúng khung đã duyệt
        e = ease(doan(u, 0.0, 0.85))
        vt = Vector((0.0, -7.2, 2.6)).lerp(Vector((0.0, -14.0, 9.0)), e)
        dich = Vector((0.0, 1.0, 1.6)).lerp(Vector((0.0, 10.0, 8.0)), e)
        cam.location = vt
        cam.rotation_quaternion = (dich - vt).to_track_quat("-Z", "Y")
        for i in range(12):
            s = math.sin(2 * math.pi * 1.6 * t + i * 1.3)
            cong(m.NV["dan%d" % i].goc, "tay_tren.R", 0, 0, 10 * s)
            cong(m.NV["dan%d" % i].goc, "tay_tren.L", 0, 0, 10 * s)

    v2.sua(ma, m, c, u, t, cong, buoc_di)

    # ---- nhân vật sống
    noi = {who for s, e, who in c.get("noi", []) if s <= t <= e}
    giu = {"C04": ("cu", "duong"), "C05": ("cu", "duong"), "C07": ("duong",), "C16": ("cu5",), "C17": ("ong",), "C18": ("ong",),
           "C19": ("ong",), "C25": ("duong", "ong"), "C26": ("duong", "ong")}.get(ma, ())
    if ma not in ("C10", "C12", "C13"):
        for i, (ten, n) in enumerate(m.NV.items()):
            arm = n.goc
            if any(not o.hide_render for o in arm.children_recursive if o.type == "MESH"):
                song(arm, t, i * 0.77, ten in noi, ten in giu)

    if ma in DAY:
        day_may((ease(u) - 0.5) * DAY[ma])
    bpy.context.view_layer.update()


def ve(duong_dan):
    nen.SC.render.filepath = duong_dan
    bpy.ops.render.render(write_still=True)


def kiem(m, hoi, c, bo):
    """check_intersect + check_safe_frame trên chính dáng chuyển động, lấy mẫu mỗi 6 khung."""
    ma = c["ma"]
    f0, f1 = round(c["bat_dau"] * FPS), round(c["ket_thuc"] * FPS)
    giao, khung_loi, so = {}, {}, 0
    chinh = {"C01": "dan_P1", "C04": "duong", "C06": "duong", "C07": "duong", "C16": "cu5", "C18": "thitruong", "C19": "ong",
             "C25": "duong"}.get(ma)
    for f in list(range(f0, f1, 6)) + [f1 - 1]:
        khung(m, hoi, c, (f - f0) / max(f1 - f0 - 1, 1), f / FPS)
        so += 1
        nguoi = {k: n for k, n in m.NV.items()
                 if any(not o.hide_render for o in n.goc.children_recursive if o.type == "MESH")
                 and (not (hoi == 3 and k.startswith("cu")) or (ma == "C16" and k == "cu5"))}
        for x in bo.kiem_khung(nguoi, cam=nen.SC.camera):
            giao.setdefault((x[0], x[1]), []).append((round(f / FPS, 2), x[2]))
        if chinh in nguoi:
            n = nguoi[chinh]
            r = check_safe_frame.kiem_khung_an_toan(nen.SC, nen.SC.camera, nguoi, chinh, ma_canh=chinh, ngoai_le=set(),
                                                    cao_dau=n.cao, cao_mat=n.cao * check_safe_frame.dang_duong.TI_LE_MAT)
            if r["muc"] != "OK":
                khung_loi.setdefault(r["ly_do"] if isinstance(r["ly_do"], str) else str(r["ly_do"]), []).append(round(f / FPS, 2))
    print("KIEM", ma, "mau=%d giao_cat=%d khung=%d" % (so, len(giao), len(khung_loi)), flush=True)
    for k, v in giao.items():
        print("    giao", k, "so mau %d, tu %.2f den %.2f" % (len(v), v[0][0], v[-1][0]), v[0][1], flush=True)
    for k, v in khung_loi.items():
        print("    khung", k, "so mau %d, tu %.2f den %.2f" % (len(v), v[0], v[-1]), flush=True)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--hoi", type=int, required=True)
    p.add_argument("--ra", required=True)
    p.add_argument("--canh", default="")
    p.add_argument("--res", default="540x960")
    p.add_argument("--mau", type=int, default=16)
    p.add_argument("--buoc", type=int, default=1)
    p.add_argument("--de", action="store_true")
    p.add_argument("--kiem", action="store_true")
    a = p.parse_args(a)
    res = tuple(int(v) for v in a.res.split("x"))
    with open(CANH_JSON, encoding="utf-8") as f:
        tat_ca = json.load(f)
    pham_vi = {1: range(1, 8), 2: range(8, 14), 3: range(14, 21), 4: range(21, 27)}[a.hoi]
    ds = [c for c in tat_ca if int(c["ma"][1:]) in pham_vi and (not a.canh or c["ma"] in a.canh.split(","))]
    m = dung(a.hoi, res, a.mau)
    for d in ("k", "c13"):
        os.makedirs(os.path.join(a.ra, d), exist_ok=True)
    if a.kiem:
        bo = check_intersect.BoKiemGiaoCat(nen.SC)
        for c in ds:
            kiem(m, a.hoi, c, bo)
        return
    for c in ds:
        f0, f1 = round(c["bat_dau"] * FPS), round(c["ket_thuc"] * FPS)
        for f in range(f0, f1, a.buoc):
            u = (f - f0) / max(f1 - f0 - 1, 1)
            ra = os.path.join(a.ra, "k", "f%05d.png" % f)
            c13 = c["ma"] == "C13"
            if c13:
                ra = os.path.join(a.ra, "c13", "b_%05d.png" % f)
            if os.path.exists(ra) and not a.de:
                continue
            khung(m, a.hoi, c, u, f / FPS)
            if c13:
                with open(os.path.join(a.ra, "c13", "m_%05d.json" % f), "w", encoding="utf-8") as fh:
                    json.dump(m.vong_kinh_px(res), fh)
                ve(os.path.join(a.ra, "c13", "a_%05d.png" % f))
                m.dat_trang_thai("C13", u, dim=True)
                day_may((ease(u) - 0.5) * DAY["C13"])
                bpy.context.view_layer.update()
            ve(ra[:-4] + ".tmp.png")
            os.replace(ra[:-4] + ".tmp.png", ra)                            # tắt giữa chừng không để lại khung hỏng
            print("KHUNG", c["ma"], f, flush=True)
        print("XONG", c["ma"], flush=True)


if __name__ == "__main__":
    main()
