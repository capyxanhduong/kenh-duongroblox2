"""Lớp chi tiết dày cho thế giới Rô: mặt đất có vân nứt và sỏi, tường gạch/ván nổi, ban công cột gỗ, đồ trên mái,
dãy nhà phía sau, cờ giăng ngang phố, đèn đường, cỏ lá. Hình học gộp thành lưới lớn để dựng nhanh."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import goc_pho_ro as pho
import nen
import the_gioi as tg

hx = pho.hx
rnd = random.Random(57)


# ---------------------------------------------------------------- gộp nhiều khối vào một lưới
class Gop:
    def __init__(self):
        self.v, self.f, self.m, self.mau = [], [], [], []

    def hop(self, loc, size, mau, gz=0.0):
        if mau not in self.mau:
            self.mau.append(mau)
        mi = self.mau.index(mau)
        R = Matrix.Rotation(gz, 3, "Z")
        n = len(self.v)
        for z in (-.5, .5):
            for y in (-.5, .5):
                for x in (-.5, .5):
                    self.v.append(Vector(loc) + R @ Vector((x * size[0], y * size[1], z * size[2])))
        for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            self.f.append([n + i for i in f])
            self.m.append(mi)

    def tao(self, ten, cha=None):
        if not self.v:
            return None
        me = bpy.data.meshes.new(ten)
        me.from_pydata(self.v, [], self.f)
        for mau in self.mau:
            me.materials.append(nen.mat(hx(mau), 0.7))
        for p, mi in zip(me.polygons, self.m):
            p.material_index = mi
        o = bpy.data.objects.new(ten, me)
        nen.SC.collection.objects.link(o)
        if cha is not None:
            o.parent = cha
        return o


def _sac(mau, k):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(v * 255 * k))) for v in hx(mau))


# ---------------------------------------------------------------- vật liệu mặt đất vẽ kiểu hoạt hình
def _nen_ve(ten, mau_chinh, mau_dam, mau_sang, nut=0.0, co_hat=True):
    """Ba sắc loang theo hai cỡ nhiễu, thêm đường nứt mảnh. Thuần thủ tục, không dùng ảnh."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    nd, L = nt.nodes, nt.links
    b = nd.get("Principled BSDF")
    pos = nd.new("ShaderNodeNewGeometry").outputs["Position"]

    def lin(s):
        return tuple(v ** 2.2 for v in hx(s)) + (1,)

    def nhieu(scale, lo, hi):
        n = nd.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 5.0
        n.inputs["Roughness"].default_value = 0.65
        L.new(pos, n.inputs["Vector"])
        r = nd.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = lo
        r.inputs["From Max"].default_value = hi
        L.new(n.outputs["Fac"], r.inputs["Value"])
        return r.outputs["Result"]

    def tron(fac, a, bb):
        x = nd.new("ShaderNodeMix")
        x.data_type = "RGBA"
        L.new(fac, x.inputs[0])
        for i, v in ((6, a), (7, bb)):
            if isinstance(v, tuple):
                x.inputs[i].default_value = v
            else:
                L.new(v, x.inputs[i])
        return x.outputs[2]

    c = tron(nhieu(0.35, 0.44, 0.58), lin(mau_chinh), lin(mau_dam))
    c = tron(nhieu(1.4, 0.54, 0.66), c, lin(mau_sang))
    if co_hat:
        c = tron(nhieu(14.0, 0.60, 0.68), c, lin(mau_dam))
        c = tron(nhieu(23.0, 0.64, 0.70), c, lin(mau_sang))
    if nut:
        lech = nd.new("ShaderNodeTexNoise")
        lech.inputs["Scale"].default_value = 2.2
        L.new(pos, lech.inputs["Vector"])
        cong = nd.new("ShaderNodeVectorMath")
        cong.operation = "MULTIPLY_ADD"
        L.new(lech.outputs["Color"], cong.inputs[0])
        cong.inputs[1].default_value = (0.45, 0.45, 0.0)
        L.new(pos, cong.inputs[2])
        v = nd.new("ShaderNodeTexVoronoi")
        v.feature = "DISTANCE_TO_EDGE"
        v.inputs["Scale"].default_value = nut
        L.new(cong.outputs["Vector"], v.inputs["Vector"])
        r = nd.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = 0.006
        r.inputs["From Max"].default_value = 0.022
        r.inputs["To Min"].default_value = 1.0
        r.inputs["To Max"].default_value = 0.0
        L.new(v.outputs["Distance"], r.inputs["Value"])
        mat_na = nd.new("ShaderNodeMath")
        mat_na.operation = "MULTIPLY"
        L.new(r.outputs["Result"], mat_na.inputs[0])
        L.new(nhieu(0.5, 0.50, 0.60), mat_na.inputs[1])     # chỉ nứt từng mảng
        c = tron(mat_na.outputs[0], c, lin(_sac(mau_dam, 0.62)))
    L.new(c, b.inputs["Base Color"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.03
    L.new(nhieu(9.0, 0.3, 0.7), bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.82
    return m


def _gan(o, m):
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = m


def mat_dat():
    duong = _nen_ve("nhua_ve", "#8A7F76", "#6F665F", "#A3968A", nut=0.85)
    hem = _nen_ve("hem_ve", "#C99A62", "#A87B47", "#E0B47C", nut=1.1)
    co = _nen_ve("co_ve", "#6CB83C", "#4E9A28", "#92D152")
    san = _nen_ve("san_ve", "#D6BE92", "#B99E71", "#E8D5AE", nut=0.7)
    for o in list(bpy.data.objects):
        n = o.name
        if not o.material_slots:
            continue
        if n.startswith(("phoS", "duongL")) and "v" not in n[4:]:
            _gan(o, duong)
        elif n.startswith(("ngoH", "ngoN")):
            _gan(o, hem)
        elif n == "dat":
            _gan(o, co)
        elif n.startswith("san_ts"):
            _gan(o, san)


# ---------------------------------------------------------------- sỏi, lá, cụm cỏ
def rai_vat(chua):
    g = Gop()

    def mot(x, y, z0):
        k = rnd.random()
        if k < 0.5:                                   # sỏi
            s = rnd.uniform(0.05, 0.13)
            g.hop((x, y, z0 + s * 0.2), (s, s * rnd.uniform(.6, 1.2), s * 0.45), rnd.choice(["#B9AC9C", "#8F8478", "#D3C7B2"]), rnd.uniform(0, 3))
        elif k < 0.75:                                # lá rụng
            g.hop((x, y, z0 + 0.008), (0.17, 0.09, 0.012), rnd.choice(["#E8A12E", "#C9692E", "#9CC62E", "#F2C23A"]), rnd.uniform(0, 3))
        else:                                         # mảnh vá, vệt đất
            s = rnd.uniform(0.03, 0.07)
            g.hop((x, y, z0 + s * 0.2), (s, s, s * 0.45), rnd.choice(["#7A6F66", "#9B8D80"]), rnd.uniform(0, 3))

    for pts, rong, mat_do in ((tg.S_PTS, tg.S_W, 6), (tg.L_PTS, tg.L_W, 4)):
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            for _ in range(int(L * mat_do)):
                u = rnd.random()
                lech = rnd.choice([-1, 1]) * (rong / 2) * (1 - rnd.random() ** 2.2)    # dồn về lề
                nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
                mot(a[0] + (b[0] - a[0]) * u + nx * lech, a[1] + (b[1] - a[1]) * u + ny * lech, 0.062)
    for x0 in (30.0, -8.0):
        for _ in range(160):
            mot(x0 + rnd.uniform(-1.4, 1.4), rnd.uniform(-29, -3), 0.062)
    for _ in range(220):
        mot(rnd.uniform(-43.5, -16.5), rnd.uniform(-16.5, -3.0), 0.05)
    g.tao("soi_la")
    c = Gop()
    n = 0
    while n < 1500:                                   # cụm cỏ sát vỉa hè và chân tường
        x, y = rnd.uniform(-75, 75), rnd.uniform(-45, 55)
        dS, dL = tg.khoang_cach_duong(tg.S_PTS, x, y), tg.khoang_cach_duong(tg.L_PTS, x, y)
        if (dS < tg.S_W / 2 + 3.0 or dL < tg.L_W / 2 + 0.4 or (dS > tg.S_W / 2 + 12 and dL > 9)
                or any(tg.trong_rect(r, x, y, 0.3) for r in (tg.ALLEY_H, tg.ALLEY_N, tg.HQ_RECT, tg.FIELD)) or chua(x, y, 0.8)):
            continue
        n += 1
        for k in range(5):
            h = rnd.uniform(0.12, 0.34)
            c.hop((x + rnd.uniform(-.2, .2), y + rnd.uniform(-.2, .2), h / 2), (0.05, 0.05, h), rnd.choice(["#4E9A28", "#7FC93F", "#A5DB55"]), rnd.uniform(0, 3))
    c.tao("cum_co")


# ---------------------------------------------------------------- tường gạch, ván; ban công cột; đồ trên mái
GACH = [("#C4622C", ["#A94C1C", "#D9793A", "#B95522"]), ("#E3A93A", ["#C98F26", "#F2C04E", "#D9A030"]), ("#B8574A", ["#9C4438", "#CC6B5C", "#A94C40"])]
VAN = [("#B97A43", ["#A86A36", "#C4874E", "#9C5F2E"]), ("#5E9E94", ["#4F8C82", "#6FAFA5", "#468078"]), ("#C9A15E", ["#B58E4D", "#DAB470", "#A88140"])]


def _tuong(i, rong, cao, nua, f):
    g = Gop()
    if i % 3 == 2:                                    # vữa: gờ ngang và viên đá góc
        for z in (1.05, cao - 0.45):
            g.hop((nua + 0.025, 0, z), (0.05, rong - 0.1, 0.09), "#F4EFE4")
        z = 0.7
        while z < cao - 0.3:
            for dy in (-rong / 2 + 0.28, rong / 2 - 0.28):
                g.hop((nua + 0.03, dy, z), (0.06, 0.38 if int(z * 3) % 2 else 0.26, 0.24), "#E6D8B8")
            z += 0.34
    elif i % 3 == 0:
        mau = GACH[(i // 3) % 3][1]
        z, hang = 0.68, 0
        while z < cao - 0.15:
            y = -rong / 2 + 0.24 + (0.19 if hang % 2 else 0.0)
            while y < rong / 2 - 0.2:
                g.hop((nua + 0.012 + (0.010 if rnd.random() < 0.15 else 0), y, z), (0.024, 0.34, 0.145), rnd.choice(mau))
                y += 0.38
            z += 0.18
            hang += 1
    else:
        mau = VAN[(i // 3) % 3][1]
        z, k = 0.70, 0
        while z < cao - 0.15:
            g.hop((nua + 0.018, 0, z), (0.036, rong - 0.12, 0.215), mau[k % 3])
            for _ in range(3):                         # đầu đinh và mối nối
                g.hop((nua + 0.039, rnd.uniform(-rong / 2 + .2, rong / 2 - .2), z), (0.008, 0.025, 0.16), _sac(mau[k % 3], 0.65))
            z += 0.245
            k += 1
    g.tao("tuong_ct", f)


def nha_day(i, ten, cx, cy, w, d, h, co_lau):
    """Chi tiết dày cho một căn: chất liệu tường theo căn, ban công cột gỗ mặt tiền, đồ trên mái."""
    than = bpy.data.objects.get(ten + ".than")
    nen_mau = None
    if i % 3 == 0:
        nen_mau = GACH[(i // 3) % 3][0]
    elif i % 3 == 1:
        nen_mau = VAN[(i // 3) % 3][0]
    if than and nen_mau:
        _gan(than, nen.mat(hx(nen_mau), 0.7))
    goc = nen.khop("ct_" + ten, None, (cx, cy, 0))
    hem = ten[0] in "hn" and len(ten) == 3
    huong = 0.0 if ten.startswith(("hT", "nT")) else math.pi if ten.startswith(("hP", "nP")) else (-math.pi / 2 if cy > tg.S_y(cx) else math.pi / 2)
    for k in range(4):
        a = k * math.pi / 2
        doc = abs(math.cos(a)) > 0.5
        nua, rong = (w if doc else d) / 2, (d if doc else w)
        la_truoc = abs(math.remainder(a - huong, 2 * math.pi)) < 0.1
        f = nen.khop("ct_%s_%d" % (ten, k), goc)
        f.rotation_euler = (0, 0, a)
        _tuong(i, rong, h, nua, f)
        g = Gop()
        if la_truoc and not hem:
            go = ["#8A5530", "#F4EFE4", "#6B4A30"][i % 3]
            if co_lau:                                 # ban công chạy suốt mặt tiền, cột chống xuống đất
                z = h + 0.06
                g.hop((nua + 0.55, 0, z), (1.15, rong + 0.1, 0.14), "#C98A45")
                for dy in (-rong / 2 + 0.12, 0.0 if rong > 6 else rong / 2 - 0.12, rong / 2 - 0.12):
                    g.hop((nua + 1.02, dy, z / 2), (0.15, 0.15, z), go)
                    g.hop((nua + 1.02, dy, z - 0.28), (0.26, 0.26, 0.10), go)
                y = -rong / 2 + 0.1
                while y <= rong / 2 - 0.08:
                    g.hop((nua + 1.06, y, z + 0.45), (0.07, 0.07, 0.75), go)
                    y += 0.23
                g.hop((nua + 1.06, 0, z + 0.86), (0.13, rong, 0.11), go)
                for dy in (-rong * 0.30, rong * 0.28):  # chậu hoa trên ban công
                    g.hop((nua + 0.85, dy, z + 0.22), (0.30, 0.55, 0.24), "#C9603A")
                    for j in range(5):
                        g.hop((nua + 0.85 + rnd.uniform(-.1, .1), dy + rnd.uniform(-.22, .22), z + 0.42), (0.14, 0.14, 0.14),
                              rnd.choice(["#3FA62E", "#57BF35", "#F2557A", "#F7D32B"]))
            for dy in (-rong * 0.44,):                 # biển treo vuông góc
                g.hop((nua + 0.42, dy, 2.35), (0.62, 0.08, 0.05), "#3A4048")
                g.hop((nua + 0.55, dy, 2.02), (0.48, 0.09, 0.55), ["#C42F1E", "#1F5FA8", "#F2B52E"][i % 3])
                g.hop((nua + 0.55, dy, 2.02), (0.34, 0.11, 0.38), "#FBF6EA")
        elif not la_truoc:
            if k % 2 == 0:                             # cục nóng máy lạnh và ống nước
                g.hop((nua + 0.20, rong * 0.36, 2.75), (0.34, 0.75, 0.48), "#E7E9EC")
                g.hop((nua + 0.38, rong * 0.36, 2.75), (0.03, 0.40, 0.34), "#8A929D")
            g.hop((nua + 0.07, -rong * 0.42, h / 2), (0.09, 0.09, h), "#7B828D")
        g.tao("bc_" + ten, f)
    mai = bpy.data.objects.get(ten + ".mai")
    if co_lau and mai and i % 2:                       # nhà mái bằng: bồn nước inox và ăng-ten
        top = h + 2.7
        mai.hide_render = mai.hide_viewport = True
        g = Gop()
        g.hop((0, 0, top + 0.07), (w - 0.1, d - 0.1, 0.16), "#B9B2A4")
        for sx, sy, sw, sd in ((1, 0, .16, d - .1), (-1, 0, .16, d - .1), (0, 1, w - .1, .16), (0, -1, w - .1, .16)):
            g.hop((sx * (w / 2 - 0.22), sy * (d / 2 - 0.22), top + 0.38), (sw, sd, 0.50), "#F4EFE4")
        for dx in (-0.45, 0.45):
            for dy in (-0.45, 0.45):
                g.hop((dx + w * 0.15, dy, top + 0.55), (0.10, 0.10, 0.80), "#4A4F57")
        g.hop((-w * 0.25, -d * 0.2, top + 1.2), (0.06, 0.06, 2.0), "#4A4F57")
        for z, dai in ((1.9, 0.9), (1.6, 0.7), (1.3, 0.5)):
            g.hop((-w * 0.25, -d * 0.2, top + z), (dai, 0.05, 0.05), "#4A4F57")
        g.tao("mai_ct", goc)
        nen.vat("bon", "cyl", (cx + w * 0.15, cy, top + 1.55), (1.25, 1.25, 1.2), rgb=hx("#D5DEE6"), rough=0.3)
        nen.vat("bon_nap", "cone", (cx + w * 0.15, cy, top + 2.35), (1.30, 1.30, 0.40), rgb=hx("#BBC6CF"), rough=0.3)


# ---------------------------------------------------------------- dãy nhà phía sau, cờ giăng, đèn đường
SAU = ["#F2B52E", "#E87A8C", "#5BB4E8", "#F0E0BE", "#8FBF4A", "#F2961B", "#B58BD6", "#35A79C", "#D96A4A"]


def day_sau(chua):
    """Hàng nhà cao phía sau phố chính để đường chân trời dày đặc."""
    n = 0
    for sg in (-1, 1):
        x = -66.0
        while x < 78:
            w = rnd.uniform(4.2, 6.8)
            y = tg.S_y(x) + sg * rnd.uniform(19.0, 23.0)
            if not (chua(x, y, 3.0 + w / 2) or tg.khoang_cach_duong(tg.L_PTS, x, y) < 7
                    or any(tg.trong_rect(r, x, y, 5.0) for r in (tg.HQ_RECT, tg.ALLEY_H, tg.ALLEY_N, tg.FIELD, (-100, -75, -80, -45)))):
                h = rnd.uniform(6.0, 11.0)
                mau = SAU[n % len(SAU)]
                g = Gop()
                g.hop((x, y, h / 2), (w, 5.0, h), mau)
                g.hop((x, y, h + 0.15), (w + 0.4, 5.4, 0.30), "#F4EFE4")
                mai = ["#B8432D", "#6B5A52", "#2F6E8C"][n % 3]
                for k in range(4):
                    g.hop((x, y, h + 0.45 + k * 0.30), (w - 0.2 - k * 0.9, 5.0 - k * 1.2, 0.30), mai)
                mat_y = y - sg * 2.52
                z = 1.5
                while z < h - 0.8:
                    for j in range(int(w // 1.45)):
                        xx = x - w / 2 + 0.9 + j * 1.45
                        g.hop((xx, mat_y, z), (0.95, 0.10, 1.15), "#F4EFE4")
                        g.hop((xx, mat_y - sg * 0.05, z), (0.72, 0.06, 0.92), "#3F8FC4")
                    g.hop((x, mat_y, z + 0.95), (w + 0.1, 0.16, 0.12), "#F4EFE4")
                    z += 2.1
                g.tao("nha_sau")
                n += 1
            x += w + rnd.uniform(0.2, 1.4)


def co_giang(chua):
    g = Gop()
    mau = ["#E8412F", "#F7D32B", "#1F8FD0", "#3C9E5A", "#FBF6EA", "#E87A8C"]
    for x in (-52, -42, -9, 7, 22, 42, 52, 64):      # chừa đoạn máy cẩu hạ xuống ở C01
        yc = tg.S_y(x)
        nua = tg.S_W / 2 + 1.0
        if chua(x, yc, 2.0) and chua(x, yc + 2, 2.0):
            continue
        a, b = (x, yc - nua, 5.4), (x + 0.6, yc + nua, 5.4)
        pho.day_dien(a, b, 0.55, 10)
        for ben in (a, b):
            pho.khoi((ben[0], ben[1], 2.75), (0.13, 0.13, 5.5), "#6B4A30")
        for k in range(15):
            u = (k + 0.5) / 15
            p = Vector(a).lerp(Vector(b), u)
            z = p.z - 0.55 * 4 * u * (1 - u) - 0.22
            for j, rong in enumerate((0.34, 0.22, 0.11)):
                g.hop((p.x, p.y, z - j * 0.11), (0.03, rong, 0.12), mau[k % len(mau)])
    g.tao("co_giang")


def den_duong(chua):
    for pts, rong in ((tg.S_PTS, tg.S_W), (tg.L_PTS, tg.L_W)):
        du = 0.0
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            while du < L:
                u = du / L
                nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
                x = a[0] + (b[0] - a[0]) * u - nx * (rong / 2 + 0.75)
                y = a[1] + (b[1] - a[1]) * u - ny * (rong / 2 + 0.75)
                du += 11.0
                if chua(x, y, 1.6) or any(tg.trong_rect(r, x, y, 0.5) for r in (tg.ALLEY_H, tg.ALLEY_N, tg.HQ_RECT, tg.FIELD)):
                    continue
                pho.khoi((x, y, 0.22), (0.34, 0.34, 0.40), "#2F3A45")
                pho.khoi((x, y, 1.75), (0.13, 0.13, 3.3), "#2F3A45", kind="cyl")
                pho.khoi((x, y, 3.45), (0.46, 0.46, 0.10), "#2F3A45")
                pho.khoi((x, y, 3.72), (0.34, 0.34, 0.44), "#FFE9A0", emit=0.7)
                pho.khoi((x, y, 4.00), (0.52, 0.52, 0.12), "#2F3A45")
                pho.bo_tron((x, y, 2.75), (0.55, 0.55, 0.42), "#3FA62E", 0.16)
                for k in range(5):
                    pho.bo_tron((x + 0.26 * math.cos(k * 1.26), y + 0.26 * math.sin(k * 1.26), 2.90), (0.17, 0.17, 0.15),
                                ["#F2557A", "#F7D32B"][k % 2], 0.05)
            du -= L


def ven_ho(chua):
    """Nhà nghỉ, quán nước, dù che và cây dọc bờ hồ phía bắc đường ven hồ."""
    n = 0
    x = -4.0
    while x < 82:
        y = tg.L_y(x) + rnd.uniform(11.0, 15.0)
        w = rnd.uniform(3.6, 5.2)
        if not chua(x, y, 2.5 + w / 2):
            h = rnd.uniform(2.8, 4.6)
            g = Gop()
            g.hop((x, y, h / 2), (w, 4.0, h), SAU[(n + 3) % len(SAU)])
            mai = ["#C2432D", "#2F6E8C", "#8A3A2A"][n % 3]
            for k in range(5):
                g.hop((x, y, h + 0.12 + k * 0.28), (w + 0.7 - k * 0.2, 4.7 - k * 0.95, 0.28), mai)
            my = y - 2.03
            g.hop((x - w * 0.22, my, 1.0), (0.95, 0.10, 1.95), "#6B3F24")
            for dx in (w * 0.12, w * 0.34):
                g.hop((x + dx, my, 1.55), (0.80, 0.10, 0.90), "#F4EFE4")
                g.hop((x + dx, my - 0.05, 1.55), (0.60, 0.06, 0.70), "#3F8FC4")
            for k in range(int(w / 0.4)):
                g.hop((x - w / 2 + 0.2 + k * 0.4, my - 0.45, 2.35), (0.40, 0.90, 0.08), "#E8412F" if k % 2 else "#FBF6EA")
            g.tao("quan_ho")
            n += 1
        yd = tg.L_y(x + 3.4) + rnd.uniform(5.5, 8.0)
        if not chua(x + 3.4, yd, 2.0):
            if n % 2:
                pho.sap_trai_cay(x + 3.4, yd)
            else:
                pho.cay(x + 3.4, yd, rnd.uniform(0.8, 1.15))
        x += w + rnd.uniform(2.6, 4.2)


def bai_hoang():
    """Bãi đất hoang cuối phim: đá, gốc cây cụt, bụi cỏ khô, hàng rào gãy; chừa chỗ Dương đứng."""
    g = Gop()
    r = random.Random(91)
    n = 0
    while n < 240:
        x, y = r.uniform(-47, -13), r.uniform(37.6, 65)
        if math.hypot(x + 30, y - 39) < 2.6 or (-37.5 < x < -31.5 and 38 < y < 44) or (abs(x + 30) < 1.3 and y < 44):
            continue
        n += 1
        k = r.random()
        if k < 0.45:                                   # bụi cỏ khô
            for _ in range(7):
                h = r.uniform(0.3, 0.85)
                g.hop((x + r.uniform(-.25, .25), y + r.uniform(-.25, .25), h / 2), (0.04, 0.04, h), r.choice(["#C9A94E", "#A88A3A", "#8F9A3C"]), r.uniform(0, 3))
        elif k < 0.75:                                 # đá tảng
            for _ in range(r.randint(1, 3)):
                s = r.uniform(0.18, 0.60)
                g.hop((x + r.uniform(-.4, .4), y + r.uniform(-.4, .4), s * 0.3), (s, s * r.uniform(.7, 1.3), s * 0.65), r.choice(["#9A958C", "#7F7A72", "#B5AFA3"]), r.uniform(0, 3))
        elif k < 0.85:                                 # gốc cây cụt
            g.hop((x, y, 0.22), (0.42, 0.42, 0.44), "#6B4A30", r.uniform(0, 3))
            g.hop((x, y, 0.46), (0.34, 0.34, 0.04), "#B58A55", r.uniform(0, 3))
        else:                                          # hoa dại
            for _ in range(4):
                dx, dy = r.uniform(-.3, .3), r.uniform(-.3, .3)
                g.hop((x + dx, y + dy, 0.28), (0.03, 0.03, 0.56), "#5E8A2E")
                g.hop((x + dx, y + dy, 0.58), (0.12, 0.12, 0.08), r.choice(["#E8D24A", "#D9D4F0"]))
    for i in range(14):                                # hàng rào gãy phía xa
        x = -44 + i * 2.2
        if r.random() < 0.7:
            g.hop((x, 58.0 + r.uniform(-.3, .3), 0.45), (0.16, 0.16, r.uniform(0.5, 1.0)), "#7A5632", r.uniform(-.3, .3))
        if r.random() < 0.5:
            g.hop((x + 1.1, 58.0, r.uniform(0.35, 0.75)), (2.0, 0.08, 0.12), "#8A6238", r.uniform(-.12, .12))
    g.tao("bai_hoang")


def nha_go_cu():
    """Nhà gỗ cũ ở cuối hẻm: ván ghép, khung cửa, cửa sổ, bậc thềm. Mỗi mảnh vào tg.NHA_CU nên cùng tan biến ở C06."""
    ox, oy = 30.0, -34.0
    r = random.Random(6)

    def them_(loc, size, mau):
        o = nen.vat("nc_ct", "cube", loc, size, rgb=hx(mau), rough=0.8, ntap="nha_cu")
        tg.NHA_CU.append((o, r.random()))

    y = oy + 3.04
    z, k = 0.45, 0
    while z < 3.25:
        for x0, x1 in ((-3.95, -3.05), (-1.75, -0.85), (0.85, 1.75), (3.05, 3.95)):
            them_((ox + (x0 + x1) / 2, y, z), (x1 - x0, 0.05, 0.22), ["#8A5A32", "#9C6A3C", "#774A28"][k % 3])
        if z > 2.5:
            for x0 in (-2.4, 0.0, 2.4):
                them_((ox + x0, y, z), (1.3, 0.05, 0.22), ["#9C6A3C", "#774A28", "#8A5A32"][k % 3])
        z += 0.255
        k += 1
    for x in (-0.80, 0.80):
        them_((ox + x, y + 0.08, 1.25), (0.16, 0.12, 2.45), "#E6C58A")
    them_((ox, y + 0.08, 2.50), (1.85, 0.14, 0.18), "#E6C58A")
    for i in range(5):
        them_((ox - 0.52 + i * 0.26, y + 0.09, 1.22), (0.235, 0.06, 2.25), "#5A3720" if i % 2 else "#6B4228")
    them_((ox + 0.42, y + 0.15, 1.15), (0.11, 0.08, 0.11), "#F2C23A")
    for sx in (-2.4, 2.4):
        for dz in (-0.55, 0.55):
            them_((ox + sx, y + 0.10, 1.8 + dz), (1.32, 0.14, 0.13), "#E6C58A")
        for dx in (-0.60, 0.0, 0.60):
            them_((ox + sx + dx, y + 0.11, 1.8), (0.10, 0.10, 1.0), "#E6C58A")
        them_((ox + sx, y + 0.20, 1.12), (1.45, 0.32, 0.20), "#C9603A")
        for i in range(6):
            them_((ox + sx - 0.55 + i * 0.22, y + 0.20, 1.33), (0.18, 0.18, 0.18), ["#3FA62E", "#F2557A", "#57BF35"][i % 3])
    for i, w in enumerate((2.6, 2.0)):
        them_((ox, y + 0.45 - i * 0.18, 0.09 + i * 0.16), (w, 0.55 - i * 0.2, 0.16), "#B9B2A4")
    for i in range(24):                                # mái hiên ngói
        them_((ox - 3.9 + i * 0.34, y + 0.28, 3.30), (0.30, 0.65, 0.12), "#C2432D" if i % 2 else "#A93826")


def them(chua):
    mat_dat()
    bai_hoang()
    nha_go_cu()
    ven_ho(chua)
    for i, (ten, cx, cy, w, d, h) in enumerate(tg.NHA_DS):
        if ten != "ts":
            nha_day(i, ten, cx, cy, w, d, h, ten.startswith("p") and i % 4 != 3)
    day_sau(chua)
    co_giang(chua)
    den_duong(chua)
    rai_vat(chua)
