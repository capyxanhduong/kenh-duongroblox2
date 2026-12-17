"""Ảnh tĩnh EEVEE: blender -b -P thap_anh_sang.py -- <thư mục ra> <mã cảnh> [540x960] [16]."""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import goc_pho_ro as pho
import lookdev_ro
import nen
from dien_xuat import dat_dang, dat_mat, dien

KEM = "#F1DFBB"
DA = "#D5BD99"
KINH = "#447FA5"
VANG = "#FFC955"
CHAM = "#283F69"


def day(ten, diem, ban_kinh, mau, phat_sang=0):
    luoi = bpy.data.curves.new(ten, "CURVE")
    luoi.dimensions = "3D"
    luoi.bevel_depth = ban_kinh
    luoi.bevel_resolution = 4
    net = luoi.splines.new("BEZIER")
    net.bezier_points.add(len(diem) - 1)
    for moc, vi_tri in zip(net.bezier_points, diem):
        moc.co = vi_tri
        moc.handle_left_type = moc.handle_right_type = "AUTO"
    vat = bpy.data.objects.new(ten, luoi)
    nen.SC.collection.objects.link(vat)
    luoi.materials.append(nen.mat(pho.hx(mau), rough=0.55, emit=phat_sang))
    return vat


def rem(x, y, san, ben):
    # Mép rèm bay ra ngoài, trừ một khoảng trống giữa hai tấm cho nhân vật.
    dinh = []
    mat = []
    for i in range(19):
        t = i / 18
        x_t = x + ben * t * 0.87
        nep = 0.065 * math.sin(t * 7 * math.pi)
        dinh.extend([(x_t, y + nep, san + 2.9),
                     (x_t + ben * (0.1 + 0.25 * t), y - 0.42 * (1 - t) + nep, san + 0.3)])
        if i:
            mat.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    luoi = bpy.data.meshes.new("Nếp rèm")
    luoi.from_pydata(dinh, [], mat)
    vat = bpy.data.objects.new("Rèm ban công", luoi)
    nen.SC.collection.objects.link(vat)
    luoi.materials.append(nen.mat(pho.hx("#FAF7EB"), rough=0.85))
    vat.modifiers.new("Bề dày vải", "SOLIDIFY").thickness = 0.025


def ban_cong(y, z):
    pho.khoi((0, y - 1.06, z - 0.14), (3.6, 2.15, 0.32), KEM)
    for x in (-1.80, 1.80):
        pho.khoi((x, y - 1.06, z + 0.37), (0.20, 2.15, 0.76), DA)
        pho.khoi((x, y - 1.06, z + 0.78), (0.30, 2.15, 0.13), KEM)
    for i in range(-5, 6):
        pho.khoi((i * 0.32, y - 2.08, z + 0.37), (0.11, 0.15, 0.78), KEM)
    pho.khoi((0, y - 2.08, z + 0.79), (3.7, 0.24, 0.15), KEM)
    pho.khoi((0, y - 0.18, z + 2.95), (3.5, 0.68, 0.19), VANG)
    for ben in (-1, 1):
        rem(ben * 0.69, y - 0.32, z, ben)


def thap(y, den=False):
    pho.khoi((0, y + 2, 22), (6.2, 4.0, 44), KEM)
    for x in (-2.5, -1.23, 0, 1.23, 2.5):
        pho.khoi((x, y - 0.05, 22.5), (0.74, 0.14, 43), KINH)
        for z in range(3, 44, 2):
            pho.khoi((x, y - 0.14, z), (0.76, 0.07, 0.07), "#C0DAE1")
    for x in (-3.03, -1.87, -0.61, 0.61, 1.87, 3.03):
        pho.khoi((x, y - 0.16, 22), (0.26, 0.30, 44), DA)
    if den:
        for cot, x in enumerate((-2.5, -1.23, 0, 1.23, 2.5)):
            for tang in range(2, 21):
                if (cot * 7 + tang * 11) % 13 < 4:
                    pho.khoi((x, y - 0.13, tang * 2), (0.64, 0.05, 1.42), VANG, emit=0.65)
    ban_cong(y, 36)
    pho.khoi((0, y + 1.65, 45.3), (5.3, 4.5, 2.8), KINH)
    pho.khoi((0, y + 1.65, 46.8), (5.5, 4.7, 0.19), KEM)
    for x, z in ((-2, 47.45), (-1, 48.0), (0, 48.6), (1, 48.0), (2, 47.45)):
        pho.khoi((x, y + 0.25, z), (0.87, 1.35, 0.87), VANG,
                 rot=(0, math.pi / 4, 0), emit=0.65)


def duong(vt, huong):
    arm = pho.goi_duong(vt, huong, "duong_dung", 7, 1, 1.75, "thun_do_soc")
    return arm


def ao_tron(arm, mau):
    ao = nen.mat(pho.hx(mau), rough=0.66)
    for vat in lookdev_ro.luoi_cua(arm):
        for slot in vat.material_slots:
            if slot.material and slot.material.name.startswith(("in_than", "in_tay", "mau_3_138_31")):
                slot.link = "OBJECT"
                slot.material = ao


def dau_xuong(arm, ten, duoi=False):
    xuong = arm.pose.bones[ten]
    return arm.matrix_world @ (xuong.tail if duoi else xuong.head)


def k01(can=False):
    pho.dung()
    thap(34)
    arm = duong((-0.22, 3.16, 0.0), 3.72)
    dat_mat(arm, "duong", "vui")
    dat_dang(arm, {"than": (0, -7, -11), "dau": (21, -24, -8),
                  "tay_tren.R": (31, 0, -9), "tay_duoi.R": (55, 0, 0)})
    ds = [arm]
    for ma, cao, vt, huong, cam_xuc in (("me", 1.67, (0.83, 4.98, 0), 1.54, "to_mo"),
                                        ("doi_nu", 1.66, (0.45, 6.25, 0), 0.23, "chao"),
                                        ("ong_cu", 1.7, (-1.48, 5.68, 0), 2.02, "binh_thuong")):
        phu = pho.goi_phu(ma, cao, vt, huong, "duong_dung", 1)
        dien(phu, ma, cam_xuc)
        ds.append(phu)
    lookdev_ro.min_nhua(ds)
    bpy.context.view_layer.update()
    ban_tay = dau_xuong(arm, "tay_duoi.R", duoi=True)
    xoay = (0.16, -0.18, -0.27)
    pho.khoi(ban_tay + Vector((0, -0.09, 0.13)), (0.31, 0.032, 0.21), "#FFF0CC", rot=xoay)
    pho.khoi(ban_tay + Vector((0, -0.117, 0.13)), (0.07, 0.023, 0.07), VANG, rot=xoay)
    if can:
        mai = pho.khoi((-0.5, 1.6, 2.65), (4.7, 3.3, 0.12), "#536B7D")
        mai.name = "Mái hiên tiền cảnh"
        return ("K01A-duong-duoi-mai-hien", (-0.28, 0.52, 0.88), (-0.38, 3.34, 1.23), 37)
    return ("K01-giay-trung-tuyen", (0.36, -0.62, 0.8), (-0.12, 6.2, 3.65), 28)


def k01b():
    nen.khoi_tao()
    thap(5.7, den=True)
    return ("K01B-nguoc-nhin-thap", (2.35, 0.55, 1.55), (0.33, 6.0, 9.4), 28)


def k04b():
    nen.khoi_tao()
    y, z = 3.35, 36
    thap(y)
    pho.khoi((0, 0, -0.38), (115, 100, 0.6), "#91AD9D")
    for i in range(-5, 5):
        for j in range(-4, 1):
            cao = 2.4 + ((i * 7 + j * 3) % 5) * 0.8
            x, yd = i * 5.3, j * 6.5 - 6
            pho.khoi((x, yd, cao / 2), (3.8, 3.8, cao), "#DADEC8")
            pho.khoi((x, yd, cao), (4.05, 4.02, 0.35), "#BD795F")

    arm = duong((-1.42, 0.64, z - 0.24), 3.55)
    dat_mat(arm, "duong", "hoang")
    dat_dang(arm, {"than": (8, 11, 5), "dau": (1, 11, 0), "tay_tren.R": (35, 0, -30),
                  "tay_duoi.R": (51, 0, 0), "tay_tren.L": (27, 0, 16), "tay_duoi.L": (48, 0, 0),
                  "dui.R": (22, 0, 0), "cang.R": (-32, 0, 0)})
    ao_tron(arm, CHAM)
    bat_tu = pho.goi_phu("doi_nam", 1.82, (0.57, 2.03, z), 2.49, "duong_dung", 1)
    dien(bat_tu, "doi_nam", "chao")
    ao_tron(bat_tu, "#FFF1D2")
    lookdev_ro.min_nhua([arm, bat_tu])
    bpy.context.view_layer.update()

    tay = dau_xuong(arm, "tay_duoi.R", duoi=True)
    day("Dây treo", [(tay.x, tay.y, z - 10), tay, (tay.x + 0.16, tay.y + 0.15, z + 6)], 0.029, "#403C47")
    for x in (-0.12, 0.12):
        moc = [arm.matrix_world @ Vector((dx + x, dy, dz)) for dx, dy, dz in
               ((0, -2.0, 5.8), (0, 2.0, 6.1), (0, 2.15, 8.45), (0, -1.65, 8.89))]
        day("Quai dây an toàn", moc, 0.027, "#D48736")

    co = dau_xuong(bat_tu, "dau")
    for i in range(3):
        goc = co + Vector((0.12 + 0.055 * i, 0.19, -0.04 + 0.06 * i))
        day("Ống dẫn ánh sáng", [goc, goc + Vector((0.39, 0.02, 0.08)),
                                 Vector((1.12 + 0.105 * i, 2.36, z + 2.58)),
                                 Vector((1.12 + 0.105 * i, 3.55, z + 3.42))], 0.023, VANG, 1.4)
    return ("K04B-ba-ong-sau-gay", (-2.25, -2.35, z + 1.18), (-0.75, 1.4, z + 0.98), 25)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    thu_muc, ma = args[:2]
    res = tuple(map(int, (args[2] if len(args) > 2 else "540x960").split("x")))
    mau = int(args[3]) if len(args) > 3 else 16
    canh = {"K01": k01, "K01A": lambda: k01(can=True), "K01B": k01b, "K04B": k04b}
    ten, vi_tri, diem_nhin, tieu_cu = canh[ma]()
    pho.anh_sang()
    sc = nen.SC
    ong_kinh = bpy.data.cameras.new(ten)
    ong_kinh.sensor_fit = "VERTICAL"
    ong_kinh.sensor_height = 36
    ong_kinh.lens = tieu_cu
    may = bpy.data.objects.new(ten, ong_kinh)
    sc.collection.objects.link(may)
    may.location = vi_tri
    may.rotation_euler = (Vector(diem_nhin) - Vector(vi_tri)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = may
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = mau
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.65 if ma in {"K01A", "K01B"} else -0.25
    Path(thu_muc).mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(Path(thu_muc, ten + ".png").resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
