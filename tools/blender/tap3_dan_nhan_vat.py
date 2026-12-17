"""Tập 3, Cổng 1: dựng 7 nhân vật đứng hàng ngang trên nền sáng sạch (NGAY_SANG), nhãn tên dưới chân, kiểm xuyên vật, render 1 ảnh.

blender -b --factory-startup --python-exit-code 1 -P tap3_dan_nhan_vat.py -- --ra <thư mục> [--res 2520x700] [--mau 48] [--chi duong --ten-anh duong-dung-1-minh]
Ra: <ra>/bang-dan-nhan-vat-tap3.jpg và <ra>/kiem-dan-tap3.json. CHƯA dựng bối cảnh hay Hồi 1.
"""
import argparse
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import anh_sang_ro as AS
import check_intersect
import chinh_rig_ro
import goc_pho_ro as pho
import lookdev_ro
import nen
import tap3_chung as chung
from dien_xuat import dien

KHOANG = 1.8                                   # m giữa hai người liền kề
D_MAY = 9.5                                    # khoảng cách máy tới hàng người (m)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--ra", required=True)
    p.add_argument("--res", default="2520x700")
    p.add_argument("--mau", type=int, default=48)
    p.add_argument("--exposure", type=float, default=0.5)
    p.add_argument("--fill", type=float, default=900.0)
    p.add_argument("--sat", type=float, default=1.28)
    p.add_argument("--chi", default="", help="chỉ dựng những người này (vd duong): ảnh chân dung đứng riêng, máy gần hơn, khổ dọc")
    p.add_argument("--ten-anh", default="bang-dan-nhan-vat-tap3", dest="ten_anh")
    a = p.parse_args(a)
    chi = [x for x in a.chi.split(",") if x]
    if chi and a.res == "2520x700":
        a.res = "1200x1500"
    res = tuple(int(v) for v in a.res.split("x"))
    d_may, lens, z_tam = (5.6, 62.0, 0.72) if chi else (D_MAY, 92.0, 0.62)
    os.makedirs(a.ra, exist_ok=True)
    nen.khoi_tao()
    MAT_BE = -0.5                                                          # mặt trước bệ đứng (y); nhãn tên dán lên mặt này
    nen.vat("san", "cube", (0, 2.5, -1.5), (20, 6.0, 3.0), rgb=pho.hx("#E4E8EE"), rough=0.9)        # bệ studio sáng, chưa phải bối cảnh
    nen.vat("tuong", "cube", (0, 4.0, 3.0), (20, 0.3, 6.4), rgb=pho.hx("#EDEBE4"), rough=0.95)
    AS.ap_dung("NGAY_SANG", tam=(0.0, 0.0, 0.0), scene=nen.SC)

    dan = {}
    ds = chi or chung.THU_TU
    for i, ten in enumerate(ds):
        x = (i - (len(ds) - 1) / 2) * KHOANG
        dan[ten] = chung.nguoi(ten, (x, 0.0, 0.0), math.pi)
    lookdev_ro.min_nhua([n.goc for n in dan.values()])
    for ten, n in dan.items():
        dien(n.goc, n.ma, "binh_thuong")                                  # đứng nhìn máy, dáng nền
        chinh_rig_ro.cham_dat(n.goc)                                      # bàn chân đúng z = 0 sau khi đặt dáng
        x = n.goc.location.x * (d_may + MAT_BE) / d_may                    # bù phối cảnh: nhãn nằm thẳng hàng dưới chân người
        nen.chu(chung.TEN_HIEN[ten], (x, MAT_BE - 0.02, -0.19), (math.pi / 2, 0, 0), size=0.2, rgb=pho.hx("#16263F"), extrude=0.008)
        nen.chu("khai báo %.2f m" % n.cao, (x, MAT_BE - 0.02, -0.42), (math.pi / 2, 0, 0), size=0.1, rgb=pho.hx("#4A5568"), extrude=0.005)

    cd = bpy.data.cameras.new("may_dan")
    cd.sensor_fit, cd.sensor_height, cd.lens = "VERTICAL", 36.0, lens
    cd.clip_start, cd.clip_end = 0.1, 100.0
    cd.dof.use_dof = False
    cam = bpy.data.objects.new("may_dan", cd)
    nen.SC.collection.objects.link(cam)
    nen.SC.camera = cam
    cam.location = Vector((0.0, -d_may, z_tam))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.0, 0.0, z_tam)) - cam.location).to_track_quat("-Z", "Y")
    AS.cau_hinh_render(res, a.mau, scene=nen.SC)
    sc = nen.SC
    vs = sc.view_settings                                                 # studio duyệt: AgX tương phản cao cho màu sạch, da không ám xám
    vs.view_transform = "AgX"
    chon = None
    for ten_look in ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast", "Medium High Contrast", "AgX - High Contrast", "High Contrast"):
        try:
            vs.look = ten_look
            chon = ten_look
            break
        except TypeError:
            continue
    vs.exposure = a.exposure
    for g in bpy.data.node_groups:                                        # AgX nén bão hoà vùng sáng: bù trong Compositor (trước view transform)
        for nd in g.nodes:
            if nd.bl_idname == "CompositorNodeHueSat":
                nd.inputs["Saturation"].default_value = a.sat
    print("VIEW AgX look=%s" % chon, flush=True)
    fill = bpy.data.lights.new("fill_truoc_duoi", "AREA")                 # đèn fill mềm trước-dưới: khử bóng xám trên tay/mặt
    fill.shape, fill.size, fill.size_y, fill.color, fill.energy = "RECTANGLE", 12.0, 2.5, pho.hx("#FFF4E6"), a.fill
    fo = bpy.data.objects.new("fill_truoc_duoi", fill)
    sc.collection.objects.link(fo)
    fo.location = Vector((0.0, -6.0, 0.35))
    fo.rotation_euler = (Vector((0.0, 0.0, 1.05)) - fo.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    bpy.context.view_layer.update()

    bo = check_intersect.BoKiemGiaoCat(sc)
    giao = bo.kiem_khung(dan, cam=cam)
    ngoai = []
    for ten, n in dan.items():                                            # cả người (đỉnh đầu tới bàn chân + nhãn) nằm trong khung
        uv = [world_to_camera_view(sc, cam, Vector((n.goc.location.x, 0.0, z))) for z in (-0.5, n.cao)]
        if min(p.y for p in uv) < 0.03 or max(p.y for p in uv) > 0.97 or abs(uv[0].x - 0.5) > 0.47:
            ngoai.append(ten)
    chieu_cao = {}
    dg = bpy.context.evaluated_depsgraph_get()
    for ten, n in dan.items():
        zs = []
        for o in lookdev_ro.luoi_cua(n.goc):
            if o.hide_render:
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            zs += [(ev.matrix_world @ v.co).z for v in me.vertices]
            ev.to_mesh_clear()
        chieu_cao[ten] = (round(min(zs), 3), round(max(zs), 3))
    kq = dict(giao_cat=[list(map(str, x)) for x in giao], ngoai_khung=ngoai, chan_z_dinh_z=chieu_cao,
              kiem_intersect="SACH" if not giao else "LOI")
    with open(os.path.join(a.ra, "kiem-dan-tap3.json"), "w", encoding="utf-8") as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    print("KIEM giao_cat=%d ngoai_khung=%d" % (len(giao), len(ngoai)), flush=True)
    for x in giao[:10]:
        print("    giao", x, flush=True)
    for ten, (lo, hi) in chieu_cao.items():
        print("    %-7s chan z=%.3f  dinh z=%.3f  (cao khai %.2f)" % (ten, lo, hi, chung.TRANG_PHUC[ten]["cao"]), flush=True)
    sc.render.filepath = os.path.join(a.ra, a.ten_anh)
    bpy.ops.render.render(write_still=True)
    print("ANH", sc.render.filepath + ".jpg", flush=True)


if __name__ == "__main__":
    main()
