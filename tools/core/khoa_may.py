"""Quay thử các kiểu KHOÁ MÁY theo nhân vật. blender -b -P khoa_may.py -- <thư mục ra> [rộng] [mẫu]
4 đoạn x 2,4 s @ 15 fps. Kiểu: 1 đứng yên lia theo, 2 chạy cùng (êm), 3 khoá đầu (máy nhún theo đầu), 4 dẫn trước lượn sang bên."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nen import *
from bpy_extras.object_utils import world_to_camera_view
import lang as LG
from dang_chay import chay_that

a = sys.argv[sys.argv.index("--") + 1:]
RA, W, S = a[0], int(a[1]), int(a[2])
FPS, DAI = 24, 2.4

reset()
G = LG.dung()
nguoi_ = nv("duong", (0, 0, 0), ao="thun_do_soc", mat_="thuong")
nen_ = [nv("me", (-17, -46, 0), 35, ao="khoac_nau"), nv("tai_xe", (-19, -36, 0), 20), nv("ba_tu", (25, -72, 0), -80, ao="thun_xanh_duong")]
CAM = may((0, -120, 10), (0, -80, 6), 40)
NHIP, TOC = 3.4, 20.0                      # bước chân mỗi giây, đơn vị đi được mỗi giây (chạy nhanh)


def dat_nguoi(t):
    y = -92 + TOC * t
    nguoi_.location, nguoi_.rotation_euler = V((5.6, y, 0)), (0, 0, 0)
    chay_that(nguoi_, NHIP * t, manh=1.08, nghieng=8)
    bpy.context.view_layer.update()
    return nguoi_.matrix_world @ nguoi_.pose.bones["dau"].head + V((0, 0, .8))


def nhin(pos, tg, lens):
    CAM.location = pos
    CAM.rotation_euler = (V(tg) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    CAM.data.lens = lens
    CAM.data.dof.use_dof = True
    CAM.data.dof.focus_distance = (V(tg) - V(pos)).length
    CAM.data.dof.aperture_fstop = .45


CAO_NV = 9.72
PHAN = float(os.environ.get("PHAN", ".40"))    # cả người chiếm bao nhiêu chiều cao khung
KHUNG = CAO_NV / PHAN                           # số đơn vị thấy theo chiều dọc


def xa(huong, lens):
    """vector từ điểm nhìn tới máy, đủ xa để người chiếm đúng PHAN"""
    return V(huong).normalized() * (KHUNG * lens / 36)


def em(t, k=.14):
    """vị trí đầu đã làm mượt (trung bình quanh t)"""
    ds = [dat_nguoi(max(0, t + d)) for d in (-k, -k / 2, 0, k / 2, k)]
    return sum(ds, V((0, 0, 0))) / len(ds)


LECH = {}
cai_render(W, S, .1)
bpy.context.scene.render.use_persistent_data = True
os.makedirs(RA, exist_ok=True)
n = int(DAI * FPS)
THU = int(os.environ.get("THU", "0"))
for kieu in [int(x) for x in a[3].split(",")] if len(a) > 3 else range(4):
    for i in range(0, n, THU or 1):
        t = i / FPS
        LG.cho_chay(G["chay"], t, [(5, -92, 30), (5, -62, 30), (2, -32, 30)])
        muot = em(t)                         # đầu đã mượt (không còn nhịp nhún)
        that = dat_nguoi(max(0, t - .03))    # đầu thật, trễ rất nhẹ cho mềm
        dat_nguoi(t)
        ha = V((0, 0, -1.7))                 # từ đầu xuống giữa người
        if kieu == 0:                        # máy đứng một chỗ, xoay theo, nhún nhẹ
            cho = V((16.0, -30, 7.2))
            tg = muot.lerp(that, .35) + ha
            nhin(cho, tg, max(28, min(100, (tg - cho).length * 36 / KHUNG)))
        elif kieu == 1:                      # chạy cùng, nhún vừa
            tg = muot.lerp(that, .55) + ha
            nhin(tg + xa((3.0, -17.0, 3.0), 45), tg, 45)
        elif kieu == 2:                      # khoá đầu: máy lên xuống cùng đầu
            tg = that + ha
            nhin(tg + xa((2.2, -13.5, 1.6), 45), tg, 45)
        elif kieu == 3:                      # dẫn trước thấy mặt, lượn dần sang bên
            k = t / DAI
            goc = R(181 + 26 * (k * k * (3 - 2 * k)))
            tg = muot.lerp(that, .45) + ha
            nhin(tg + xa((math.sin(goc), -math.cos(goc), .06), 35), tg, 35)
        elif kieu in (5, 6):                 # TRACKING: chọn một điểm (đầu), giữ giữa khung, máy đi mượt
            diem = dat_nguoi(t)
            than_may = em(t, .35)            # vị trí máy đi theo đường rất mượt
            dat_nguoi(t)
            nham = diem if kieu == 5 else em(t, .18)   # 5: khoá cứng; 6: bám mượt
            dat_nguoi(t)
            nhin(than_may + xa((3.0, -17.0, 1.6), 45), nham, 45)
            bpy.context.view_layer.update()
            uv = world_to_camera_view(bpy.context.scene, CAM, diem)
            LECH.setdefault(kieu, []).append((abs(uv.x - .5), abs(uv.y - .5)))
        else:                                # nhìn ngang: soi gối và chân chạm đất (không đưa vào bản gửi)
            tg = V((muot.x, muot.y, 4.6))
            nhin(tg + V((-17, 0, .3)), tg, 24)
        bpy.context.scene.render.filepath = "%s/%05d.jpg" % (RA, kieu * n + i)
        bpy.ops.render.render(write_still=True)
    if kieu in LECH:
        print("LECH kieu %d: ngang %.2f%%, doc %.2f%% khung" % (kieu + 1, 100 * max(a for a, _ in LECH[kieu]), 100 * max(b for _, b in LECH[kieu])), flush=True)
    print("XONG kieu", kieu + 1, flush=True)
