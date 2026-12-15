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


# ------------------------------------------------------------ DÀN NHÂN VẬT TẬP 2 (dựng mới hoàn toàn, chuan-duong.md mục 2)
# Mọi người là bản sao rig Dương chunky + nhựa mịn + 24 mặt (goc_pho_ro.goi_nguoi). Không dùng đồ Tập 1 (áo công nhân, cà vạt đỏ,
# khăn quàng đỏ, dép xỏ ngón, polo vàng, áo phản quang): mỗi vai một bộ thị trấn cổ tích, màu khác nhau, giày kín.
# ma = bảng 24 mặt trong tai-nguyen/mat_ro (chỉ là nét mặt: lông mày, kính, râu...), màu tóc khớp màu lông mày.
DAI_DAN = ("#B89A64", "#6B4426", "#8A6A3C", "#4A3322")          # dây thắt lưng / thắt lưng: gai nhạt, nâu, nâu vàng, nâu đậm
TRONG_DAN = ("#D8CDAF", "#E6DCC2", "#CDBD96", "#C9B88F")       # màu áo trong (ao_khoac_mo)


def _vai(ma, cao, kieu_toc, mau_toc, ao, tay=None, quan="#2F2B36", giay="#4A3326", kieu_giay="giay", pk=(), la_duong=False,
         hoa=None, bang=None):
    return dict(ma=ma, cao=cao, kieu_toc=kieu_toc, mau_toc=mau_toc, ao_mau=ao, tay_mau=tay, quan_mau=quan, giay_mau=giay,
                giay_kieu=kieu_giay, phu_kien=tuple(pk), la_duong=la_duong, hoa=hoa, bang_hoa=dict(bang or {}))


TRANG_PHUC = {
    # Dương: tóc đỏ biến tấu nhẹ (đỏ cam hơn), gile navy đậm, áo trong kem, khăn vàng đất, quần tối, bốt nâu kín
    "duong": _vai("duong", 1.75, "rig", "#D2361F", "#1B2A4A", "#CBBB94", "#262A36", "#5A3A24", "bot", (("khan_co", "#C49A3A"),), True,
                 "gile_co_dien", dict(trong="#CBBB94", dai="#6B4426")),
    # Ông nội: gile len nâu ấm, 3 khuy đồng (khuy thứ 3 rơi ở Hồi 2), quần tối, giày nâu kín
    "ong_noi": _vai("ong_cu", 1.70, "bac", "#D6D6DC", "#86593A", "#734B2E", "#2B2A33", "#4A3326", "giay", (), False,
                  "ao_len_khuy", dict(dai="#3E2A1A", khuy=(0, 1, 3))),
    # Thị trưởng: áo choàng dài trắng kem, cầu vai và viền vàng, bốt đen nâu
    "thi_truong": _vai("tai_xe", 2.08, "ngan", "#2B2528", "#D6C9A6", "#D6C9A6", "#2D2B33", "#2B2220", "bot",
                       (("ao_choang", "#D6C9A6", "#D9A93A"), ("cau_vai", "#D9A93A")), False,
                       "ao_choang_quy_toc", dict(dai="#C9A24A")),
    "dan_aotrang": _vai("thay", 1.82, "ngan", "#2E2A2E", "#3A3F52", "#D8CDAF", "#2A2A33", "#3E2C22", "giay", (), False,
                    "ao_khoac_mo", dict(trong="#E6DCC2", dai="#6B4426", bien=1)),
    "be1": _vai("nho_1", 1.22, "ngan", "#4A2F1C", "#5B7F5C", "#C9B88F", "#3B3F57", "#4A3326", "bot", (("mu_vai", "#B65A3C"),), False, "ao_dan_lang", dict(dai="#B89A64", bien=0)),
    "be2": _vai("nho_2", 1.16, "tet", "#5A3B2A", "#C99A3A", "#C99A3A", "#3B3F57", "#4A3326", "bot", (("vay", "#5E4B7A"),), False, "ao_dan_lang", dict(dai="#8A6A3C", bien=1)),
}
# 8 cụ già (mỗi cụ một màu): ba_tu/ong_cu có lông mày bạc
for _i, _c in enumerate([
        ("ong_cu", 1.60, "hoi", "#CFCFD6", "#5B6F8A", "#C4B38A", "#33303A", "#3E2C22", "giay", (("mu_long", "#4A4F5C"),)),
        ("ba_tu", 1.52, "bui", "#D8D8E0", "#8E5B73", "#8E5B73", "#3A3340", "#33261E", "bot", (("vay", "#4A3A52"), ("khan_choang", "#C9B089"))),
        ("ong_cu", 1.58, "bac", "#E9E9EE", "#6D7F5A", "#6D7F5A", "#2F3A33", "#3E2C22", "giay", (("kinh",),)),
        ("ba_tu", 1.50, "ngan", "#C9C9D1", "#9A7B4F", "#C4B38A", "#3A3340", "#4A3326", "giay", (("tap_de", "#D9C9A3"),)),
        ("ong_cu", 1.62, "hoi", "#BFBFC8", "#7A4F6E", "#7A4F6E", "#2B2A33", "#3E2C22", "giay", (("mu_vai", "#6D7F5A"),)),
        ("ong_cu", 1.56, "bac", "#F0F0F4", "#4F6F6A", "#C9B88F", "#2B2A33", "#3E2C22", "giay", (("khan_co", "#C9962F"),)),
        ("ba_tu", 1.54, "bui", "#E0E0E6", "#566A8E", "#566A8E", "#3C4660", "#33261E", "bot", (("vay", "#3C4660"),)),
        ("ong_cu", 1.64, "ngan", "#D3D3DA", "#8B6A52", "#C4B38A", "#2F2B36", "#4A3326", "giay", (("mu_long", "#53483A"),))]):
    TRANG_PHUC["cu%d" % _i] = _vai(_c[0], _c[1], _c[2], _c[3], _c[4], _c[5], _c[6], _c[7], _c[8], _c[9], False,
                                   "ao_khoac_mo" if _i % 2 == 0 else "ao_dan_lang",
                                   dict(trong=TRONG_DAN[_i % 4], dai=DAI_DAN[(_i + 1) % 4], bien=_i))
# 16 dân làng (nam/nữ, trẻ/trung niên; một bà đội nón lá)
for _i, _c in enumerate([
        ("me", 1.66, "dai", "#241C1E", "#B65A3C", "#C9B88F", "#33303A", "#4A3326", "bot", (("vay", "#3B4A6B"),)),
        ("doi_nam", 1.76, "ngan", "#5A3B24", "#4F7A5C", "#C9B88F", "#2F2B36", "#3E2C22", "giay", (("mu_long", "#4A3E30"),)),
        ("doi_nu", 1.66, "tet", "#2A2024", "#C99A3A", "#C99A3A", "#33303A", "#3E2C22", "giay", (("vay", "#4B3A5C"), ("khan_choang", "#7A8A5C"))),
        ("tai_xe", 1.80, "ngan", "#2B2528", "#3F5C80", "#3F5C80", "#2A2A33", "#4A3326", "bot", (("khan_co", "#9A6A3C"),)),
        ("me", 1.64, "bui", "#3A2A22", "#6E8F7A", "#C9B88F", "#33303A", "#3E2C22", "giay", (("tap_de", "#EDE3CC"),)),
        ("bac_si", 1.74, "ngan", "#2E2A2E", "#7A4F3C", "#C9B88F", "#2F2B36", "#4A3326", "bot", (("non_la", "#D9B56A"),)),
        ("ky_su", 1.80, "ngan", "#4A2F1C", "#8E6A3F", "#8E6A3F", "#2F2B36", "#3E2C22", "giay", (("mu_vai", "#5F6F8A"),)),
        ("doi_nu", 1.68, "dai", "#3C2A22", "#5B7FA6", "#C9B88F", "#3A3340", "#4A3326", "bot", (("vay", "#7A4F3C"),)),
        ("thay", 1.82, "ngan", "#2E2A2E", "#6A4C7A", "#6A4C7A", "#2A2A33", "#3E2C22", "giay", ()),
        ("bao_ve", 1.82, "hoi", "#2B2528", "#4A6B5C", "#C9B88F", "#2B2A33", "#3E2C22", "giay", (("mu_long", "#3A3F4A"),)),
        ("ba_tu", 1.60, "bui", "#B8B8C0", "#8C5E4A", "#8C5E4A", "#3A3340", "#33261E", "bot", (("non_la", "#D9B56A"), ("vay", "#5A4636"))),
        ("doi_nam", 1.76, "ngan", "#5A3B24", "#A8743C", "#C9B88F", "#2F2B36", "#4A3326", "bot", ()),
        ("me", 1.66, "tet", "#2A2024", "#9C4F5E", "#C9B88F", "#33303A", "#3E2C22", "giay", (("vay", "#4A5C58"),)),
        ("tai_xe", 1.80, "ngan", "#2B2528", "#3E7A74", "#3E7A74", "#2A2A33", "#3E2C22", "giay", (("mu_vai", "#7A5A3A"),)),
        ("doi_nu", 1.64, "bui", "#2A2024", "#6E5C8A", "#6E5C8A", "#33303A", "#4A3326", "giay", (("khan_choang", "#C9B089"),)),
        ("ky_su", 1.78, "ngan", "#4A2F1C", "#5E6E4C", "#C9B88F", "#2F2B36", "#3E2C22", "bot", (("kinh",),))]):
    TRANG_PHUC["dan%d" % _i] = _vai(_c[0], _c[1], _c[2], _c[3], _c[4], _c[5], _c[6], _c[7], _c[8], _c[9], False,
                                    "ao_dan_lang" if _i % 2 == 0 else "ao_khoac_mo",
                                    dict(trong=TRONG_DAN[_i % 4], dai=DAI_DAN[_i % 4], bien=_i))
N_DAN = 16


def nguoi(ten, vi_tri, huong, dong_tac="duong_dung", khung=7, cao=None, khuy=None, **ghi_de):
    """Dựng một nhân vật Tập 2 theo TRANG_PHUC[ten] (goc_pho_ro.goi_nguoi) và trả về Nv(arm, cao, mã_mặt).
    khuy: chỉ số khuy còn lại của ông nội (mặc định 3 khuy; ở Hồi 1 còn đủ 4 khuy). ghi_de ghi đè bất kỳ trường nào của bộ."""
    import goc_pho_ro as pho
    sp = dict(TRANG_PHUC[ten])
    sp.update(ghi_de)
    c = cao or sp["cao"]
    pk = list(sp["phu_kien"])
    bang = dict(sp.get("bang_hoa") or {})
    if ten == "ong_noi" and khuy is not None:
        bang["khuy"] = tuple(khuy)
    arm = pho.goi_nguoi(vi_tri, huong, dong_tac, khung, 1, c, ten=ten, la_duong=sp["la_duong"], kieu_toc=sp["kieu_toc"],
                        mau_toc=sp["mau_toc"], ao_mau=sp["ao_mau"], tay_mau=sp["tay_mau"], quan_mau=sp["quan_mau"],
                        giay_mau=sp["giay_mau"], giay_kieu=sp["giay_kieu"], phu_kien=pk,
                        hoa=sp.get("hoa"), bang_hoa=bang)
    return Nv(arm, c, sp["ma"])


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
