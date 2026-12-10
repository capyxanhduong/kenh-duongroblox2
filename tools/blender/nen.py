"""Hàm nền dựng khối thô trong Blender (EEVEE): vật khối, vật liệu, nhân vật có khớp, xe đạp, IK hai khúc.
Quy ước: 1 đơn vị = 1 mét; nhân vật cao 1,72 m, nhìn về +Y khi heading = 0; heading h quay quanh Z, hướng nhìn = (-sin h, cos h).
Tên khớp theo quy ước kênh: goc, hong, than, dau, tay_tren.L/R, tay_duoi.L/R, dui.L/R, cang.L/R (L = phía -X, R = phía +X).
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

SC = None
TAP = {}
_MESH = {}
_MAT = {}
CHAN = []  # hộp chặn tầm nhìn / chạm máy: (min xyz, max xyz)


def khoi_tao():
    global SC
    SC = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for k in ("_MESH", "_MAT"):
        globals()[k].clear()
    TAP.clear()
    CHAN.clear()


def tap(ten):
    c = bpy.data.collections.new(ten)
    SC.collection.children.link(c)
    TAP[ten] = c
    return c


def _lin(c):
    return tuple((x ** 2.2) for x in c[:3])


def _proc(m, b, kieu, c):
    """Bề mặt thủ tục theo toạ độ thế giới (không phụ thuộc cỡ vật): kieu = co | nhua | tuong | ngoi | go | gach | nhe.
    Nhân màu gốc c (tuyến tính) với các lớp nhiễu và dải, thêm nhám và gồ nhẹ. Chỉ dùng cho vật đứng yên."""
    nt = m.node_tree
    nd = nt.nodes
    L = nt.links
    pos = nd.new("ShaderNodeNewGeometry")

    def nguon(stretch=None):
        if stretch is None:
            return pos.outputs["Position"]
        mp = nd.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        L.new(pos.outputs["Position"], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def nhieu(scale, chi_tiet=4.0, nham=0.55, stretch=None):
        n = nd.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = chi_tiet
        n.inputs["Roughness"].default_value = nham
        L.new(nguon(stretch), n.inputs["Vector"])
        return n.outputs["Fac"]

    def khoang(fac, lo, hi):
        mr = nd.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = lo
        mr.inputs["To Max"].default_value = hi
        L.new(fac, mr.inputs["Value"])
        return mr.outputs["Result"]

    cur = None

    def nhan(fac):
        nonlocal cur
        mx = nd.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        if cur is None:
            mx.inputs[6].default_value = (c[0], c[1], c[2], 1)
        else:
            L.new(cur, mx.inputs[6])
        L.new(fac, mx.inputs[7])
        cur = mx.outputs[2]

    gồ = None
    if kieu == "co":
        nhan(khoang(nhieu(0.06, 3), 0.66, 1.30))         # mảng nắng và bóng râm cả đồng cỏ (nhìn từ trên cao)
        nhan(khoang(nhieu(0.3, 3), 0.80, 1.20))          # đám cỏ vài mét
        nhan(khoang(nhieu(1.3, 3), 0.84, 1.18))          # mảng đậm nhạt gần
        nhan(khoang(nhieu(38, 5), 0.82, 1.14))           # hạt mịn
        gồ = (nhieu(45, 4), 0.22)
        b.inputs["Roughness"].default_value = 0.95
    elif kieu == "nhua":
        nhan(khoang(nhieu(0.12, 3), 0.84, 1.14))         # vết ố, vá lớn trên mặt đường
        nhan(khoang(nhieu(1.6, 3), 0.86, 1.10))
        nhan(khoang(nhieu(70, 6), 0.84, 1.14))
        gồ = (nhieu(110, 4), 0.12)
        b.inputs["Roughness"].default_value = 0.78
    elif kieu == "tuong":
        nhan(khoang(nhieu(5, 3), 0.92, 1.06))
        nhan(khoang(nhieu(85, 2), 0.95, 1.04))
        gồ = (nhieu(90, 3), 0.06)
        b.inputs["Roughness"].default_value = 0.92
    elif kieu == "ngoi":       # hàng ngói: dải ngang theo độ cao + mỗi viên một sắc
        w = nd.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"
        w.bands_direction = "Z"
        w.inputs["Scale"].default_value = 5.0
        w.inputs["Distortion"].default_value = 0.0
        L.new(pos.outputs["Position"], w.inputs["Vector"])
        nhan(khoang(w.outputs["Fac"], 0.74, 1.08))
        nhan(khoang(nhieu(9, 2), 0.88, 1.10))
        gồ = (w.outputs["Fac"], 0.25)
        b.inputs["Roughness"].default_value = 0.7
    elif kieu == "go":         # vân gỗ kéo dài
        w = nd.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"
        w.bands_direction = "Y"
        w.inputs["Scale"].default_value = 7.0
        w.inputs["Distortion"].default_value = 4.0
        w.inputs["Detail"].default_value = 2.0
        L.new(nguon((1.0, 0.25, 1.0)), w.inputs["Vector"])
        nhan(khoang(w.outputs["Fac"], 0.80, 1.14))
        nhan(khoang(nhieu(14, 3, 0.5, (1.0, 0.12, 1.0)), 0.90, 1.08))
        gồ = (w.outputs["Fac"], 0.10)
        b.inputs["Roughness"].default_value = 0.6
    elif kieu == "gach":       # gạch vuông 2 m xen sắc nhẹ + nhiễu
        ck = nd.new("ShaderNodeTexChecker")
        ck.inputs["Scale"].default_value = 0.5
        ck.inputs["Color1"].default_value = (1, 1, 1, 1)
        ck.inputs["Color2"].default_value = (0.9, 0.9, 0.9, 1)
        L.new(pos.outputs["Position"], ck.inputs["Vector"])
        nhan(ck.outputs["Color"])
        nhan(khoang(nhieu(7, 3), 0.92, 1.07))
        nhan(khoang(nhieu(80, 3), 0.94, 1.05))
        b.inputs["Roughness"].default_value = 0.7
    elif kieu == "nuoc":        # mặt hồ gợn sóng
        nhan(khoang(nhieu(0.05, 3), 0.85, 1.18))
        nhan(khoang(nhieu(0.5, 2, 0.5, (1.0, 3.0, 1.0)), 0.93, 1.09))
        gồ = (nhieu(0.9, 3, 0.55, (1.0, 2.5, 1.0)), 0.35)
        b.inputs["Roughness"].default_value = 0.8
    else:                       # nhe
        nhan(khoang(nhieu(9, 3), 0.93, 1.07))
    L.new(cur, b.inputs["Base Color"])
    if gồ:
        bp = nd.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = gồ[1]
        bp.inputs["Distance"].default_value = 0.05
        L.new(gồ[0], bp.inputs["Height"])
        L.new(bp.outputs["Normal"], b.inputs["Normal"])


def mat(rgb, rough=0.85, emit=0.0, alpha=1.0, kieu=None):
    key = (tuple(round(x, 3) for x in rgb[:3]), rough, emit, alpha, kieu)
    if key in _MAT:
        return _MAT[key]
    m = bpy.data.materials.new("mt%d" % len(_MAT))
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    r, g, bl = _lin(rgb)
    b.inputs["Base Color"].default_value = (r, g, bl, 1)
    b.inputs["Roughness"].default_value = rough
    if kieu:
        _proc(m, b, kieu, (r, g, bl))
    if emit:
        b.inputs["Emission Color"].default_value = (r, g, bl, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    _MAT[key] = m
    return m


TRANG_THAI = ["binh_thuong", "vui", "ngac_nhien", "so_hai", "buon", "gian_du", "chan_ghet", "ngai_ngung"]
_ATLAS = {}


def mat_duong(ten, da):
    """Vật liệu mặt 2D vector Rô (bảng 16 ô vẽ bởi ve_mat.py): nền da của nhân vật, nét mực đè lên. Trả (vật liệu, nút mapping)."""
    import os
    import bpy
    if "img" not in _ATLAS:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tai-nguyen", "mat_duong.png")
        im = bpy.data.images.load(p)
        im.alpha_mode = "STRAIGHT"
        _ATLAS["img"] = im
    m = bpy.data.materials.new("mat_duong_" + ten)
    m.use_nodes = True
    nt = m.node_tree
    nd = nt.nodes
    b = nd.get("Principled BSDF")
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.vector_type = "POINT"
    mp.inputs["Scale"].default_value = (0.25, 0.25, 1.0)
    tx = nd.new("ShaderNodeTexImage")
    tx.image = _ATLAS["img"]
    tx.interpolation = "Linear"
    tx.extension = "EXTEND"
    mx = nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    r, g, bl = _lin(da)
    mx.inputs[6].default_value = (r, g, bl, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Alpha"], mx.inputs[0])
    nt.links.new(tx.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    return m, mp


def _mesh(kind):
    if kind in _MESH:
        return _MESH[kind]
    m = bpy.data.meshes.new("m_" + kind)
    if kind == "cube":
        v = [(x, y, z) for z in (-.5, .5) for y in (-.5, .5) for x in (-.5, .5)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        m.from_pydata(v, [], f)
    elif kind == "plane":
        m.from_pydata([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [], [(0, 1, 2, 3)])
    elif kind == "mat":       # tấm mặt đứng, pháp tuyến +Y, UV phủ kín 0..1
        m.from_pydata([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)], [], [(0, 3, 2, 1)])
        uv = m.uv_layers.new(name="UVMap")
        for lp in m.loops:
            x, _, z = m.vertices[lp.vertex_index].co
            uv.data[lp.index].uv = (x + .5, z + .5)
    else:
        bm = bmesh.new()
        if kind == "cyl":
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=.5, radius2=.5, depth=1.0)
        elif kind == "cone":
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=.5, radius2=0.0, depth=1.0)
        elif kind == "pyr":  # chóp 4 mặt, đáy xoay sẵn 45 độ để khớp ô vuông cạnh 1
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=4, radius1=.7071, radius2=0.0, depth=1.0)
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 4, 3, "Z"))
        elif kind == "ico":
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.5)
        elif kind == "ico2":       # tán lá, bụi cây: khối nhiều mặt hơn
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.5)
        elif kind == "cau":        # cầu mềm (mây)
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.5)
            for f in bm.faces:
                f.smooth = True
        bm.to_mesh(m)
        bm.free()
    m.update()
    m.materials.append(None)
    _MESH[kind] = m
    return m


def _mesh_bo(s):
    """Khối hộp bo cạnh: dựng đúng kích thước thật, vát cạnh bán kính đều, rồi co về khối đơn vị để o.scale vẫn dùng được cho hoạt ảnh."""
    key = "bo_%.2f_%.2f_%.2f" % tuple(s)
    if key in _MESH:
        return _MESH[key]
    r = min(0.045, 0.16 * min(s))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(s), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=2, profile=0.6, affect="EDGES", clamp_overlap=True)
    bmesh.ops.scale(bm, vec=Vector((1.0 / s[0], 1.0 / s[1], 1.0 / s[2])), verts=bm.verts)
    m = bpy.data.meshes.new(key)
    bm.to_mesh(m)
    bm.free()
    m.update()
    m.materials.append(None)
    _MESH[key] = m
    return m


def vat(ten, kind="cube", loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), rgb=(.7, .7, .7), cha=None, ntap=None,
        rough=0.85, emit=0.0, alpha=1.0, chan=False, kieu=None):
    if kind == "cube" and min(scale) >= 0.07 and max(scale) <= 30:
        luoi = _mesh_bo(scale)
    else:
        luoi = _mesh(kind)
    o = bpy.data.objects.new(ten, luoi)
    (TAP[ntap] if ntap else SC.collection).objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.scale = scale
    s = o.material_slots[0]
    s.link = "OBJECT"
    s.material = mat(rgb, rough, emit, alpha, kieu)
    if cha is not None:
        o.parent = cha
    if chan:
        dang_chan(loc, scale, rot)
    return o


def dang_chan(loc, scale, rot=(0, 0, 0)):
    """Đăng ký hộp chặn (xấp xỉ: nếu xoay quanh Z thì lấy bán kính ngoài)."""
    sx, sy, sz = scale
    if abs(rot[2]) > 1e-3:
        r = math.hypot(sx, sy) / 2
        hx = hy = r
    else:
        hx, hy = sx / 2, sy / 2
    CHAN.append(((loc[0] - hx, loc[1] - hy, loc[2] - sz / 2), (loc[0] + hx, loc[1] + hy, loc[2] + sz / 2)))


def thanh(ten, p1, p2, day=0.06, rgb=(.3, .3, .3), cha=None, ntap=None):
    """Thanh hộp nối hai điểm (cục bộ theo cha nếu có)."""
    a, b = Vector(p1), Vector(p2)
    d = b - a
    q = d.to_track_quat("Z", "Y")
    o = vat(ten, "cube", tuple((a + b) / 2), (day, day, d.length), rgb=rgb, cha=cha, ntap=ntap)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q
    return o


def khop(ten, cha=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(ten, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.05
    SC.collection.objects.link(e)
    e.location = loc
    if cha is not None:
        e.parent = cha
    return e


_FONT = None


def chu(txt, loc, rot=(0, 0, 0), size=0.3, rgb=(.05, .05, .05), cha=None, ntap=None, dam=True, extrude=0.01, align="CENTER"):
    global _FONT
    if _FONT is None:
        try:
            _FONT = bpy.data.fonts.load("C:/Windows/Fonts/arialbd.ttf")
        except Exception:
            _FONT = False
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = txt
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    if _FONT:
        cu.font = _FONT
    o = bpy.data.objects.new("chu_" + txt[:12], cu)
    (TAP[ntap] if ntap else SC.collection).objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat(rgb, 0.6))
    if cha is not None:
        o.parent = cha
    return o


# ---------------------------------------------------------------- IK hai khúc
def ik2(S, T, a, b, pole):
    """Vị trí khuỷu/gối cho khúc dài a rồi b, từ S tới T (T bị kẹp nếu quá tầm). Trả (u1, u2): hướng hai khúc."""
    dv = T - S
    d = min(max(dv.length, abs(a - b) + 1e-3), a + b - 1e-3)
    dh = dv.normalized() if dv.length > 1e-6 else Vector((0, 0, -1))
    cosA = (a * a + d * d - b * b) / (2 * a * d)
    sinA = math.sqrt(max(0.0, 1 - cosA * cosA))
    perp = pole - dh * pole.dot(dh)
    if perp.length < 1e-4:
        perp = Vector((1, 0, 0)) - dh * dh.x
    perp.normalize()
    E = S + dh * (a * cosA) + perp * (a * sinA)
    return (E - S).normalized(), ((S + dh * d) - E).normalized()


def _qd(v):
    return Vector((0, 0, -1)).rotation_difference(v)


# ---------------------------------------------------------------- nhân vật
class Nguoi:
    A = 0.40   # đùi
    B = 0.38   # cẳng
    HONG = 0.13
    VAI = (0.35, 0.0, 0.55)
    DAI_T = 0.30
    DAI_D = 0.30

    def __init__(self, ten, ao=(.9, .8, .1), quan=(.2, .2, .3), da=(.95, .75, .6), toc=(.1, .07, .05), mu=None, ao_phu=None, ma=False):
        self.ten = ten

        def _v(*a, **k):
            if ma:   # bóng ma: vàng trong suốt phát sáng nhẹ
                k["rgb"] = (.95, .82, .35)
                k["alpha"] = 0.35
                k["emit"] = 1.2
            return vat(*a, **k)

        self.parts = []
        P = self.parts
        self.goc = khop(ten + ".goc")
        self.hong = khop(ten + ".hong", self.goc, (0, 0, 0.78))
        self.than = khop(ten + ".than", self.hong)
        self.dau = khop(ten + ".dau", self.than, (0, 0, 0.60))
        self.td = {}
        self.dui = {}
        self.cang = {}
        self.tt = {}
        for s, sg in (("L", -1), ("R", 1)):
            self.tt[s] = khop(ten + ".tay_tren." + s, self.than, (sg * 0.35, 0, 0.55))
            self.td[s] = khop(ten + ".tay_duoi." + s, self.tt[s], (0, 0, -0.30))
            self.dui[s] = khop(ten + ".dui." + s, self.hong, (sg * 0.13, 0, 0))
            self.cang[s] = khop(ten + ".cang." + s, self.dui[s], (0, 0, -0.40))
            for j in (self.tt[s], self.td[s], self.dui[s], self.cang[s]):
                j.rotation_mode = "QUATERNION"
            P.append(_v(ten + ".tay_tren_" + s, "cube", (0, 0, -.15), (.15, .15, .30), rgb=(ao_phu or ao), cha=self.tt[s]))
            P.append(_v(ten + ".tay_duoi_" + s, "cube", (0, 0, -.15), (.14, .14, .30), rgb=da, cha=self.td[s]))
            P.append(_v(ten + ".dui_" + s, "cube", (0, 0, -.20), (.20, .20, .40), rgb=quan, cha=self.dui[s]))
            P.append(_v(ten + ".cang_" + s, "cube", (0, 0, -.19), (.19, .19, .38), rgb=quan, cha=self.cang[s]))
            P.append(_v(ten + ".chan_" + s, "cube", (0, .05, -.345), (.19, .30, .07), rgb=(.12, .1, .1), cha=self.cang[s]))
        P.append(_v(ten + ".than_m", "cube", (0, 0, .30), (.52, .28, .60), rgb=ao, cha=self.than))
        P.append(_v(ten + ".dau_m", "cube", (0, 0, .17), (.34, .34, .34), rgb=da, cha=self.dau))
        P.append(_v(ten + ".toc", "cube", (0, -.005, .31), (.36, .37, .08), rgb=toc, cha=self.dau))
        self.mat_f = None       # tấm mặt 2D vector Rô; bóng ma không có mặt
        self.mp_f = None
        self.tt_mac_dinh = "binh_thuong"
        self._tt = None
        if not ma:
            self.mat_f = vat(ten + ".mat", "mat", (0, .1712, .137), (.300, 1.0, .245), rgb=da, cha=self.dau)
            vm, self.mp_f = mat_duong(ten, da)
            self.mat_f.material_slots[0].material = vm
            P.append(self.mat_f)
        if mu == "non_la":
            P.append(_v(ten + ".non", "cone", (0, 0, .43), (.78, .78, .22), rgb=(.82, .7, .35), cha=self.dau))
        elif mu == "mu_ks":
            P.append(_v(ten + ".mu", "cube", (0, 0, .37), (.40, .40, .10), rgb=(.95, .8, .1), cha=self.dau))
        self.vis = None
        self.hien(False)

    def hien(self, on):
        if on == self.vis:
            return
        self.vis = on
        for o in self.parts:
            o.hide_render = not on
            o.hide_viewport = not on

    def bieu_cam(self, mo=0.0, to=0.0, tt=None):
        """Mặt 2D: tt = một trong TRANG_THAI (None: trạng thái mặc định của nhân vật, hoặc ngạc nhiên nếu to > 0,55);
        mo > 0,5 là miệng mở (đang nói hoặc há)."""
        if self.mp_f is None:
            return
        if tt is None:
            tt = "ngac_nhien" if to > 0.55 else self.tt_mac_dinh
        i = TRANG_THAI.index(tt) * 2 + (1 if mo > 0.5 else 0)
        if i == self._tt:
            return
        self._tt = i
        self.mp_f.inputs["Location"].default_value = ((i % 4) * 0.25, (3 - i // 4) * 0.25, 0.0)

    @staticmethod
    def _M3(m):
        return m.to_3x3()

    def dat(self, p, h, hz=None, lean=0.0, dau=(0.0, 0.0), chan=None, tay=None, xoan=0.0, lac=0.0, rut=0.0):
        """lean > 0 là cúi về phía trước. chan/tay: ('g', (th_L, k_L, th_R, k_R)) góc trực tiếp; ('ik', TL, TR, pole) mục tiêu thế giới (None = buông)."""
        A, B = self.A, self.B
        legs = (0.0, 0.0, 0.0, 0.0)
        if chan and chan[0] == "g":
            legs = chan[1]
        if hz is None:
            hz = max(A * math.cos(legs[0]) + B * math.cos(legs[0] - legs[1]),
                     A * math.cos(legs[2]) + B * math.cos(legs[2] - legs[3]))
        Mg = Matrix.Translation(Vector(p)) @ Matrix.Rotation(h, 4, "Z")
        Mh = Mg @ Matrix.Translation((lac * 0.04, 0, hz))      # lac: đổi trọng tâm sang bên (-1..1)
        Mt = Mh @ Matrix.Rotation(xoan, 4, "Z") @ Matrix.Rotation(-lac * 0.5, 4, "Y") @ Matrix.Rotation(-lean, 4, "X")
        self.goc.location = p
        self.goc.rotation_euler = (0, 0, h)
        self.hong.location = (lac * 0.04, 0, hz)
        self.than.rotation_euler = (-lean, -lac * 0.5, xoan)
        self.dau.rotation_euler = (dau[0], 0, dau[1])
        self.dau.location = (0, 0, 0.60 - 0.045 * rut)         # rut 0..1: rụt cổ, so vai
        for s, sg in (("L", -1), ("R", 1)):
            self.tt[s].location = (sg * (0.35 - 0.02 * rut), 0, 0.55 + 0.07 * rut)
        M3h = Mh.to_3x3()
        M3t = Mt.to_3x3()
        # chân
        for i, s in enumerate(("L", "R")):
            sg = -1 if s == "L" else 1
            if chan and chan[0] == "ik" and chan[1 + i] is not None:
                S = Mh @ Vector((sg * self.HONG, 0, 0))
                u1, u2 = ik2(S, Vector(chan[1 + i]), A, B, Vector(chan[3]))
                q1 = _qd(M3h.inverted() @ u1)
                q2 = _qd((M3h @ q1.to_matrix()).inverted() @ u2)
            else:
                th, k = legs[2 * i], legs[2 * i + 1]
                q1 = Quaternion((1, 0, 0), th)
                q2 = Quaternion((1, 0, 0), -k)
            self.dui[s].rotation_quaternion = q1
            self.cang[s].rotation_quaternion = q2
        # tay
        arms = (0.0, 0.0, 0.0, 0.0)
        if tay and tay[0] == "g":
            arms = tay[1]
        for i, s in enumerate(("L", "R")):
            sg = -1 if s == "L" else 1
            if tay and tay[0] == "ik" and tay[1 + i] is not None:
                S = Mt @ Vector((sg * self.VAI[0], 0, self.VAI[2]))
                u1, u2 = ik2(S, Vector(tay[1 + i]), self.DAI_T, self.DAI_D, Vector(tay[3]))
                q1 = _qd(M3t.inverted() @ u1)
                q2 = _qd((M3t @ q1.to_matrix()).inverted() @ u2)
            else:
                q1 = Quaternion((1, 0, 0), arms[2 * i])
                q2 = Quaternion((1, 0, 0), arms[2 * i + 1])
            self.tt[s].rotation_quaternion = q1
            self.td[s].rotation_quaternion = q2
        return Mg

    def tay_the_gioi(self, s, p, h, hz, lean):
        """Vị trí thế giới của vai (để chọn mục tiêu)."""
        Mg = Matrix.Translation(Vector(p)) @ Matrix.Rotation(h, 4, "Z")
        Mt = Mg @ Matrix.Translation((0, 0, hz)) @ Matrix.Rotation(-lean, 4, "X")
        return Mt @ Vector(((-1 if s == "L" else 1) * self.VAI[0], 0, self.VAI[2]))


def huong(h):
    return Vector((-math.sin(h), math.cos(h), 0))


def heading_tu(dx, dy):
    return math.atan2(-dx, dy)


# ---------------------------------------------------------------- xe đạp
class Xe:
    R = 0.34
    BB = (0.0, 0.08, 0.28)      # trục giữa (y, z) = (BB[1], BB[2])
    LUC = 0.17
    GHI_DONG = (0.0, -0.50, 0.34)
    TRUOC = (0.0, 0.58, 0.34)

    def __init__(self, ten, rgb=(.8, .15, .15)):
        self.ten = ten
        self.parts = []
        P = self.parts
        self.goc = khop(ten + ".goc")
        self.bt = khop(ten + ".banh_sau", self.goc, self.GHI_DONG)
        self.bs = khop(ten + ".banh_truoc", self.goc, self.TRUOC)
        self.lai = khop(ten + ".lai", self.goc, (0, self.TRUOC[1] - 0.10, 0.34))
        for b in (self.bt, self.bs):
            P.append(vat(ten + ".bn", "cyl", (0, 0, 0), (.68, .68, .06), rot=(0, math.pi / 2, 0), rgb=(.08, .08, .08), cha=b))
            P.append(vat(ten + ".nan", "cube", (0, 0, 0), (.04, .04, .64), rgb=(.6, .6, .6), cha=b))
            P.append(vat(ten + ".nan2", "cube", (0, 0, 0), (.04, .64, .04), rgb=(.6, .6, .6), cha=b))
        gx, by, bz = 0, self.BB[1], self.BB[2]
        yen = (0, -0.12, 0.80)
        dau = (0, 0.48, 0.92)
        P.append(thanh(ten + ".khung1", (0, self.GHI_DONG[1], self.GHI_DONG[2]), (0, by, bz), 0.05, rgb, self.goc))
        P.append(thanh(ten + ".khung2", (0, by, bz), dau, 0.05, rgb, self.goc))
        P.append(thanh(ten + ".khung3", yen, dau, 0.05, rgb, self.goc))
        P.append(thanh(ten + ".khung4", (0, by, bz), yen, 0.05, rgb, self.goc))
        P.append(thanh(ten + ".khung5", (0, self.GHI_DONG[1], self.GHI_DONG[2]), yen, 0.04, rgb, self.goc))
        P.append(thanh(ten + ".cobanh", dau, (0, self.TRUOC[1], self.TRUOC[2]), 0.04, (.5, .5, .5), self.goc))
        P.append(vat(ten + ".yen", "cube", yen, (.14, .26, .05), rgb=(.1, .1, .1), cha=self.goc))
        P.append(vat(ten + ".ghidong", "cube", (0, 0.48, 0.97), (.56, .04, .04), rgb=(.1, .1, .1), cha=self.goc))
        self.pedal = {}
        for s, sg in (("L", -1), ("R", 1)):
            self.pedal[s] = vat(ten + ".pedal_" + s, "cube", (sg * 0.14, by, bz), (.1, .16, .03), rgb=(.05, .05, .05), cha=self.goc)
            P.append(self.pedal[s])
        self.vis = None
        self.hien(False)

    def hien(self, on):
        if on == self.vis:
            return
        self.vis = on
        for o in self.parts:
            o.hide_render = not on
            o.hide_viewport = not on

    def dat(self, p, h, banh=0.0, quay=0.0):
        self.goc.location = p
        self.goc.rotation_euler = (0, 0, h)
        self.bt.rotation_euler = (banh, 0, 0)
        self.bs.rotation_euler = (banh, 0, 0)
        self.lai.rotation_euler = (0, 0, 0)
        by, bz = self.BB[1], self.BB[2]
        for s, off in (("R", 0.0), ("L", math.pi)):
            a = quay + off
            self.pedal[s].location = ((1 if s == "R" else -1) * 0.14, by + self.LUC * math.cos(a), bz + self.LUC * math.sin(a))

    def ban_dap_the_gioi(self, s, p, h, quay):
        """Vị trí thế giới bàn đạp s."""
        Mg = Matrix.Translation(Vector(p)) @ Matrix.Rotation(h, 4, "Z")
        a = quay + (0.0 if s == "R" else math.pi)
        return Mg @ Vector(((1 if s == "R" else -1) * 0.14, self.BB[1] + self.LUC * math.cos(a), self.BB[2] + self.LUC * math.sin(a) + 0.045))

    def mat_nam_the_gioi(self, s, p, h):
        Mg = Matrix.Translation(Vector(p)) @ Matrix.Rotation(h, 4, "Z")
        return Mg @ Vector(((1 if s == "R" else -1) * 0.28, 0.48, 0.97))
