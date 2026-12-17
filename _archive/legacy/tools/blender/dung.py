"""Dựng và quay khối thô (Cổng 2) cho video "con đường làng". Chạy: blender -b -P dung.py -- <tham số>
  --ra <thư mục>         thư mục ra (khung PNG hoặc ảnh tĩnh)
  --fps 15 --res 360x640 --mau 8      cấp blockout (QA: --res 540x960 --mau 16; Final: 1080x1920, 32 mẫu, 24 fps)
  --f0 1 --f1 N --buoc 1              dải khung; --buoc 4 là quay thưa đường máy (THU=4)
  --chup C05@0.5,C12@0.0              ảnh tĩnh theo cảnh@vị trí trong cảnh (0..1)
  --kiem                              chỉ kiểm: máy xuyên vật, che tầm nhìn, đâm người, khung TRAN; ghi kiem.json
"""
import argparse
import io
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

import check_intersect
import check_safe_frame
import dien
import dong
import may
import nen
import the_gioi as tg
import the_gioi_ro


def tham_so():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--ra", required=True)
    p.add_argument("--fps", type=int, default=15)
    p.add_argument("--res", default="360x640")
    p.add_argument("--mau", type=int, default=8)
    p.add_argument("--f0", type=int, default=1)
    p.add_argument("--f1", type=int, default=0)
    p.add_argument("--buoc", type=int, default=1)
    p.add_argument("--chup", default="")
    p.add_argument("--kiem", action="store_true")
    p.add_argument("--canh-json", default="", dest="canh_json",
                   help="canh.json của tập đang dựng (miễn trừ OTS/insert cho check_safe_frame)")
    p.add_argument("--da-dang", action="store_true", dest="da_dang")
    p.add_argument("--tong", type=float, default=54.93)
    return p.parse_args(a)


def dung(a):
    nen.khoi_tao()
    sc = nen.SC
    w, h = [int(x) for x in a.res.split("x")]
    dien.doc_thoi_gian(a.tong)
    dien.khoi_tao_dien()
    may.khoi_tao(w, h)
    mc = may.mau_chua()

    def chua(x, y, r):
        return any(math.hypot(x - p, y - q) < r for p, q in mc)
    the_gioi_ro.truoc()
    tg.xay(chua)
    the_gioi_ro.them(chua)
    the_gioi_ro.anh_sang(may)
    dong.tao()
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.fps = a.fps
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    sc.eevee.taa_render_samples = a.mau
    for k, v in (("shadow_ray_count", 3), ("shadow_step_count", 12), ("use_shadows", True),      # bóng mềm ít nhiễu trong nhà
                 ("use_raytracing", os.environ.get("RT", "1") == "1")):                         # phản xạ và tối góc (RT=0 để tắt khi thử)
        try:
            setattr(sc.eevee, k, v)
        except Exception as e:
            print("không đặt được", k, e)
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.15
    sc.frame_start = 1
    sc.frame_end = int(round(a.tong * a.fps)) + 1
    return sc


def dat_thoi_gian(t):
    ma = may.ma_tai(t)
    dien.ap_dung(t)
    may.dat_may(ma, t)
    may.dat_anh(ma, t)
    may.dat_rim(ma, t)
    may.dat_grade(ma, t)
    dong.ap(t, may.CAM, may.ngoai_troi(ma), may.CAM.data.lens)
    return ma


def quay(sc, a):
    os.makedirs(a.ra, exist_ok=True)
    f1 = a.f1 or sc.frame_end
    t0 = time.time()
    n = 0
    for f in range(a.f0, f1 + 1, a.buoc):
        dat_thoi_gian((f - 1) / a.fps)
        sc.frame_set(f)
        sc.render.filepath = os.path.join(a.ra, "%05d" % f)
        bpy.ops.render.render(write_still=True)
        n += 1
        if n % 20 == 0:
            print("quay %d khung, %.1f s" % (n, time.time() - t0), flush=True)
    print("XONG %d khung trong %.1f s" % (n, time.time() - t0), flush=True)


def chup(sc, a):
    os.makedirs(a.ra, exist_ok=True)
    for it in a.chup.split(","):
        ma, u = (it.split("@") + ["0.5"])[:2]
        t0, t1 = dien.TG[ma]
        t = t0 + (t1 - t0) * min(max(float(u), 0.0), 0.999)
        dat_thoi_gian(t)
        sc.render.filepath = os.path.join(a.ra, "%s_%s" % (ma, u))
        bpy.ops.render.render(write_still=True)
        print("ANH", ma, u, "t=%.2f" % t, flush=True)


def _cat(p0, p1, mn, mx):
    """Đoạn p0->p1 có cắt hộp AABB không."""
    t0, t1 = 0.0, 1.0
    d = p1 - p0
    for i in range(3):
        if abs(d[i]) < 1e-9:
            if p0[i] < mn[i] or p0[i] > mx[i]:
                return False
        else:
            ta, tb = (mn[i] - p0[i]) / d[i], (mx[i] - p0[i]) / d[i]
            if ta > tb:
                ta, tb = tb, ta
            t0, t1 = max(t0, ta), min(t1, tb)
            if t0 > t1:
                return False
    return True


def trong(p, mn, mx, le=0.0):
    return all(mn[i] - le <= p[i] <= mx[i] + le for i in range(3))


def kiem(sc, a):
    bao = {}
    chan = nen.CHAN
    f1 = a.f1 or sc.frame_end
    dac_cach = {"C21": "đại cận thẻ tên", "C36": "tay chạm đất"}
    bo_giao = check_intersect.BoKiemGiaoCat(sc)
    ngoai_le_sf = check_safe_frame.doc_ngoai_le(a.canh_json or None)
    # Quét 3 frame (đầu, giữa, cuối) cho mỗi cảnh khi --kiem
    khung_3 = set()
    for ma_c, (t0_c, t1_c) in dien.TG.items():
        fa = max(1, int(round(t0_c * a.fps)) + 1)
        fc = min(sc.frame_end, max(fa, int(round(t1_c * a.fps))))
        fb = (fa + fc) // 2
        khung_3.update((fa, fb, fc))
    frames = sorted(khung_3) if a.buoc == 1 else range(a.f0, f1 + 1, a.buoc)
    t_bd = time.time()
    for so, f in enumerate(frames):
        if so % 10 == 0:
            print("kiem %d/%d, %.0f s" % (so, len(frames), time.time() - t_bd), flush=True)
        t = (f - 1) / a.fps
        ma = dat_thoi_gian(t)
        bpy.context.view_layer.update()
        cam = may.CAM
        pos = Vector(cam.location)
        _, look, lens, u = may.dat_may(ma, t)
        d = bao.setdefault(ma, dict(khung=0, trong_vat=[], che=0, dam_nguoi=[], nguoi_max=0.0, dau_max=0.0, che_vat=set(), nguoi_vat=[], chan_loi=[], giao_cat=[], khung_err=[], khung_warn=[]))
        d["khung"] += 1
        chan = [b for b in nen.CHAN if not (t >= dien.T('C06', 1) - 0.1 and abs((b[0][0] + b[1][0]) / 2 - 30.0) < 0.1 and abs((b[0][1] + b[1][1]) / 2 + 34.0) < 0.1)]
        for i, (mn, mx) in enumerate(chan):
            if trong(pos, mn, mx, 0.15):
                d["trong_vat"].append((f, i))
        che = False
        for i, (mn, mx) in enumerate(chan):
            if trong(look, mn, mx, 0.6) or trong(pos, mn, mx, 0.15):
                continue
            smn = tuple(x + 0.05 for x in mn)
            smx = tuple(x - 0.05 for x in mx)
            if _cat(pos, look, smn, smx):
                che = True
                d["che_vat"].add(i)
        if che:
            d["che"] += 1
        for ten, c in dien.NGUOI.items():
            if not c.vis:
                continue
            g = Vector(c.goc.location)
            dd = math.hypot(g.x - pos.x, g.y - pos.y)
            if dd < 0.45 and pos.z < 2.0 and (may.SHOTS[ma]["k"] != "orb" or True) and dd > 1e-3:
                d["dam_nguoi"].append((f, ten, round(dd, 2)))
        for ten, c in dien.NGUOI.items():
            if not c.vis:
                continue
            sg = dien._doan(ten, t)
            k = sg["k"] if sg else ""
            g = Vector(c.goc.location)
            for i, (mn, mx) in enumerate(chan):
                if mn[0] + 0.1 <= g.x <= mx[0] - 0.1 and mn[1] + 0.1 <= g.y <= mx[1] - 0.1 and mn[2] < 0.3 and mx[2] > 0.5:
                    d["nguoi_vat"].append((f, ten, i))
            if k in ("di", "dung", "doc", "chi"):
                z = min((c.cang[s].matrix_world @ Vector((0, 0, -0.38))).z for s in ("L", "R"))
                if z < -0.04 or z > 0.06:
                    d["chan_loi"].append((f, ten, round(z, 3)))
        sub = may.SHOTS[ma].get("sub")
        if sub:
            c = dien.NGUOI[sub]
            g = Vector(c.goc.location)
            foot = world_to_camera_view(sc, cam, g)
            top = world_to_camera_view(sc, cam, g + Vector((0, 0, 1.72)))
            hb = world_to_camera_view(sc, cam, g + Vector((0, 0, 1.38)))
            d["nguoi_max"] = max(d["nguoi_max"], abs(top.y - foot.y))
            d["dau_max"] = max(d["dau_max"], abs(top.y - hb.y))
            if f in khung_3 or a.buoc > 1:
                sf = check_safe_frame.kiem_khung_an_toan(sc, cam, dien.NGUOI, sub, ma_canh=ma, ngoai_le=ngoai_le_sf)
                if sf["muc"] == "ERROR":
                    d["khung_err"].append((f, sub, sf["ly_do"]))
                elif sf["muc"] == "WARN":
                    d["khung_warn"].append((f, sub, sf["ly_do"]))
        if f in khung_3 or a.buoc > 1:
            gc = bo_giao.kiem_khung(dien.NGUOI, cam=cam)
            if gc:
                d["giao_cat"].append((f, gc[:3]))
    out = {}
    print("%-5s %5s %8s %6s %8s %8s %8s %6s %6s %5s %5s %5s" % ("canh", "khung", "trong_vat", "che", "dam", "nguoi%", "dau%", "n.vat", "chan", "bvh", "sfErr", "sfWrn"))
    van_de = 0
    for ma in sorted(bao):
        d = bao[ma]
        if ma in may.TRUNG:       # cảnh đối thoại/phản ứng/chỉ trỏ: người 55-75% khung (cho phép tới 78%), đầu không quá 18%
            ok_tran = 0.55 <= d["nguoi_max"] <= 0.78 and d["dau_max"] <= 0.18
        else:
            ok_tran = ma in dac_cach or (d["nguoi_max"] <= 0.45 and d["dau_max"] <= 0.18)
        ghi = ""
        if d["trong_vat"] or d["che"] > d["khung"] * 0.1 or d["dam_nguoi"] or d["nguoi_vat"] or d["chan_loi"] or d["giao_cat"] or d["khung_err"] or not ok_tran:
            ghi = "<-- XEM"
            van_de += 1
        print("%-5s %5d %8d %6d %8d %8.0f %8.0f %6d %6d %5d %5d %5d %s" % (ma, d["khung"], len(d["trong_vat"]), d["che"], len(d["dam_nguoi"]),
                                                   d["nguoi_max"] * 100, d["dau_max"] * 100, len(d["nguoi_vat"]), len(d["chan_loi"]), len(d["giao_cat"]), len(d["khung_err"]), len(d["khung_warn"]), ghi))
        out[ma] = dict(khung=d["khung"], trong_vat=d["trong_vat"][:6], che=d["che"], dam_nguoi=d["dam_nguoi"][:6],
                       nguoi_vat=d["nguoi_vat"][:6], chan_loi=d["chan_loi"][:6], giao_cat=d["giao_cat"][:6],
                       khung_err=d["khung_err"][:6], khung_warn=d["khung_warn"][:6],
                       nguoi_pct=round(d["nguoi_max"] * 100, 1), dau_pct=round(d["dau_max"] * 100, 1), che_vat=sorted(d["che_vat"])[:6])
    os.makedirs(a.ra, exist_ok=True)
    json.dump(out, open(os.path.join(a.ra, "kiem.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("TỔNG cảnh cần xem:", van_de)
    print("TỔNG bvh = %d, sfErr = %d" % (sum(len(d["giao_cat"]) for d in bao.values()), sum(len(d["khung_err"]) for d in bao.values())))
    for ma in sorted(bao):
        for loai in ("giao_cat", "khung_err"):
            if bao[ma][loai]:
                print("  ", ma, loai, bao[ma][loai])


def da_dang(sc, a):
    """Đo mức đa dạng cảnh quay so với mức tối thiểu trong prompt/goc-may.md mục 5."""
    import csv
    rows = list(csv.DictReader(io.open(dien.CSV, encoding="utf-8-sig")))
    n = len(rows)
    cnt = {"lia": 0, "luot": 0, "bam": 0, "cau": 0, "goc": 0, "rung": 0, "lap": 0}
    for ma, sp in may.SHOTS.items():
        tags = set(sp.get("loai", ()))
        if sp.get("ru", 0) > 0:
            tags.add("rung")
        if sp.get("lia"):
            tags.add("lia")
        for k in cnt:
            if k in tags:
                cnt[k] += 1
    # đổi tông đột ngột: cảnh có chớp, hoặc đèn chớp
    ten = [may.SHOTS[r["ma_canh"]]["anh"] for r in rows]
    dot_ngot = sum(1 for x in ten if isinstance(x, (tuple, list)) and x[0] == "chop") + sum(1 for v in may.DEN_CANH.values() if v[3])
    doi = sum(1 for i in range(1, n) if (ten[i][0] if isinstance(ten[i], (tuple, list)) else ten[i]) != (ten[i - 1][0] if isinstance(ten[i - 1], (tuple, list)) else ten[i - 1]))
    # vật chuyển động (không phải người) trong khung ở cảnh tổng
    tong, co_dong, chi_tiet = 0, 0, {}
    for r in rows:
        if r["co_canh"].strip() != "Toàn":
            continue
        ma = r["ma_canh"]
        t0, t1 = dien.TG[ma]
        dat_thoi_gian(t0 + (t1 - t0) * 0.5)
        bpy.context.view_layer.update()
        dem = dong.dem_trong_khung(sc, may.CAM)
        tong += 1
        s = sum(dem.values())
        chi_tiet[ma] = dem
        if s >= 3:
            co_dong += 1
    ket = [("lia + luot (cảnh)", len([1 for sp in may.SHOTS.values() if sp.get("lia") or "luot" in sp.get("loai", ())]), 4),
           ("bám theo", cnt["bam"], 4), ("cẩu", cnt["cau"], 2), ("góc lạ", cnt["goc"], 8), ("rung nhẹ", cnt["rung"], 3),
           ("cú lặp", cnt["lap"], 3), ("đổi tông đột ngột", dot_ngot, 3)]
    print("%-24s %6s %6s" % ("hạng mục", "có", "cần"))
    loi = 0
    for ten_, co, can in ket:
        ok = co >= can
        loi += 0 if ok else 1
        print("%-24s %6d %6d %s" % (ten_, co, can, "" if ok else "<-- THIẾU"))
    pct = 100.0 * co_dong / max(tong, 1)
    print("%-24s %5.0f%% %5d%% %s" % ("cảnh tổng có vật động", pct, 60, "" if pct >= 60 else "<-- THIẾU"))
    if pct < 60:
        loi += 1
    print("số cảnh %d, đổi tông giữa hai cảnh liền %d, chi tiết cảnh tổng: %s" % (n, doi, chi_tiet))
    os.makedirs(a.ra, exist_ok=True)
    json.dump(dict(dem=cnt, dot_ngot=dot_ngot, doi_tong=doi, canh_tong=tong, canh_tong_co_vat_dong=co_dong, chi_tiet=chi_tiet),
              open(os.path.join(a.ra, "da_dang.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("THIẾU %d hạng mục" % loi)


def main():
    a = tham_so()
    sc = dung(a)
    if a.da_dang:
        da_dang(sc, a)
    elif a.kiem:
        kiem(sc, a)
    elif a.chup:
        chup(sc, a)
    else:
        quay(sc, a)


main()
