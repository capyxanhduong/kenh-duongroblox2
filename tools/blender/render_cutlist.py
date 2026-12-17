"""Động cơ nhiều máy: đọc .blend (giữ góc máy chủ sở hữu chỉnh) + cutlist JSON, diễn, chuyển động máy, kiểm, lưới, video.

blender -b --factory-startup --python-exit-code 1 -P render_cutlist.py -- --blend <f.blend> --cutlist <f.json> --ra <dir>
        [--kiem] [--luoi] [--video] [--res 540x960] [--mau 16] [--shot S04,S05] [--u 0.6] [--phan 0/2]

Mỗi shot Sxx lấy vị trí, hướng, tiêu cự của camera Cam_Sxx trong .blend làm KHUNG ĐẦU, rồi cộng chuyển động tương đối.
--phan i/n: chỉ render khung có số thứ tự % n == i (chạy 2 tiến trình); tiến trình nào thấy đủ khung thì ghép video.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import actions_ro
import anh_sang_ro as AS
import check_intersect
import check_safe_frame
import chinh_rig_ro
import dien_xuat
import nen

LUOI_U = 0.65                       # ảnh đại diện của mỗi shot trong lưới
VUNG = (0.15, 0.58)                 # dải cho mắt nhân vật và chữ, tính từ mép trên


# ------------------------------------------------------------ cảnh
def doc_cutlist(duong_dan):
    with open(duong_dan, encoding="utf-8") as f:
        return json.load(f)


def nguoi_trong_canh():
    return {o["vai"]: o for o in bpy.context.scene.objects if o.type == "ARMATURE" and "vai" in o}


def _hien(o, co):
    o.hide_render = o.hide_viewport = not co


def _hien_nguoi(arm, co):
    """Ẩn/hiện cả người; vật vốn bị ẩn (tóc rig của người đội tóc khối) không được bật lại."""
    for o in arm.children_recursive:
        if "an_goc" not in o:
            o["an_goc"] = bool(o.hide_render)
        _hien(o, co and not o["an_goc"])


def dat_canh(shot, t):
    """Đặt toàn bộ cảnh ở giây t tính từ đầu shot (trừ máy quay)."""
    nguoi = nguoi_trong_canh()
    an = set(shot.get("an", ()))
    dai = shot["cuoi"] - shot["dau"]
    for k, (vai, arm) in enumerate(sorted(nguoi.items())):
        _hien_nguoi(arm, vai not in an)
        d = shot["dien"].get(vai)
        if d is None:
            continue
        u = min(1.0, t / dai)
        tu, den_ = d["tu"], d.get("den", d["tu"])
        arm.location = (tu[0] + (den_[0] - tu[0]) * u, tu[1] + (den_[1] - tu[1]) * u, arm.location.z)
        arm.rotation_euler = (0, 0, math.radians(d.get("huong", 0)))
        ta = t + d.get("lech", 0.0)
        actions_ro.ap_dang(arm, actions_ro.dang(d["hanh_dong"], ta, pha=k * 1.7))
        actions_ro.doi_mat_moc(arm, arm["ma"], d["mat"], t, noi=d.get("noi", False), pha=k * 1.3)
        chinh_rig_ro.cham_dat(arm)
    # màn hình, đèn đỏ, hạt đỏ: trước shot có "qua_han" là xanh, từ đó về sau là đỏ
    moc = shot.get("su_kien", {}).get("qua_han")
    do = t >= moc if moc is not None else bool(shot.get("_da_qua_han"))
    O = bpy.data.objects
    for ten in ("led_truoc", "led_sau"):
        _hien(O[ten], not do)
        _hien(O[ten + "_do"], do)
    O["den_do"].data.energy = (9.0 + 2.5 * math.sin(2 * math.pi * 3.0 * t)) if do else 0.0
    for i in range(6):
        h = O["hat_do_%d" % i]
        bay = None if moc is None or not do else t - moc - i * 0.07
        _hien(h, bay is not None and bay >= 0)
        if bay is not None and bay >= 0:
            goc = h.get("goc")
            if goc is None:
                h["goc"] = goc = list(h.location)
            h.location = (goc[0] + 0.045 * math.sin(5 * bay + i), goc[1], goc[2] + bay * (0.16 + 0.025 * (i % 3)))
    bpy.context.view_layer.update()


def danh_sach_shot(cl):
    da = False
    for s in cl["shots"]:
        s["_da_qua_han"] = da
        da = da or "qua_han" in s.get("su_kien", {})
    return cl["shots"]


def khung_cua(shot, fps):
    return range(int(round(shot["dau"] * fps)), int(round(shot["cuoi"] * fps)))


def gai_timeline(cutlist):
    """Ghi diễn xuất từng khung vào keyframe + marker đổi máy, để xem trực tiếp trong Blender GUI. Máy quay không bị keyframe."""
    cl = doc_cutlist(cutlist)
    fps = cl["fps"]
    sc = bpy.context.scene
    sc.render.fps = fps
    O = bpy.data.objects
    shots = danh_sach_shot(cl)
    sc.frame_start, sc.frame_end = 0, khung_cua(shots[-1], fps)[-1]
    for s in shots:
        cam = O.get("Cam_" + s["ma"])
        if cam:
            sc.timeline_markers.new(s["ma"], frame=khung_cua(s, fps)[0]).camera = cam
        for f in khung_cua(s, fps):
            dat_canh(s, f / fps - s["dau"])
            for arm in nguoi_trong_canh().values():
                arm.keyframe_insert("location", frame=f)
                arm.keyframe_insert("rotation_euler", frame=f)
                for pb in arm.pose.bones:
                    pb.keyframe_insert("rotation_euler", frame=f)
                mp = dien_xuat.vat_lieu_mat(arm).node_tree.nodes["o_mat"]
                mp.inputs["Location"].keyframe_insert("default_value", frame=f)
                for o in arm.children_recursive:
                    o.keyframe_insert("hide_render", frame=f)
                    o.keyframe_insert("hide_viewport", frame=f)
            for ten in ["led_truoc", "led_sau", "led_truoc_do", "led_sau_do"] + ["hat_do_%d" % i for i in range(6)]:
                O[ten].keyframe_insert("hide_render", frame=f)
                O[ten].keyframe_insert("hide_viewport", frame=f)
                if ten.startswith("hat"):
                    O[ten].keyframe_insert("location", frame=f)
            O["den_do"].data.keyframe_insert("energy", frame=f)
    sc.frame_set(0)


def go_keyframe():
    """Render đặt cảnh bằng code từ JSON: bỏ keyframe xem trước (không đụng máy quay trong file đã lưu)."""
    sc = bpy.context.scene
    sc.timeline_markers.clear()
    for o in bpy.data.objects:
        if o.type != "CAMERA":
            o.animation_data_clear()
        if o.type == "LIGHT":
            o.data.animation_data_clear()
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action:
            m.node_tree.animation_data_clear()


# ------------------------------------------------------------ máy quay
def may_cua(shot, u, cam_goc, cam_ra, t):
    """Đặt cam_ra = khung gốc Cam_Sxx + chuyển động tương đối tại tiến độ u (0..1)."""
    M = cam_goc.matrix_world
    vt, q = M.to_translation(), M.to_quaternion()
    phai, len_ = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    toi = q @ Vector((0, 0, -1))
    for c in shot["may"]:
        k = 1 - (1 - u) ** 2 if c.get("cong") == "ease_out" else u
        kieu = c["kieu"]
        if kieu == "push_in":
            vt = vt + toi * c["m"] * k
        elif kieu == "pull_back":
            vt = vt - toi * c["m"] * k
        elif kieu == "pan":
            vt = vt + phai * c["m"] * k
        elif kieu == "tilt":
            q = Quaternion(phai, math.radians(c["do"] * k)) @ q
        elif kieu == "orbit":
            tam = Vector(c["tam"])
            R = Quaternion((0, 0, 1), math.radians(c["do"] * k))
            vt = tam + R @ (vt - tam)
            q = R @ q
        elif kieu == "shake":
            a = c["m"] * (1.0 - 0.5 * u)
            vt = vt + phai * (a * math.sin(t * 61.0)) + len_ * (a * math.sin(t * 47.0 + 1.3))
        else:
            raise ValueError("chuyển động máy %r chưa có" % kieu)
    cam_ra.location = vt
    cam_ra.rotation_mode = "QUATERNION"
    cam_ra.rotation_quaternion = q
    cam_ra.data.lens = cam_goc.data.lens
    bpy.context.view_layer.update()


def tao_may_ra():
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("may_ra")
    cd.sensor_fit, cd.sensor_height, cd.clip_start = "VERTICAL", 36.0, 0.05
    cd.dof.use_dof = False
    o = bpy.data.objects.new("may_ra", cd)
    sc.collection.objects.link(o)
    sc.camera = o
    return o


# ------------------------------------------------------------ kiểm
class _Nv:
    def __init__(self, arm, vis):
        self.goc, self.vis = arm, vis


def _tu_tren(sc, cam, diem):
    p = world_to_camera_view(sc, cam, diem)
    return p.x, 1 - p.y, p.z


def diem_mat(arm):
    """Điểm giữa hai mắt: tâm mặt trước của đầu (lấy từ lưới đã biến dạng)."""
    dg = bpy.context.evaluated_depsgraph_get()
    dau = next(o for o in arm.children_recursive if o.type == "MESH" and o.name.startswith("dau_duong"))
    ev = dau.evaluated_get(dg)
    me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    tam = sum(pts, Vector()) / len(pts)
    truoc = Vector((-math.sin(arm.rotation_euler.z), math.cos(arm.rotation_euler.z), 0))
    xa = max((p - tam).dot(truoc) for p in pts)
    return tam + truoc * xa


def kiem(shots, fps, cam_ra):
    sc = bpy.context.scene
    bo = None
    ket = {"giao_cat": [], "khung": [], "vung": []}
    for s in shots:
        cam_goc = bpy.data.objects["Cam_" + s["ma"]]
        dai = s["cuoi"] - s["dau"]
        for nhan, u in (("dau", 0.0), ("giua", 0.5), ("cuoi", 1.0)):
            t = min(u * dai, dai - 1 / fps)
            dat_canh(s, t)
            may_cua(s, t / dai, cam_goc, cam_ra, t)
            an = set(s.get("an", ()))
            nv = {v: _Nv(a, v not in an) for v, a in nguoi_trong_canh().items()}
            bo = bo or check_intersect.BoKiemGiaoCat(sc)
            for a, b, loai in bo.kiem_khung(nv, cam_ra):
                ket["giao_cat"].append("%s %s: %s x %s (%s)" % (s["ma"], nhan, a, b, loai))
            for vai in s.get("mat_kiem", ()):
                r = check_safe_frame.kiem_khung_an_toan(sc, cam_ra, nv, vai, s["ma"])
                if r["muc"] != "OK":
                    ket["khung"].append("%s %s %s: %s %s" % (s["ma"], nhan, vai, r["muc"], ",".join(r["ly_do"])))
                x, y, z = _tu_tren(sc, cam_ra, diem_mat(nv[vai].goc))
                if not (VUNG[0] <= y <= VUNG[1] and 0.05 <= x <= 0.95 and z > 0):
                    ket["vung"].append("%s %s mắt %s: x=%.2f y=%.2f" % (s["ma"], nhan, vai, x, y))
            for ten in s.get("chu_kiem", ()):
                o = bpy.data.objects[ten]
                if o.hide_render:
                    o = bpy.data.objects[ten + "_do"]
                pts = [_tu_tren(sc, cam_ra, o.matrix_world @ Vector(c)) for c in o.bound_box]
                x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
                y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
                if not (y0 >= VUNG[0] and y1 <= VUNG[1] and x0 >= 0.02 and x1 <= 0.98):
                    ket["vung"].append("%s %s chữ %s: x %.2f-%.2f y %.2f-%.2f" % (s["ma"], nhan, ten, x0, x1, y0, y1))
    for k, v in ket.items():
        print("KIEM_%s %d" % (k.upper(), len(v)))
        for d in v:
            print("  " + d)
    return ket


# ------------------------------------------------------------ xuất
def _render(duong_dan):
    bpy.context.scene.render.filepath = duong_dan
    bpy.ops.render.render(write_still=True)


def luoi(ds_anh, ra):
    import ve_trang_phuc
    ma = ("import sys,json\nfrom PIL import Image,ImageDraw,ImageFont\nds=json.loads(sys.argv[1]);ra=sys.argv[2]\n"
          "ims=[Image.open(p).convert('RGB') for _,p in ds];w,h=ims[0].size\n"
          "g=Image.new('RGB',(w*5,h*((len(ims)+4)//5)),'black');f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',44)\n"
          "d=ImageDraw.Draw(g)\n"
          "for i,((n,_),im) in enumerate(zip(ds,ims)):\n"
          "    x,y=(i%5)*w,(i//5)*h;g.paste(im,(x,y));d.rectangle((x+8,y+8,x+112,y+64),fill='black');d.text((x+18,y+12),n,font=f,fill='white')\n"
          "g.save(ra,quality=92)\n")
    subprocess.run([ve_trang_phuc.tim_python_pillow(), "-c", ma, json.dumps(ds_anh), ra], check=True)


def ghep_video(thu_muc_khung, fps, ra):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", os.path.join(thu_muc_khung, "f%04d.png"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", ra], check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--blend", required=True)
    p.add_argument("--cutlist", required=True)
    p.add_argument("--ra", required=True)
    p.add_argument("--luoi", action="store_true")
    p.add_argument("--kiem", action="store_true")
    p.add_argument("--video", action="store_true")
    p.add_argument("--res", default="540x960")
    p.add_argument("--mau", type=int, default=16)
    p.add_argument("--shot", help="chỉ các shot này (cho --luoi/--kiem), vd S04,S05")
    p.add_argument("--u", type=float, default=LUOI_U, help="tiến độ của ảnh trong lưới")
    p.add_argument("--phan", default="0/1")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    ra = os.path.abspath(a.ra)
    os.makedirs(ra, exist_ok=True)
    cl = doc_cutlist(a.cutlist)
    fps = cl["fps"]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    nen.SC = bpy.context.scene
    go_keyframe()
    bpy.context.scene.frame_set(0)
    res = tuple(int(v) for v in a.res.split("x"))
    AS.cau_hinh_render(res, a.mau, exposure=bpy.context.scene.view_settings.exposure)
    cam_ra = tao_may_ra()
    shots = danh_sach_shot(cl)
    chon = [s for s in shots if not a.shot or s["ma"] in a.shot.split(",")]

    if a.kiem:
        ket = kiem(chon, fps, cam_ra)
        with open(os.path.join(ra, "kiem.json"), "w", encoding="utf-8") as f:
            json.dump(ket, f, ensure_ascii=False, indent=1)

    if a.luoi:
        ds = []
        for s in chon:
            dai = s["cuoi"] - s["dau"]
            t = min(a.u * dai, dai - 1 / fps)
            dat_canh(s, t)
            may_cua(s, t / dai, bpy.data.objects["Cam_" + s["ma"]], cam_ra, t)
            anh = os.path.join(ra, "luoi", s["ma"] + ".png")
            _render(anh)
            ds.append((s["ma"], anh))
        if not a.shot:
            luoi(ds, os.path.join(ra, "luoi_benchmark_15s.jpg"))

    if a.video:
        phan, n = (int(v) for v in a.phan.split("/"))
        khung = os.path.join(ra, "khung_%s" % a.res)
        os.makedirs(khung, exist_ok=True)
        bat_dau = time.time()
        so = 0
        for s in shots:
            cam_goc = bpy.data.objects["Cam_" + s["ma"]]
            dai = s["cuoi"] - s["dau"]
            for f in khung_cua(s, fps):
                if f % n != phan:
                    continue
                t = f / fps - s["dau"]
                dat_canh(s, t)
                # u đạt 1 đúng ở khung cuối của shot
                may_cua(s, min(1.0, t / (dai - 1 / fps)), cam_goc, cam_ra, t)
                _render(os.path.join(khung, "f%04d.png" % f))
                so += 1
        print("THOI_GIAN_RENDER %d khung %.0f s" % (so, time.time() - bat_dau), flush=True)
        tong = khung_cua(shots[-1], fps)[-1] + 1
        if all(os.path.exists(os.path.join(khung, "f%04d.png" % f)) for f in range(tong)):
            moi = min(os.path.getmtime(os.path.join(khung, "f%04d.png" % f)) for f in range(tong))
            if moi >= bat_dau - 3600:                       # không ghép lẫn khung của lần chạy cũ
                out = os.path.join(ra, "benchmark_15s_%dp.mp4" % res[0])
                ghep_video(khung, fps, out)
                print("VIDEO", out, os.path.getsize(out))


if __name__ == "__main__":
    main()
