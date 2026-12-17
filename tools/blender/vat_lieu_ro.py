"""Shader thủ tục cho MÔI TRƯỜNG kiểu Rô: sắc độ biến thiên + bump nhẹ, đổi màu bằng tham số (mã hex).

    import vat_lieu_ro as VL
    o.data.materials.append(VL.gach("#B5573A"));  VL.gan(o, VL.da_lat("#7D8A9E", "#536073"))

Nhân vật KHÔNG dùng module này: nhân vật 100% nhựa mịn Roughness 0,40, không bump (`nhua_nhan_vat`, lookdev_ro.min_nhua).
Cấm ảnh chụp PBR tả thực: mọi vật liệu ở đây là hoa văn thủ tục vẽ kiểu hoạt hình. Toạ độ theo thế giới (Object), không cần UV.
"""
import bpy


def _hx(s):
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def _lin(s, he=1.0):
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) * he for v in _hx(s)) + (1.0,)


class _VL:
    """Bộ dựng node gọn."""

    def __init__(self, ten, rough=0.7, metal=0.0):
        self.m = bpy.data.materials.new(ten)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.nd = self.nt.nodes
        self.b = next(n for n in self.nd if n.type == "BSDF_PRINCIPLED")
        self.b.inputs["Roughness"].default_value = rough
        self.b.inputs["Metallic"].default_value = metal
        tc = self.nd.new("ShaderNodeTexCoord")
        self.pos = tc.outputs["Object"]

    def lien(self, a, b):
        self.nt.links.new(a, b)

    def map(self, ti_le=1.0, stretch=(1, 1, 1), xoay=(0, 0, 0), k=1.0):
        """ti_le: số, hoặc bộ 3 (x, y, z) khi vật bị o.scale không đều (Object coords là khối đơn vị: đưa kích thước thật vào đây)."""
        mp = self.nd.new("ShaderNodeMapping")
        t3 = tuple(ti_le) if isinstance(ti_le, (tuple, list)) else (ti_le,) * 3
        mp.inputs["Scale"].default_value = tuple(a * s * k for a, s in zip(t3, stretch))
        mp.inputs["Rotation"].default_value = xoay
        self.lien(self.pos, mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def nhieu(self, vec, scale, chi_tiet=3.0, nham=0.5):
        n = self.nd.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = chi_tiet
        n.inputs["Roughness"].default_value = nham
        self.lien(vec, n.inputs["Vector"])
        return n.outputs["Fac"]

    def khoang(self, fac, lo, hi):
        mr = self.nd.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
        self.lien(fac, mr.inputs["Value"])
        return mr.outputs["Result"]

    def nhan(self, mau, fac):
        """Nhân màu `mau` (socket hoặc tuple) với hệ số fac (float socket)."""
        mx = self.nd.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        if isinstance(mau, tuple):
            mx.inputs[6].default_value = mau
        else:
            self.lien(mau, mx.inputs[6])
        self.lien(fac, mx.inputs[7])
        return mx.outputs[2]

    def bump(self, cao, manh, dist=0.05):
        if manh <= 0:
            return
        bp = self.nd.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = manh
        bp.inputs["Distance"].default_value = dist
        self.lien(cao, bp.inputs["Height"])
        self.lien(bp.outputs["Normal"], self.b.inputs["Normal"])

    def xong(self, mau):
        if isinstance(mau, tuple):
            self.b.inputs["Base Color"].default_value = mau
        else:
            self.lien(mau, self.b.inputs["Base Color"])
        return self.m


# xoay để hoa văn 2D (gạch, đá lát) nằm trên mặt YZ của vật (tường quay ra +/-X): hoán vị trục (x,y,z) -> (y,z,x)
MAT_YZ = (0.0, -1.5707963, -1.5707963)


def gach(mau="#B5573A", vua="#2A1A16", ti_le=1.0, bump=0.25, rong=0.5, cao=0.2, xoay=(0, 0, 0)):
    """Tường gạch xếp so le: mỗi viên một sắc, vữa lõm, bump nhẹ. Gạch nằm trên mặt XY của vật; tường đứng thì xoay=MAT_YZ (xem dưới)."""
    v = _VL("vl_gach", 0.8)
    vec = v.map(ti_le, xoay=xoay)
    br = v.nd.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = _lin(mau, 1.0)
    br.inputs["Color2"].default_value = _lin(mau, 0.72)
    br.inputs["Mortar"].default_value = _lin(vua)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Mortar Smooth"].default_value = 0.1
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = rong
    br.inputs["Row Height"].default_value = cao
    v.lien(vec, br.inputs["Vector"])
    mau_ra = v.nhan(br.outputs["Color"], v.khoang(v.nhieu(vec, 14), 0.95, 1.04))
    v.bump(br.outputs["Fac"], bump)
    return v.xong(mau_ra)


def da_lat(mau="#7D8A9E", mau2="#536073", ti_le=1.0, bump=0.2, vua="#3A4558", xoay=(0, 0, 0)):
    """Nền đá lát ô: ba bốn sắc độ giữa mau và mau2, khe sâu."""
    v = _VL("vl_da_lat", 0.78)
    vec = v.map(ti_le, xoay=xoay)
    br = v.nd.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = _lin(mau)
    br.inputs["Color2"].default_value = _lin(mau2, 1.25)
    br.inputs["Mortar"].default_value = _lin(vua)
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Mortar Smooth"].default_value = 0.05
    br.inputs["Brick Width"].default_value = 0.5
    br.inputs["Row Height"].default_value = 0.25
    v.lien(vec, br.inputs["Vector"])
    mau_ra = v.nhan(br.outputs["Color"], v.khoang(v.nhieu(vec, 12), 0.95, 1.04))
    v.bump(br.outputs["Fac"], bump)
    return v.xong(mau_ra)


def san_thep_gan(mau="#222E46", gan="#4A5C80", ti_le=1.0, bump=0.5):
    """Sàn thép gân: hai dải chéo giao nhau tạo gân hình thoi nổi, kim loại mờ."""
    v = _VL("vl_thep_gan", 0.4, 0.6)
    ws = []
    for goc in (0.785, -0.785):
        vec = v.map(ti_le, k=6, xoay=(0, 0, goc))
        w = v.nd.new("ShaderNodeTexWave")
        w.wave_type, w.bands_direction = "BANDS", "X"
        w.inputs["Scale"].default_value = 1.0
        w.inputs["Distortion"].default_value = 0.0
        v.lien(vec, w.inputs["Vector"])
        ws.append(w.outputs["Fac"])
    gan_fac = v.nd.new("ShaderNodeMath")
    gan_fac.operation = "MULTIPLY"
    v.lien(ws[0], gan_fac.inputs[0])
    v.lien(ws[1], gan_fac.inputs[1])
    mx = v.nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = _lin(mau)
    mx.inputs[7].default_value = _lin(gan)
    v.lien(gan_fac.outputs[0], mx.inputs[0])
    mau_ra = v.nhan(mx.outputs[2], v.khoang(v.nhieu(v.map(ti_le, k=0.8), 2.0), 0.9, 1.08))
    v.bump(gan_fac.outputs[0], bump, 0.03)
    return v.xong(mau_ra)


def ong_kim_loai(mau="#2D63B8", bump=0.05):
    """Ống/cột kim loại sơn: bóng, vệt dọc rất nhẹ."""
    v = _VL("vl_ong", 0.28, 0.85)
    vec = v.map(1.0, stretch=(1.0, 1.0, 0.15))
    mau_ra = v.nhan(_lin(mau), v.khoang(v.nhieu(vec, 4), 0.92, 1.06))
    v.bump(v.nhieu(vec, 30, 2), bump, 0.01)
    return v.xong(mau_ra)


def van_go(mau="#A8601E", mau2="#7A3F14", ti_le=1.0, bump=0.12):
    """Ván gỗ: dải vân dọc xen hai sắc, nhiễu kéo dài."""
    v = _VL("vl_go", 0.6)
    vec = v.map(ti_le, stretch=(1.0, 0.25, 1.0))
    w = v.nd.new("ShaderNodeTexWave")
    w.wave_type, w.bands_direction = "BANDS", "Y"
    w.inputs["Scale"].default_value = 7.0
    w.inputs["Distortion"].default_value = 4.0
    w.inputs["Detail"].default_value = 2.0
    v.lien(vec, w.inputs["Vector"])
    mx = v.nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = _lin(mau)
    mx.inputs[7].default_value = _lin(mau2)
    v.lien(w.outputs["Fac"], mx.inputs[0])
    mau_ra = v.nhan(mx.outputs[2], v.khoang(v.nhieu(vec, 14, 3, 0.5), 0.9, 1.08))
    v.bump(w.outputs["Fac"], bump, 0.02)
    return v.xong(mau_ra)


def da_cong_trinh(mau="#8A98AC", mau2="#46536A", ti_le=1.0, bump=0.35):
    """Đá khối công trình: mỗi viên một sắc độ riêng (Voronoi, đổi theo viên, không loang mây), khe đá sắc nét và lõm (khoảng
    cách tới cạnh viên), nhiễu hạt rất mịn. Không dùng nhiễu loang lớn (trước đây tạo đốm mây mờ trên mặt đá)."""
    v = _VL("vl_da_ct", 0.88)
    vec = v.map(ti_le, k=1.5)
    cell = v.nd.new("ShaderNodeTexVoronoi")
    cell.feature, cell.distance = "F1", "EUCLIDEAN"
    cell.inputs["Scale"].default_value = 2.0
    v.lien(vec, cell.inputs["Vector"])
    sep = v.nd.new("ShaderNodeSeparateColor")
    v.lien(cell.outputs["Color"], sep.inputs["Color"])
    tone = v.khoang(sep.outputs["Red"], 0.0, 1.0)
    mx = v.nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = _lin(mau2)
    mx.inputs[7].default_value = _lin(mau)
    v.lien(tone, mx.inputs[0])
    edge = v.nd.new("ShaderNodeTexVoronoi")
    edge.feature = "DISTANCE_TO_EDGE"
    edge.inputs["Scale"].default_value = 2.0
    v.lien(vec, edge.inputs["Vector"])
    seam = v.nd.new("ShaderNodeMapRange")                       # khe đá: tối và sắc trong ~0,05 quanh cạnh viên
    seam.inputs["From Min"].default_value, seam.inputs["From Max"].default_value = 0.0, 0.055
    seam.inputs["To Min"].default_value, seam.inputs["To Max"].default_value = 0.45, 1.0
    v.lien(edge.outputs["Distance"], seam.inputs["Value"])
    mau_ra = v.nhan(v.nhan(mx.outputs[2], seam.outputs["Result"]), v.khoang(v.nhieu(vec, 22), 0.97, 1.03))
    v.bump(seam.outputs["Result"], bump, 0.06)
    return v.xong(mau_ra)


def kinh_bong(mau="#1E3A5F", alpha=1.0):
    """Kính cửa sổ / tủ kính phản chiếu: Roughness 0,06, Specular IOR Level 0,85, Coat Weight 1,0; alpha < 1 thì trong suốt."""
    v = _VL("vl_kinh", 0.06)
    for k, val in (("Specular IOR Level", 0.85), ("Coat Weight", 1.0), ("Coat Roughness", 0.04)):
        try:
            v.b.inputs[k].default_value = val
        except KeyError:
            print("kinh_bong: không có ổ", k)
    if alpha < 1.0:
        v.b.inputs["Alpha"].default_value = alpha
        try:
            v.m.surface_render_method = "BLENDED"
        except Exception:
            v.m.blend_method = "BLEND"
    return v.xong(_lin(mau))


def nhua_duong(mau="#434A56", mau2="#343A45", ti_le=1.0, bump=0.14):
    """Mặt đường nhựa tối sạch (tách hẳn vỉa hè đá lát): hai sắc nhựa loang hạt mịn, bump nhẹ, không có vân gạch."""
    v = _VL("vl_nhua_duong", 0.86)
    vec = v.map(ti_le, k=1.0)
    hat = v.nhieu(vec, 18, 4.0, 0.55)
    mx = v.nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = _lin(mau)
    mx.inputs[7].default_value = _lin(mau2)
    v.lien(v.khoang(v.nhieu(vec, 1.6, 2.0, 0.5), 0.0, 1.0), mx.inputs[0])
    mau_ra = v.nhan(mx.outputs[2], v.khoang(hat, 0.94, 1.05))
    v.bump(v.nhieu(vec, 90, 2.0, 0.6), bump, 0.01)
    return v.xong(mau_ra)


def nhua_nhan_vat(mau="#FF4B3E"):
    """Nhựa mịn của nhân vật: Roughness 0,40, KHÔNG bump, KHÔNG nhiễu."""
    v = _VL("vl_nhua_nv", 0.40)
    v.b.inputs["Specular IOR Level"].default_value = 0.35
    return v.xong(_lin(mau))


def gan(o, m, chi_so=0):
    """Gắn vật liệu vào ô vật liệu `chi_so` của vật (tạo ô nếu chưa có)."""
    if len(o.data.materials) <= chi_so:
        o.data.materials.append(m)
    else:
        o.data.materials[chi_so] = m
    return o
