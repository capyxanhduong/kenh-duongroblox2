"""Hàm dùng chung cho tap2_hoi1.py và tap2_hoi2.py: giải tay bằng FK, máy quay, cấu hình render ảnh tĩnh.

Không tự chạy gì khi nạp. Cần chạy trong Blender (bpy)."""
import math

import bpy
from mathutils import Euler, Matrix, Vector

import lookdev_ro
import nen
from dien_xuat import NEN as NEN_DANG


class Nv:
    """Bọc armature cho check_intersect / check_safe_frame (cần .goc và .vis)."""
    def __init__(self, arm, cao, ma=None):
        self.goc, self.vis, self.cao, self.ma = arm, True, cao, ma


# ------------------------------------------------------------ FK: tính vị trí xương mà không cần cập nhật depsgraph
def mw_arm(arm):
    return Matrix.LocRotScale(Vector(arm.location), Euler(arm.rotation_euler, "XYZ"), Vector(arm.scale))


def goc_hop(d):
    """Dáng đầy đủ = dáng nền NEN + các xương ghi đè (độ), cùng cách dat_dang áp dụng."""
    m = dict(NEN_DANG)
    m.update(d)
    return m


def fk_xuong(arm, ten, rot):
    chuoi, b = [], arm.data.bones[ten]
    while b:
        chuoi.append(b)
        b = b.parent
    M, rest_cha = Matrix.Identity(4), None
    for b in reversed(chuoi):
        rest = b.matrix_local
        loc = rest if rest_cha is None else rest_cha.inverted() @ rest
        R = Euler([math.radians(v) for v in rot.get(b.name, (0, 0, 0))], "XYZ").to_matrix().to_4x4()
        M = M @ loc @ R
        rest_cha = rest
    return M


def diem_xuong(arm, ten, rot, dau=False):
    """Vị trí thế giới (mét) của đầu hoặc đuôi xương `ten` ở dáng `rot`."""
    b = arm.data.bones[ten]
    p = Vector((0, 0, 0)) if dau else Vector((0, b.length, 0))
    return mw_arm(arm) @ (fk_xuong(arm, ten, rot) @ p)


def diem_duoi(arm, ben, rot):
    return diem_xuong(arm, "tay_duoi." + ben, rot)


def giai_tay(arm, ben, rot_goc, dich):
    """Tìm góc tay_tren (x, z) và tay_duoi (x) để đuôi cẳng tay (bàn tay) chạm điểm `dich` (thế giới).

    Trả về (dict xương -> (x, y, z) độ, sai số mét). Tìm theo nhiều điểm khởi đầu."""
    tt, td = "tay_tren." + ben, "tay_duoi." + ben
    gioi = ((-60, 170), (-90, 90), (0, 150))

    def sai(v):
        r = dict(rot_goc)
        r[tt], r[td] = (v[0], 0, v[1]), (v[2], 0, 0)
        return (diem_duoi(arm, ben, r) - Vector(dich)).length

    tot_v, tot = None, 1e9
    for a0 in (30, 80, 120):
        for b0 in (-40, 0, 40):
            for c0 in (30, 90):
                v, best, st = [a0, b0, c0], None, [30.0, 30.0, 30.0]
                best = sai(v)
                for _ in range(60):
                    kha = False
                    for i in range(3):
                        for d in (st[i], -st[i]):
                            w = v[:]
                            w[i] = min(max(w[i] + d, gioi[i][0]), gioi[i][1])
                            s = sai(w)
                            if s < best - 1e-7:
                                best, v, kha = s, w, True
                    if not kha:
                        st = [x * 0.5 for x in st]
                        if max(st) < 0.4:
                            break
                if best < tot:
                    tot, tot_v = best, v
    return {tt: (tot_v[0], 0, tot_v[1]), td: (tot_v[2], 0, 0)}, tot


def kiem_fk(arm, ben, rot):
    """Sai lệch (mét) giữa FK và vị trí xương thật Blender đang cho (để kiểm chứng công thức)."""
    bpy.context.view_layer.update()
    that = arm.matrix_world @ arm.pose.bones["tay_duoi." + ben].tail
    return (diem_duoi(arm, ben, rot) - that).length


# ------------------------------------------------------------ máy quay và render ảnh tĩnh
def cam_nhin(cam, vt, dich, lens):
    cam.location = vt
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y")
    cam.data.lens = lens


def tao_may(ten="may"):
    sc = nen.SC
    cd = bpy.data.cameras.new(ten)
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36.0
    cd.clip_start, cd.clip_end = 0.05, 400.0
    cd.dof.use_dof = False                      # Tầng 1: không xoá phông hậu cảnh
    cam = bpy.data.objects.new(ten, cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def cau_hinh_render(res, mau, exposure=-0.10):
    """Giống cau_hinh_render của tap2_hoi1.py (EEVEE, Standard, AO, chỉnh màu nhẹ, bloom)."""
    sc = nen.SC
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.image_settings.file_format = "PNG"
    sc.eevee.taa_render_samples = mau
    for k, v in (("shadow_ray_count", 4), ("shadow_step_count", 16), ("use_raytracing", True), ("shadow_resolution_scale", 1.0)):
        try:
            setattr(sc.eevee, k, v)
        except Exception as ex:
            print("không đặt được", k, ex)
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = exposure
    g = bpy.data.node_groups.new("chinh_mau", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    vl = sc.view_layers[0]
    vl.use_pass_ambient_occlusion = True
    vl.use_pass_z = True
    rl = g.nodes.new("CompositorNodeRLayers")
    hs = g.nodes.new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = 1.03
    bc = g.nodes.new("CompositorNodeBrightContrast")
    bc.inputs["Contrast"].default_value = 0.10
    out = g.nodes.new("NodeGroupOutput")
    ket = lookdev_ro.ao(sc, g, rl.outputs["Image"])
    g.links.new(ket, hs.inputs["Image"])
    g.links.new(hs.outputs["Image"], bc.inputs["Image"])
    cuoi = bc.outputs["Image"]
    try:
        gl = g.nodes.new("CompositorNodeGlare")
        for ten_, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", 1.2), ("Strength", 0.55), ("Size", 0.55), ("Smoothness", 0.5)):
            if ten_ in gl.inputs:
                try:
                    gl.inputs[ten_].default_value = v
                except Exception as ex:
                    print("glare", ten_, ex)
        if hasattr(gl, "glare_type"):
            gl.glare_type = "BLOOM"
        g.links.new(cuoi, gl.inputs["Image"])
        cuoi = gl.outputs["Image"]
    except Exception as ex:
        print("không dựng được Glare:", ex)
    g.links.new(cuoi, out.inputs["Image"])
    sc.compositing_node_group = g
