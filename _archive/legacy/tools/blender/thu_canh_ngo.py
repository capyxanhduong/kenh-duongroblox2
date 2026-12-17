"""BÀI THỬ KHẢ NĂNG (chủ sở hữu yêu cầu 2026-12-15): dựng lại một khung ngõ đá hoàng hôn, Dương đứng dáng cam_do.
Đá, gỗ vẽ, đèn lồng, phố cổ được phép từ 2026-12-15. Biển đổi thành tên kênh mình.
blender -b --factory-startup -P tools/blender/thu_canh_ngo.py -- <ảnh ra> [540x960] [số mẫu]

Cách khớp góc máy: máy đặt ngang (không nghiêng), chân trời ở hàng 890 của khung 1080x1920, tiêu cự 1219 px.
Mọi vật được đặt bằng toạ độ điểm ảnh đọc trên khung gốc, chiếu ngược ra thế giới."""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import goc_pho_ro as pho
import lookdev_ro
import nen
from dien_xuat import dat_mat, dien

PI = math.pi
F, VH, H = 1219.0, 890.0, 1.70          # tiêu cự (px), hàng chân trời, cao máy (m)
rnd = random.Random(3)


def tuyen(hexa):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)


def diem(u, v, y):
    """Điểm ảnh (u, v) ở độ sâu y."""
    return Vector(((u - 540) / F * y, y, H - (v - VH) / F * y))


def nen_dat(u, v):
    return diem(u, v, F * H / (v - VH))


# ------------------------------------------------------------ vật liệu vẽ (thủ tục, không dùng ảnh chụp)
def _vl(ten):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def tron(mau, nham=0.75, phat=0.0):
    m, nt, b = _vl("t" + mau)
    b.inputs["Base Color"].default_value = tuyen(mau)
    b.inputs["Roughness"].default_value = nham
    b.inputs["Specular IOR Level"].default_value = 0.25
    if phat:
        b.inputs["Emission Color"].default_value = tuyen(mau)
        b.inputs["Emission Strength"].default_value = phat
    return m


def _toa_do(nt, ti_le):
    g = nt.nodes.new("ShaderNodeNewGeometry")
    x = nt.nodes.new("ShaderNodeVectorMath")
    x.operation = "MULTIPLY"
    nt.links.new(g.outputs["Position"], x.inputs[0])
    x.inputs[1].default_value = ti_le
    return x.outputs[0]


def _ramp(nt, vao, diem_mau):
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    while len(els) < len(diem_mau):
        els.new(0.5)
    for e, (p, mau) in zip(els, diem_mau):
        e.position, e.color = p, tuyen(mau)
    nt.links.new(vao, r.inputs[0])
    return r.outputs["Color"]


def da(mau, mach, ti_le=(4, 4, 4), rong_mach=0.055, go=0.55):
    """Đá ghép: mỗi ô một sắc trong `mau`, mạch tối, viên nổi, mặt lốm đốm."""
    m, nt, b = _vl("da")
    p = _toa_do(nt, ti_le)
    lech = nt.nodes.new("ShaderNodeTexNoise")            # méo ô cho bớt đều
    lech.inputs["Scale"].default_value = 1.3
    nt.links.new(p, lech.inputs["Vector"])
    cong = nt.nodes.new("ShaderNodeVectorMath")
    cong.operation = "MULTIPLY_ADD"
    nt.links.new(lech.outputs["Color"], cong.inputs[0])
    cong.inputs[1].default_value = (0.35, 0.35, 0.35)
    nt.links.new(p, cong.inputs[2])
    o = nt.nodes.new("ShaderNodeTexVoronoi")
    o.inputs["Scale"].default_value = 1.0
    nt.links.new(cong.outputs[0], o.inputs["Vector"])
    canh = nt.nodes.new("ShaderNodeTexVoronoi")
    canh.feature = "DISTANCE_TO_EDGE"
    canh.inputs["Scale"].default_value = 1.0
    nt.links.new(cong.outputs[0], canh.inputs["Vector"])
    tach = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(o.outputs["Color"], tach.inputs[0])
    mau_o = _ramp(nt, tach.outputs[0], [(i / (len(mau) - 1), c) for i, c in enumerate(mau)])
    dom = nt.nodes.new("ShaderNodeTexNoise")
    dom.inputs["Scale"].default_value = 9.0
    dom.inputs["Detail"].default_value = 4
    nt.links.new(p, dom.inputs["Vector"])
    sang = nt.nodes.new("ShaderNodeMapRange")
    sang.inputs["From Min"].default_value, sang.inputs["From Max"].default_value = 0.3, 0.7
    sang.inputs["To Min"].default_value, sang.inputs["To Max"].default_value = 0.62, 1.30
    nt.links.new(dom.outputs["Fac"], sang.inputs["Value"])
    nhan = nt.nodes.new("ShaderNodeVectorMath")
    nhan.operation = "SCALE"
    nt.links.new(mau_o, nhan.inputs[0])
    nt.links.new(sang.outputs[0], nhan.inputs["Scale"])
    trong = nt.nodes.new("ShaderNodeMapRange")
    trong.inputs["From Min"].default_value, trong.inputs["From Max"].default_value = rong_mach * 0.5, rong_mach
    nt.links.new(canh.outputs["Distance"], trong.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(trong.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = tuyen(mach)
    nt.links.new(nhan.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    vom = nt.nodes.new("ShaderNodeMapRange")
    vom.inputs["From Max"].default_value = 0.22
    nt.links.new(canh.outputs["Distance"], vom.inputs["Value"])
    cao = nt.nodes.new("ShaderNodeMath")
    cao.operation = "MULTIPLY_ADD"
    nt.links.new(dom.outputs["Fac"], cao.inputs[0])
    cao.inputs[1].default_value = 0.6
    nt.links.new(vom.outputs[0], cao.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = go
    bump.inputs["Distance"].default_value = 0.08
    nt.links.new(cao.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Specular IOR Level"].default_value = 0.3
    return m


def van(mau, ti_le=(14, 14, 1.2), nham=0.6):
    """Gỗ, sắt gỉ, vữa loang: vân nhiễu kéo dài theo trục có tỉ lệ nhỏ."""
    m, nt, b = _vl("van")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.0
    n.inputs["Detail"].default_value = 6
    nt.links.new(_toa_do(nt, ti_le), n.inputs["Vector"])
    nt.links.new(_ramp(nt, n.outputs["Fac"], [(0.30 + i * 0.40 / (len(mau) - 1), c) for i, c in enumerate(mau)]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = nham
    b.inputs["Specular IOR Level"].default_value = 0.3
    return m


# ------------------------------------------------------------ khối
def _moi(ten, me, m):
    o = bpy.data.objects.new(ten, me)
    nen.SC.collection.objects.link(o)
    me.materials.append(m)
    return o


def da_giac(ten, dinh, day, m, bo=0.012):
    """Lăng trụ: đa giác `dinh` (thế giới) đùn theo vectơ `day`."""
    n = len(dinh)
    vs = [Vector(p) for p in dinh] + [Vector(p) + Vector(day) for p in dinh]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    fs += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(ten)
    me.from_pydata(vs, [], fs)
    me.update()
    o = _moi(ten, me, m)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if bo:
        mod = o.modifiers.new("bo", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bo, 2, "ANGLE"
    return o


def hop(tam, co, m, xoay=(0, 0, 0), bo=0.012):
    x, y, z = (c / 2 for c in co)
    o = da_giac("hop", [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z)], (0, 0, 2 * z), m, bo)
    o.location, o.rotation_euler = tam, xoay
    return o


def thanh(a, b, r, m, canh=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    vong = [(math.cos(2 * PI * i / canh) * r, math.sin(2 * PI * i / canh) * r, -d.length / 2) for i in range(canh)]
    o = da_giac("thanh", vong, (0, 0, d.length), m, 0)
    o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def tam_phang(diem_anh, y, day, m, bo=0.012):
    """Đa giác vẽ theo điểm ảnh trên mặt phẳng quay thẳng về máy ở độ sâu y."""
    return da_giac("tam", [diem(u, v, y) for u, v in diem_anh], (0, day, 0), m, bo)


# mặt tiền bên phải: mặt phẳng x = A + B*y (đọc từ chân tường trên khung gốc)
A_P, B_P = 4.70, -0.715
PHAP = Vector((-1, B_P, 0)).normalized()      # hướng ra phía người xem
DOC = Vector((B_P, 1, 0)).normalized()         # dọc tường, về phía xa


def tren(u, v, ra=0.0):
    """Điểm ảnh chiếu lên mặt tiền phải; `ra` mét nhô ra trước tường."""
    k = (u - 540) / F
    a = A_P - ra * math.hypot(1, B_P)
    return diem(u, v, a / (k - B_P))


def mang(diem_anh, ra, day, m, bo=0.012):
    return da_giac("mang", [tren(u, v, ra) for u, v in diem_anh], -PHAP * day, m, bo)


def chu_viet(noi_dung, tam, xoay, co, m, offset=0.0):
    cu = bpy.data.curves.new("chu", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.offset = noi_dung, co, "CENTER", "CENTER", offset
    font = r"C:\Windows\Fonts\segoeuib.ttf"
    if os.path.exists(font):
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new("chu", cu)
    nen.SC.collection.objects.link(o)
    o.location, o.rotation_euler = tam, xoay
    cu.materials.append(m)
    return o


def den_long(u, v_tren, v_duoi, y, nhanh=1):
    """Đèn treo tường: khung nâu, kính vàng phát sáng, tay đỡ phía trái, kèm nguồn sáng ấm."""
    cao = (v_duoi - v_tren) / F * y
    c = diem(u, (v_tren + v_duoi) / 2, y)
    nau = tron("#4A2318")
    hop(c, (cao * 0.34, cao * 0.34, cao * 0.66), tron("#F4DDA8", 0.3, 0.9), bo=0.02)
    for dz, k in ((0.36, 0.52), (0.46, 0.34), (-0.36, 0.46), (0.08, 0.37)):
        hop(c + Vector((0, 0, dz * cao)), (cao * k, cao * k, cao * 0.09), nau)
    for dx in (-0.18, 0.18):
        hop(c + Vector((dx * cao, -0.18 * cao, 0)), (cao * 0.05, cao * 0.05, cao * 0.66), nau)
    hop(c + Vector((-nhanh * cao * 0.34, 0.02, cao * 0.30)), (cao * 0.44, cao * 0.12, cao * 0.10), nau)
    hop(c + Vector((-nhanh * cao * 0.54, 0.04, cao * 0.14)), (cao * 0.14, cao * 0.14, cao * 0.62), nau)
    L = bpy.data.lights.new("den", "POINT")
    L.energy, L.color, L.shadow_soft_size = 28, (1.0, 0.56, 0.18), 0.12
    o = bpy.data.objects.new("den", L)
    nen.SC.collection.objects.link(o)
    o.location = c + Vector((0, -cao * 0.75, 0))


# ------------------------------------------------------------ cảnh
def nen_duong():
    hop((0, 9, -0.11), (16, 20, 0.2), da(["#E2C88C", "#F3DEA8", "#D3B578", "#FCEBBC", "#C9AC76"], "#866A42", (3.9, 3.9, 3.9), 0.055, 0.62), bo=0)
    # viên đá rời mép gần máy cho có khối
    mat = da(["#C39A60", "#DDB777", "#B08852"], "#4F3A26", (7, 7, 7), 0.04, 0.5)
    for _ in range(0):
        p = nen_dat(rnd.uniform(40, 1040), rnd.uniform(1600, 1900))
        hop((p.x, p.y, 0.0), (rnd.uniform(.08, .2), rnd.uniform(.08, .18), 0.022), mat, (0, 0, rnd.uniform(0, 3)), 0.008)


def nap_cong():
    c = nen_dat(595, 1455)
    r = 265 / F * c.y
    vien = da(["#453A30", "#5A4C3C", "#3A322B"], "#1F1A16", (7, 7, 7), 0.05)
    xanh, xanh_t = tron("#14304E", 0.4), tron("#0A1D36", 0.4)
    thanh((c.x, c.y, 0), (c.x, c.y, 0.055), r, vien, 24)
    thanh((c.x, c.y, 0.05), (c.x, c.y, 0.085), r * 0.86, xanh_t, 24)
    for i in range(8):
        a = i * PI / 4 + 0.2
        thanh((c.x, c.y, 0.095), (c.x + math.cos(a) * r * 0.82, c.y + math.sin(a) * r * 0.82, 0.095), r * 0.035, xanh, 6)
        for j in range(5):
            b = a + PI / 8 + rnd.uniform(-.25, .25)
            d = rnd.uniform(.3, .75) * r
            hop((c.x + math.cos(b) * d, c.y + math.sin(b) * d, 0.088), (0.045, 0.01, 0.004), tron("#2C486A", 0.4), (0, 0, b + PI / 2), 0)
    for i in range(24):
        a, b = i * PI / 12, (i + 1) * PI / 12
        thanh((c.x + math.cos(a) * r * 0.84, c.y + math.sin(a) * r * 0.84, 0.09),
              (c.x + math.cos(b) * r * 0.84, c.y + math.sin(b) * r * 0.84, 0.09), r * 0.03, xanh, 6)
    thanh((c.x, c.y, 0.08), (c.x, c.y, 0.11), r * 0.09, xanh, 12)


def mat_tien_phai():
    da_am = da(["#565143", "#827557", "#66604C", "#938662", "#474438"], "#26221B", (5.2, 5.2, 7.2), 0.07, 0.9)
    da_lanh = da(["#2F3A45", "#4A5661", "#3A4550", "#5A6570"], "#161C22", (5.2, 5.2, 7.2), 0.07, 0.9)
    # trụ đá và trán tường quanh ô cửa
    mang([(560, 420), (690, 385), (690, 1200), (560, 1180)], 0.0, 0.55, da_am, 0.03)
    mang([(690, 385), (766, 440), (766, 1215), (690, 1200)], -0.10, 0.45, da_lanh, 0.02)
    mang([(690, 320), (1110, 90), (1110, 290), (690, 470)], 0.0, 0.5, da_lanh, 0.02)
    # lòng cửa tối
    mang([(750, 420), (1130, 250), (1130, 1340), (750, 1225)], -1.3, 0.1, tron("#07090C", 1.0), 0)
    mang([(766, 440), (800, 430), (800, 1215), (766, 1215)], -0.55, 0.3, da_lanh)
    # thềm đá
    mang([(500, 1172), (1140, 1372), (1140, 1425), (500, 1200)], 0.28, 0.75, da(["#4A3E30", "#6A5840", "#544636"], "#241C14", (3, 3, 3), 0.05), 0.03)
    # xà tối phía trên và mái hắt
    mang([(532, 388), (978, 108), (1140, 12), (1140, -120), (975, 30), (532, 322)], 0.22, 0.4, tron("#2A2621", 0.6), 0.02)
    mang([(532, 430), (532, 388), (978, 108), (1140, 12), (1140, 120), (975, 205)], 0.10, 0.2, tron("#1D1A17", 0.6), 0.02)
    # song sắt
    sat = tron("#1A1C1F", 0.4)
    gi = van(["#3A2A22", "#8A4A22", "#C2742E", "#5A4438"], (9, 9, 9), 0.55)
    for u in (828, 955, 1020, 1085):
        thanh(tren(u, 450, -0.12), tren(u, 1262, -0.12), 0.025, sat)
    thanh(tren(886, 415, -0.04), tren(886, 1250, -0.04), 0.042, gi)
    thanh(tren(777, 638, -0.03), tren(1115, 532, -0.03), 0.040, gi)
    thanh(tren(762, 903, -0.03), tren(1115, 912, -0.03), 0.040, gi)
    for u, v in ((886, 604), (886, 905)):
        thanh(tren(u, v, -0.06), tren(u, v, 0.04), 0.06, gi)
    # biển: chữ của kênh mình
    mang([(795, 312), (972, 232), (972, 348), (795, 428)], 0.34, 0.08, van(["#3E1E10", "#5A2C16", "#4A2412"], (2, 2, 22)))
    a, b = tren(803, 368, 0.355), tren(964, 292, 0.355)
    d = (b - a).normalized()
    len_tren = d.cross(PHAP).normalized()
    if len_tren.z < 0:
        len_tren = -len_tren
    xoay = __import__("mathutils").Matrix((d, len_tren, d.cross(len_tren))).transposed().to_euler()
    chu_viet("DƯƠNG ROBLOX", (a + b) / 2, xoay, (b - a).length / 6.3, tron("#F3E3C0", 0.6, 0.55))
    c = tren(748, 590, 0.30)
    den_long(748, 530, 665, c.y)


def nha_tren():
    """Nhà khung gỗ phía trên xà."""
    vua = van(["#C9A66E", "#E5CB94", "#D7B980"], (2.2, 2.2, 2.2), 0.8)
    go = van(["#3A1C10", "#5C2E18", "#45210F"], (9, 9, 1.0))
    tam_phang([(446, 600), (446, 125), (545, -40), (900, -40), (900, 300), (560, 520), (560, 600)], 7.9, 0.4, vua)
    for a, b, r in (((452, 130), (462, 585), 0.085), ((515, 40), (524, 540), 0.075), ((578, -30), (590, 420), 0.065),
                    ((655, -30), (668, 340), 0.075), ((446, 345), (660, 300), 0.06), ((446, 565), (600, 505), 0.085),
                    ((470, 320), (515, 130), 0.05), ((590, 30), (660, 250), 0.05), ((720, -40), (760, 280), 0.07),
                    ((840, -40), (800, 190), 0.07), ((540, -35), (650, -35), 0.08)):
        thanh(diem(*a, 7.82), diem(*b, 7.82), r, go, 4)
    # ô cửa sổ nhỏ
    tam_phang([(596, 185), (655, 160), (655, 232), (596, 255)], 7.78, 0.06, tron("#101C2A", 0.2))
    for a, b in (((594, 183), (657, 158)), ((594, 257), (657, 234)), ((594, 183), (594, 257)), ((626, 171), (626, 245)), ((657, 158), (657, 234))):
        thanh(diem(*a, 7.74), diem(*b, 7.74), 0.04, go, 4)


def goc_giua():
    """Tường gạch vàng, mái hiên gỗ, cánh cửa gỗ và thùng rượu ở giữa."""
    gach = da(["#B8742C", "#D8983F", "#A86422", "#E3AC52"], "#5A3414", (5.5, 5.5, 11), 0.09, 0.6)
    go = van(["#5A2810", "#93481C", "#B4642A", "#6E3416"], (10, 10, 0.9))
    go_toi = van(["#34180A", "#5A2A12"], (10, 10, 1.0))
    tam_phang([(440, 590), (600, 520), (600, 1180), (440, 1180)], 8.0, 0.5, gach)
    tam_phang([(398, 720), (545, 668), (600, 668), (600, 690), (545, 694), (398, 740)], 6.9, 0.55, go)
    tam_phang([(400, 738), (545, 694), (545, 712), (400, 756)], 6.95, 0.1, go_toi)
    for i in range(7):
        u = 398 + i * 25
        thanh(diem(u, 722 - i * 8.6, 6.88), diem(u + 6, 750 - i * 8.6, 6.88), 0.022, go_toi, 4)
    tam_phang([(456, 742), (578, 720), (578, 975), (456, 975)], 7.55, 0.2, go)
    for v in (760, 850, 940):
        thanh(diem(456, v, 7.5), diem(578, v - 4, 7.5), 0.035, go_toi, 4)
    for u in (456, 517, 578):
        thanh(diem(u, 735, 7.5), diem(u, 975, 7.5), 0.022, go_toi, 4)
    for u, v in ((470, 775), (555, 765), (470, 930), (555, 925)):
        hop(diem(u, v, 7.48), (0.035, 0.02, 0.035), tron("#22150C"))
    for u, v, r in ((465, 912, 60), (442, 1012, 62), (522, 1010, 66), (482, 1105, 66), (560, 1085, 60)):
        c = diem(u, v, 7.3)
        rr = r / F * 7.3
        thanh(c, c + Vector((0, 0.45, 0)), rr, go, 16)
        thanh(c + Vector((0, -0.03, 0)), c + Vector((0, 0.0, 0)), rr * 0.86, go_toi, 16)
        for dz in (-0.45, 0.0, 0.45):
            hop(c + Vector((0, -0.045, dz * rr)), (rr * 1.5, 0.012, 0.016), tron("#3A1E0E"), bo=0)
        for i in range(20):
            a, b = i * PI / 10, (i + 1) * PI / 10
            thanh(c + Vector((math.cos(a) * rr * 0.93, -0.035, math.sin(a) * rr * 0.93)),
                  c + Vector((math.cos(b) * rr * 0.93, -0.035, math.sin(b) * rr * 0.93)), 0.018, tron("#3A3430", 0.4), 5)


def tuong_trai():
    da1 = da(["#4E483C", "#726750", "#5E584A", "#85785A", "#414039"], "#1F1C16", (3.6, 3.6, 5.4), 0.075, 1.0)
    da2 = da(["#3B3C3C", "#565349", "#474845", "#666052"], "#191815", (3.4, 3.4, 5.0), 0.075, 1.0)
    # tường chính có răng thành
    tam_phang([(165, 1180), (165, 385), (185, 385), (185, 345), (235, 345), (235, 372), (270, 372), (270, 310), (300, 275),
               (345, 290), (350, 330), (400, 335), (400, 385), (447, 395), (447, 1180)], 8.6, 0.6, da1, 0.04)
    tam_phang([(345, 290), (352, 190), (447, 185), (447, 420), (400, 400), (400, 335)], 9.6, 0.5, da2)
    # khối tường thấp nhô trước, mép trái
    tam_phang([(-80, 1190), (-80, 360), (30, 360), (30, 338), (75, 338), (75, 390), (105, 390), (105, 365), (170, 370), (170, 1190)], 8.25, 0.5, da2, 0.04)
    # gờ mái tường
    for a, b in (((180, 372), (262, 372)), ((352, 388), (447, 398)), ((-60, 420), (170, 432))):
        thanh(diem(*a, 8.2), diem(*b, 8.2), 0.09, da1, 6)
    # nhà mái đỏ thấp thoáng sau tháp
    tam_phang([(70, 420), (70, 250), (100, 235), (132, 290), (132, 420)], 11.0, 0.4, da(["#8A4A44", "#A8604E", "#7A3E3C"], "#4A2624", (5, 5, 10), 0.09, 0.4))
    tam_phang([(66, 254), (100, 228), (136, 292), (128, 298), (100, 248), (70, 268)], 10.9, 0.5, tron("#6E2E30", 0.7))
    # tháp đồng hồ
    tam_phang([(-80, 370), (-80, 40), (82, 120), (82, 370)], 9.0, 0.5, da1, 0.03)
    tam_phang([(-80, 60), (-80, -40), (30, -20), (96, 105), (96, 135)], 8.85, 0.6, tron("#3A4656", 0.6))
    tam_phang([(8, 178), (48, 188), (48, 262), (8, 256)], 8.95, 0.06, tron("#D9A55A", 0.5, 0.35))
    for u, v0, v1 in ((4, 175, 258), (52, 186, 266)):
        thanh(diem(u, v0, 8.9), diem(u, v1, 8.9), 0.045, tron("#2B2F38"), 4)
    for u, v, r, m in ((-18, 318, 78, tron("#4A3320")), (-18, 318, 68, tron("#E8D3A6", 0.6, 0.25))):
        c = diem(u, v, 8.0 if r > 70 else 7.95)
        thanh(c, c + Vector((0, 0.05, 0)), r / F * 8.0, m, 32)
    c = diem(-18, 318, 7.9)
    den_ = tron("#1A130C")
    thanh(c, diem(10, 285, 7.9), 0.022, den_, 4)
    thanh(c, diem(30, 322, 7.9), 0.016, den_, 4)
    for so, u, v in (("XII", 0, 280), ("III", 40, 325)):
        chu_viet(so, diem(u, v, 7.88), (PI / 2, 0, 0), 0.12, den_)
    # ống gỉ, thang gỗ, đèn, mảng vữa trắng, bệ ván
    gi = van(["#4A2A1A", "#9A4E20", "#C8742C", "#6A3A20"], (6, 6, 2.5), 0.5)
    thanh(diem(196, 428, 8.1), diem(200, 985, 8.1), 0.062, gi)
    for v in (465, 610, 780, 945):
        hop(diem(200, v, 8.08), (0.2, 0.06, 0.06), tron("#14100C"))
    go = van(["#4A200E", "#7A3816", "#9A4C20"], (12, 12, 1.0))
    thanh(diem(285, 705, 8.0), diem(322, 990, 7.6), 0.035, go, 4)
    thanh(diem(337, 708, 8.0), diem(374, 990, 7.6), 0.035, go, 4)
    for i in range(6):
        t = 0.08 + i * 0.17
        thanh(diem(285, 705, 8.0).lerp(diem(322, 990, 7.6), t), diem(337, 708, 8.0).lerp(diem(374, 990, 7.6), t), 0.028, go, 4)
    den_long(250, 668, 722, 8.1)
    vua = van(["#8A7450", "#B9A57C", "#CDBB92"], (5, 5, 5), 0.85)
    for _ in range(46):                 # mảng vữa bong: nhiều miếng nhỏ lởm chởm
        u, v = rnd.gauss(28, 30), rnd.gauss(902, 24)
        tam_phang([(u + math.cos(k * 1.26) * rnd.uniform(3, 12), v + math.sin(k * 1.26) * rnd.uniform(2, 8)) for k in range(5)],
                  8.19 - rnd.uniform(0, .02), 0.04, vua, 0)
    tam_phang([(-60, 1062), (90, 1055), (140, 1068), (140, 1090), (-60, 1102)], 7.7, 0.6, van(["#4A2A16", "#7A4A24", "#5A341A"], (1.2, 6, 14)), 0.02)
    tam_phang([(-60, 1100), (150, 1088), (165, 1135), (-60, 1150)], 7.95, 0.4, da1, 0.03)


def bau_troi():
    sc = nen.SC
    w = bpy.data.worlds.new("troi")
    w.use_nodes = True
    sc.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    troi = _ramp(nt, sep.outputs["Z"], [(0.25, "#A9C6CF"), (0.45, "#5C9FCB"), (0.75, "#2F6FA8")])
    # máy thấy trời đúng màu; còn ánh môi trường chiếu lên vật thì yếu và hơi lạnh
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    mx.inputs[6].default_value = (0.055, 0.075, 0.11, 1)
    nt.links.new(troi, mx.inputs[7])
    nt.links.new(mx.outputs[2], bg.inputs["Color"])
    bg.inputs[1].default_value = 1.0
    # mây ấm: nhiễu trên nền trời, chỉ ở góc trên bên trái như khung gốc
    vec = nt.nodes.new("ShaderNodeVectorMath")
    vec.operation = "MULTIPLY"
    nt.links.new(tc.outputs["Generated"], vec.inputs[0])
    vec.inputs[1].default_value = (7.0, 7.0, 13.0)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.0
    n.inputs["Detail"].default_value = 9
    n.inputs["Roughness"].default_value = 0.66
    nt.links.new(vec.outputs[0], n.inputs["Vector"])
    # vùng mây: quanh hướng nhìn tới điểm ảnh (230, 40)
    kc = nt.nodes.new("ShaderNodeVectorMath")
    kc.operation = "DISTANCE"
    nt.links.new(tc.outputs["Generated"], kc.inputs[0])
    kc.inputs[1].default_value = Vector(((250 - 540) / F, 1.0, (VH - 40) / F)).normalized()
    vung_ = nt.nodes.new("ShaderNodeMapRange")
    vung_.inputs["From Min"].default_value, vung_.inputs["From Max"].default_value = 0.08, 0.30
    vung_.inputs["To Min"].default_value, vung_.inputs["To Max"].default_value = 0.20, -0.12
    nt.links.new(kc.outputs["Value"], vung_.inputs["Value"])
    cong = nt.nodes.new("ShaderNodeMath")
    nt.links.new(n.outputs["Fac"], cong.inputs[0])
    nt.links.new(vung_.outputs[0], cong.inputs[1])
    day = nt.nodes.new("ShaderNodeMapRange")
    day.interpolation_type = "SMOOTHSTEP"
    day.inputs["From Min"].default_value, day.inputs["From Max"].default_value = 0.50, 0.62
    nt.links.new(cong.outputs[0], day.inputs["Value"])
    may = nt.nodes.new("ShaderNodeMix")
    may.data_type = "RGBA"
    nt.links.new(day.outputs[0], may.inputs[0])
    nt.links.new(troi, may.inputs[6])
    nt.links.new(_ramp(nt, cong.outputs[0], [(0.54, "#C79A78"), (0.64, "#F3C987"), (0.78, "#FFE9BC")]), may.inputs[7])
    nt.links.new(may.outputs[2], mx.inputs[7])


def anh_sang():
    sc = nen.SC

    def mat_troi(huong, mau, manh, goc, bong=True):
        L = bpy.data.lights.new("nang", "SUN")
        L.energy, L.color, L.angle, L.use_shadow = manh, mau, math.radians(goc), bong
        o = bpy.data.objects.new("nang", L)
        sc.collection.objects.link(o)
        o.rotation_euler = Vector(huong).normalized().to_track_quat("-Z", "Y").to_euler()

    def vung(p, nhin, e, mau, co):
        L = bpy.data.lights.new("vung", "AREA")
        L.energy, L.color, L.size = e, mau, co
        o = bpy.data.objects.new("vung", L)
        sc.collection.objects.link(o)
        o.location = p
        o.rotation_euler = (Vector(nhin) - Vector(p)).to_track_quat("-Z", "Y").to_euler()

    mat_troi((0.55, 0.50, -0.66), (1.0, 0.70, 0.36), 2.6, 4)          # nắng chiều từ trái
    mat_troi((-0.2, 0.9, -0.25), (1.0, 0.80, 0.55), 0.55, 30, False)  # đỡ mặt trước
    vung((-3.6, 5.0, 3.4), (-0.9, 5.2, 0.0), 230, (1.0, 0.78, 0.40), 1.6)   # vệt vàng gắt trên nền bên trái
    vung((-0.3, 7.4, 4.5), (-1.8, 8.6, 1.5), 120, (1.0, 0.70, 0.34), 1.6)    # hắt tường xa
    vung((0.3, 2.6, 3.2), (0.2, 4.0, 0.0), 36, (1.0, 0.76, 0.40), 1.5)
    vung((2.6, 1.0, 2.0), (0.5, 4.5, 1.0), 14, (0.55, 0.72, 1.0), 2.0)      # phản xanh ở góc tối


def phu_de(cam_y=0.62):
    """Chữ phụ đề như khung gốc: trắng viền đen, đặt sát máy."""
    tam = diem(542, 1303, cam_y)
    co = 134 / F * cam_y
    chu_viet("Tôi nối", tam, (PI / 2, 0, 0), co, tron("#000000", 1, 0), offset=co * 0.065)
    den_ = bpy.data.objects[-1] if False else None
    t = chu_viet("Tôi nối", tam - Vector((0, 0.002, 0)), (PI / 2, 0, 0), co, tron("#FFFFFF", 1, 1.0), offset=co * 0.008)
    for o in nen.SC.collection.objects:
        if o.type == "FONT" and o.data.body == "Tôi nối":
            o.visible_shadow = False
    return t


def nhan_vat():
    chan = nen_dat(335, 1385)
    d = pho.goi_duong((chan.x, chan.y, 0.0), PI + math.atan2(chan.x, chan.y) * -1, "duong_dung", 7, 1, 1.75, "thun_do_soc")
    dien(d, "duong", "cam_do")
    dat_mat(d, "duong", "gian")
    bpy.context.view_layer.update()
    tay = d.matrix_world @ d.pose.bones["tay_duoi.R"].tail
    huong = Vector((-tay.x, -tay.y, 0)).normalized()
    a = tay + huong * 0.06 + Vector((0, 0, -0.01))
    thanh(a, a + huong * 0.16 + Vector((0.03, 0, -0.07)), 0.022, tron("#F4F1EA", 0.4), 12)


def may_quay(ra, res, mau):
    sc = nen.SC
    cd = bpy.data.cameras.new("may")
    cd.sensor_fit, cd.sensor_height = "VERTICAL", 36.0
    cd.lens = F * 36.0 / 1920
    cd.shift_y = (VH - 960) / 1920
    cam = bpy.data.objects.new("may", cd)
    sc.collection.objects.link(cam)
    cam.location, cam.rotation_euler = (0, 0, H), (PI / 2, 0, 0)
    sc.camera = cam
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.image_settings.file_format = "PNG"
    sc.eevee.taa_render_samples = mau
    for k, v in (("shadow_ray_count", 3), ("shadow_step_count", 8), ("use_raytracing", True)):
        setattr(sc.eevee, k, v)
    sc.view_settings.view_transform = "Standard"
    vl = sc.view_layers[0]
    vl.use_pass_ambient_occlusion = True
    vl.use_pass_z = True
    g = bpy.data.node_groups.new("chinh_mau", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = g.nodes.new("CompositorNodeRLayers")
    hs = g.nodes.new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = 1.0
    bc = g.nodes.new("CompositorNodeBrightContrast")
    bc.inputs["Contrast"].default_value = 0.16
    out = g.nodes.new("NodeGroupOutput")
    g.links.new(lookdev_ro.ao(sc, g, rl.outputs["Image"], 0.6, 0.8), hs.inputs["Image"])
    g.links.new(hs.outputs["Image"], bc.inputs["Image"])
    g.links.new(bc.outputs["Image"], out.inputs["Image"])
    sc.compositing_node_group = g
    r.filepath = ra
    bpy.ops.render.render(write_still=True)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    ra = os.path.abspath(a[0])
    res = [int(v) for v in (a[1] if len(a) > 1 else "540x960").split("x")]
    mau = int(a[2]) if len(a) > 2 else 24
    nen.khoi_tao()
    nhan_vat()                       # gọi trước mọi thứ khác
    bau_troi()
    anh_sang()
    nen_duong()
    nap_cong()
    mat_tien_phai()
    nha_tren()
    goc_giua()
    tuong_trai()
    phu_de()
    may_quay(ra, res, mau)
    print("XONG", ra)


main()
