"""Dựng và quay khối thô (Cổng 2) cho video "con đường làng". Chạy: blender -b -P dung.py -- <tham số>
  --ra <thư mục>         thư mục ra (khung PNG hoặc ảnh tĩnh)
  --fps 15 --res 360x640 --mau 8      cấp blockout (QA: --res 540x960 --mau 16; Final: 1080x1920, 32 mẫu, 24 fps)
  --f0 1 --f1 N --buoc 1              dải khung; --buoc 4 là quay thưa đường máy (THU=4)
  --chup C05@0.5,C12@0.0              ảnh tĩnh theo cảnh@vị trí trong cảnh (0..1)
  --kiem                              chỉ kiểm: máy xuyên vật, che tầm nhìn, đâm người, khung TRAN; ghi kiem.json
"""
import argparse
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

import dien
import may
import nen
import the_gioi as tg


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
    p.add_argument("--tong", type=float, default=56.44)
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
    tg.xay(chua)
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.fps = a.fps
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    sc.eevee.taa_render_samples = a.mau
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.25
    sc.frame_start = 1
    sc.frame_end = int(round(a.tong * a.fps)) + 1
    return sc


def dat_thoi_gian(t):
    ma = may.ma_tai(t)
    dien.ap_dung(t)
    may.dat_may(ma, t)
    may.dat_anh(ma, t)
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
    dac_cach = {"C28": "cận mặt", "C21": "đại cận thẻ tên", "C36": "tay chạm đất", "C20": "góc thấp"}
    for f in range(a.f0, f1 + 1, a.buoc):
        t = (f - 1) / a.fps
        ma = dat_thoi_gian(t)
        bpy.context.view_layer.update()
        cam = may.CAM
        pos = Vector(cam.location)
        _, look, lens, u = may.dat_may(ma, t)
        d = bao.setdefault(ma, dict(khung=0, trong_vat=[], che=0, dam_nguoi=[], nguoi_max=0.0, dau_max=0.0, che_vat=set(), nguoi_vat=[], chan_loi=[]))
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
    out = {}
    print("%-5s %5s %8s %6s %8s %8s %8s %6s %6s" % ("canh", "khung", "trong_vat", "che", "dam", "nguoi%", "dau%", "n.vat", "chan"))
    van_de = 0
    for ma in sorted(bao):
        d = bao[ma]
        ok_tran = ma in dac_cach or (d["nguoi_max"] <= 0.45 and d["dau_max"] <= 0.18)
        ghi = ""
        if d["trong_vat"] or d["che"] > d["khung"] * 0.1 or d["dam_nguoi"] or d["nguoi_vat"] or d["chan_loi"] or not ok_tran:
            ghi = "<-- XEM"
            van_de += 1
        print("%-5s %5d %8d %6d %8d %8.0f %8.0f %6d %6d %s" % (ma, d["khung"], len(d["trong_vat"]), d["che"], len(d["dam_nguoi"]),
                                                   d["nguoi_max"] * 100, d["dau_max"] * 100, len(d["nguoi_vat"]), len(d["chan_loi"]), ghi))
        out[ma] = dict(khung=d["khung"], trong_vat=d["trong_vat"][:6], che=d["che"], dam_nguoi=d["dam_nguoi"][:6],
                       nguoi_vat=d["nguoi_vat"][:6], chan_loi=d["chan_loi"][:6], nguoi_pct=round(d["nguoi_max"] * 100, 1), dau_pct=round(d["dau_max"] * 100, 1), che_vat=sorted(d["che_vat"])[:6])
    os.makedirs(a.ra, exist_ok=True)
    json.dump(out, open(os.path.join(a.ra, "kiem.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("TỔNG cảnh cần xem:", van_de)


def main():
    a = tham_so()
    sc = dung(a)
    if a.kiem:
        kiem(sc, a)
    elif a.chup:
        chup(sc, a)
    else:
        quay(sc, a)


main()
