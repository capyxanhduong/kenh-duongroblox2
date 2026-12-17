"""6 preset ánh sáng chuẩn kiểu Rô, lấy nguyên thông số đã đạt ở bài đối chiếu 1:1 (hieu-chuan-1-1).

    import anh_sang_ro as AS
    kq = AS.ap_dung("DEM_XANH", cuong_do=1.0, goc_nang=(35, 40), tam=(0, 0, 0))   # đèn đặt theo toạ độ cảnh mẫu, dời bởi `tam`
    AS.cau_hinh_render((540, 960), 16)                                           # EEVEE, AO không làm tối trời, bloom nhẹ

Cố định mọi preset: use_dof = False (hậu cảnh nét sạch), bầu trời hiện đúng màu hex với tia máy (tia chiếu sáng dùng độ sáng riêng),
không có khối cầu quầng quanh nguồn sáng. Preset tối có sẵn đèn Face Fill dịu để mặt Dương luôn đọc được.
Chỉnh nhanh: `cuong_do` (nhân mọi đèn), `troi_cuong` (nhân độ sáng chiếu sáng của bầu trời), `goc_nang` (hướng ngang độ, độ cao độ).
"""
import math

import bpy
from mathutils import Vector

# (tên): troi=(đỉnh, chân trời, độ sáng chiếu sáng, độ sáng nhìn trực tiếp), nang=[(hướng chiếu, màu, W/cường độ, góc, đổ bóng)],
# diem=[(vị trí, màu, W, bán kính)], vung=[(vị trí, hướng, màu, W, rộng, cao)], face=(vị trí, hướng, màu, W, rộng, cao) hoặc None
PRESET = {
    "NGAY_SANG": dict(      # M1, M2, M8: phố/sân ban ngày, trời xanh mây trắng, bóng đổ chéo rõ, bóng giữ xanh
        troi=("#2F86E0", "#BDE3F8", 0.45, 1.0),        # trời nhìn trực tiếp vẫn xanh sáng; chiếu sáng môi trường thấp để nắng tạo bóng đổ sắc
        nang=[((0.55, 0.50, -0.66), "#FFF1D8", 4.5, 2.5, True), ((-0.5, -0.4, -0.5), "#CFE2FF", 0.25, 20, False)],
        diem=[], vung=[], face=None, exposure=2.5),    # exposure 2.5 bù ambient thấp: ảnh Set 1 PASS kiem_chuan_ro (Lum ~136)
    "DEM_XANH": dict(       # M7, M10: đêm xanh sâu, trăng xanh tím, ánh ấm từ nhà/đèn đường
        troi=("#050B26", "#14246A", 0.7, 1.0),
        nang=[((0.3, 0.5, -0.5), "#9FB4FF", 2.4, 3.0, True)],
        diem=[((0.0, -4.0, 6.0), "#FFD088", 500, 1.0)], vung=[],
        rim=((2.4, 3.6, 2.8), (-0.45, -1.0, -0.35), "#8FB0FF", 90, 1.5, 2.5),
        face=((0.0, -2.5, 2.2), (0.0, 1.0, -0.3), "#BFD0FF", 60, 2.0, 2.0), exposure=0.0),
    "HAM_LANH": dict(       # M3: hành lang ống xanh lạnh, đèn trắng xanh từ trên cao
        troi=("#0C2458", "#1A4690", 0.55, 0.9),
        nang=[],
        diem=[((0.0, 14.0, 3.5), "#8AB6FF", 900, 0.6), ((0.0, 0.0, 3.0), "#B8D4FF", 450, 0.8)],
        vung=[((0.0, 6.0, 9.0), (0, 0, -1), "#A8CBFF", 5200, 6.0, 14.0), ((0.0, 20.0, 8.0), (0, 0, -1), "#A8CBFF", 3200, 6.0, 8.0)],
        rim=((-2.2, 3.0, 2.8), (0.4, -1.0, -0.3), "#9CC4FF", 120, 1.5, 2.5),
        face=((0.0, -3.0, 2.4), (0.0, 1.0, -0.2), "#C8DCFF", 70, 2.5, 2.5), exposure=0.1),
    "BAO_DONG_DO": dict(    # M4: cao trào đèn đỏ cam, nền đen đỏ, da và tóc Dương vẫn tách khỏi nền
        troi=("#120406", "#1C0608", 0.12, 0.2),
        nang=[],
        diem=[((-1.3, -0.9, 0.7), "#FF5A1E", 210, 0.3), ((0.9, 0.3, 0.15), "#FF3A12", 110, 0.4), ((0.3, 1.6, 2.2), "#FFA050", 180, 0.3)],
        vung=[], rim=((1.8, 2.6, 2.6), (-0.4, -1.0, -0.3), "#FF7A3A", 70, 1.2, 2.0),
        face=((0.0, -1.8, 2.0), (0.0, 1.0, -0.4), "#FFC8A0", 45, 1.5, 1.5), exposure=0.1),
    "TRONG_NHA_AM": dict(   # M6: trong nhà/hầm tường gạch, đèn tường cam ấm, hắt lạnh nhẹ
        troi=("#10162A", "#1C2440", 0.35, 0.35),
        nang=[],
        diem=[((-1.6, 0.9, 2.0), "#FF9A3C", 260, 0.3), ((1.2, -1.0, 1.4), "#FFB070", 60, 0.5)],
        vung=[((0.5, -1.5, 3.5), (0, 0.5, -1), "#7F98E0", 70, 3.0, 3.0)],
        rim=((-2.0, 2.6, 2.6), (0.4, -1.0, -0.3), "#FFB070", 50, 1.2, 2.0),
        face=((0.0, -2.2, 1.8), (0.0, 1.0, -0.2), "#FFD2A8", 40, 1.5, 1.5), exposure=0.1),
    # CHƯA đối chiếu với ảnh mẫu (chưa có khung bình minh được duyệt): giá trị ước lượng, duyệt rồi mới khoá
    "BINH_MINH": dict(
        troi=("#3550A8", "#F8B882", 0.8, 1.1), giua="#E08FA3", cao=0.85,         # 3 điểm màu, chuyển mượt
        rim=((2.6, 4.0, 3.0), (-0.5, -1.0, -0.35), "#FFC9A0", 160, 1.6, 2.6),
        nang=[((0.7, 0.3, -0.22), "#FFC27A", 3.5, 3.0, True), ((-0.5, -0.4, -0.5), "#BFD0FF", 0.6, 20, False)],
        diem=[], vung=[], face=None, exposure=0.0),
}


def _hx(s):
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def _lin(c):
    return tuple(v ** 2.2 for v in c)


def troi(sc, tren, chan, chieu, cam, cao=0.45, giua=None):
    """Bầu trời chuyển màu theo độ cao; `chieu` = độ sáng khi chiếu sáng, `cam` = độ sáng khi máy nhìn trực tiếp.
    giua (tuỳ chọn): màu thứ ba ở giữa dải; có `giua` thì dùng ColorRamp EASE + MapRange SMOOTHERSTEP (không còn vệt vòng cung gắt)."""
    w = bpy.data.worlds.new("troi_ro")
    w.use_nodes = True
    sc.world = w
    nt, nd = w.node_tree, w.node_tree.nodes
    bg = nd.get("Background")
    tc, sep = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeSeparateXYZ")
    mr, mx = nd.new("ShaderNodeMapRange"), nd.new("ShaderNodeMix")
    mr.inputs["From Max"].default_value = cao
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    if giua:
        mr.interpolation_type = "SMOOTHERSTEP"
        cr = nd.new("ShaderNodeValToRGB")
        cr.color_ramp.interpolation = "EASE"
        e = cr.color_ramp.elements
        e[0].position, e[0].color = 0.0, _lin(_hx(chan)) + (1,)
        e[1].position, e[1].color = 1.0, _lin(_hx(tren)) + (1,)
        m = e.new(0.38)
        m.color = _lin(_hx(giua)) + (1,)
        nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
        mx = None
    else:
        mx.data_type = "RGBA"
        nt.links.new(mr.outputs["Result"], mx.inputs[0])
        mx.inputs[6].default_value = _lin(_hx(chan)) + (1,)
        mx.inputs[7].default_value = _lin(_hx(tren)) + (1,)
        nt.links.new(mx.outputs[2], bg.inputs["Color"])
    lp, ma = nd.new("ShaderNodeLightPath"), nd.new("ShaderNodeMath")
    ma.operation = "MULTIPLY_ADD"
    nt.links.new(lp.outputs["Is Camera Ray"], ma.inputs[0])
    ma.inputs[1].default_value = cam - chieu
    ma.inputs[2].default_value = chieu
    nt.links.new(ma.outputs[0], bg.inputs[1])
    return ma


def _den(sc, kieu, ten, mau, nang_luong, bong=True):
    L = bpy.data.lights.new(ten, kieu)
    L.color, L.energy, L.use_shadow = _hx(mau), nang_luong, bong
    o = bpy.data.objects.new(ten, L)
    sc.collection.objects.link(o)
    return L, o


def _huong(h):
    return Vector(h).normalized().to_track_quat("-Z", "Y").to_euler()


def ap_dung(ten, cuong_do=1.0, goc_nang=None, troi_cuong=1.0, tam=(0.0, 0.0, 0.0), scene=None):
    """Dựng trời + đèn của preset `ten` vào scene. Trả về dict các đèn để chỉnh tiếp.
    goc_nang=(hướng ngang độ, độ cao độ) đổi hướng nắng chính (đèn nang đầu tiên); tam dời mọi đèn điểm/vùng."""
    if ten not in PRESET:
        raise KeyError("preset %r không có; có: %s" % (ten, ", ".join(PRESET)))
    sc = scene or bpy.context.scene
    p = PRESET[ten]
    t0, t1, ch, cm = p["troi"]
    troi(sc, t0, t1, ch * troi_cuong, cm * troi_cuong, cao=p.get("cao", 0.45), giua=p.get("giua"))
    tam = Vector(tam)
    kq = {"nang": [], "diem": [], "vung": [], "face": None, "rim": None}
    for i, (h, mau, w, goc, bong) in enumerate(p["nang"]):
        if i == 0 and goc_nang is not None:
            az, el = math.radians(goc_nang[0]), math.radians(goc_nang[1])
            h = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el))
        L, o = _den(sc, "SUN", "nang_%d" % i, mau, w * cuong_do, bong)
        L.angle = math.radians(goc)
        o.rotation_euler = _huong(h)
        kq["nang"].append(L)
    for k, (vt, mau, w, r) in enumerate(p["diem"]):
        L, o = _den(sc, "POINT", "diem_%d" % k, mau, w * cuong_do)
        L.shadow_soft_size = r
        o.location = Vector(vt) + tam
        kq["diem"].append(L)
    for k, (vt, h, mau, w, rong, cao) in enumerate(p["vung"]):
        L, o = _den(sc, "AREA", "vung_%d" % k, mau, w * cuong_do)
        L.shape, L.size, L.size_y = "RECTANGLE", rong, cao
        o.location = Vector(vt) + tam
        o.rotation_euler = _huong(h)
        kq["vung"].append(L)
    if p["face"]:                                  # Face Fill dịu: mặt nhân vật luôn đọc được trong cảnh tối
        vt, h, mau, w, rong, cao = p["face"]
        L, o = _den(sc, "AREA", "face_fill", mau, w * cuong_do, False)
        L.shape, L.size, L.size_y = "RECTANGLE", rong, cao
        o.location = Vector(vt) + tam
        o.rotation_euler = _huong(h)
        kq["face"] = L
    if p.get("rim"):                               # Rim Light dịu tách viền nhân vật khỏi nền (preset tối và preset chính)
        vt, h, mau, w, rong, cao = p["rim"]
        L, o = _den(sc, "AREA", "rim", mau, w * cuong_do, False)
        L.shape, L.size, L.size_y = "RECTANGLE", rong, cao
        o.location = Vector(vt) + tam
        o.rotation_euler = _huong(h)
        kq["rim"] = L
    for cam in [o for o in sc.objects if o.type == "CAMERA"]:
        cam.data.dof.use_dof = False               # chốt: không xoá phông hậu cảnh
    che_do_mau(sc)
    sc.view_settings.exposure = p["exposure"]
    return kq


def che_do_mau(sc):
    """Chuẩn màu Rô khoá cứng: AgX + look Punchy (tên look khác nhau giữa các bản Blender nên thử lần lượt)."""
    sc.view_settings.view_transform = "AgX"
    for look in ("AgX - Punchy", "Punchy"):
        try:
            sc.view_settings.look = look
            return look
        except Exception:
            continue
    print("không đặt được look Punchy, giữ look mặc định")
    return None


VIGNETTE = 0.10                                # độ tối ở góc ảnh


def cau_hinh_render(res=(540, 960), mau_so=16, exposure=None, scene=None):
    """EEVEE, AO chỉ nhân ở điểm có vật (không làm tối bầu trời), chỉnh màu nhẹ, bloom nhẹ. use_dof = False cho mọi máy."""
    sc = scene or bpy.context.scene
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.image_settings.file_format = "PNG"
    sc.eevee.taa_render_samples = mau_so
    for k, v in (("shadow_ray_count", 4), ("shadow_step_count", 16), ("use_raytracing", True), ("shadow_resolution_scale", 1.0)):
        try:
            setattr(sc.eevee, k, v)
        except Exception as ex:
            print("không đặt được", k, ex)
    che_do_mau(sc)
    if exposure is not None:
        sc.view_settings.exposure = exposure
    for cam in [o for o in sc.objects if o.type == "CAMERA"]:
        cam.data.dof.use_dof = False
    g = bpy.data.node_groups.new("chinh_mau_ro", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    vl = sc.view_layers[0]
    vl.use_pass_ambient_occlusion = True
    vl.use_pass_z = True
    vl.eevee.ambient_occlusion_distance = 0.7
    rl = g.nodes.new("CompositorNodeRLayers")
    kenh = next(s for s in rl.outputs if s.name in ("Ambient Occlusion", "AO"))
    mix = g.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    co = g.nodes.new("ShaderNodeMath")             # trời có AO = 0: chỉ nhân ở điểm AO > 0
    co.operation = "GREATER_THAN"
    g.links.new(kenh, co.inputs[0])
    co.inputs[1].default_value = 0.001
    he = g.nodes.new("ShaderNodeMath")
    he.operation = "MULTIPLY"
    g.links.new(co.outputs[0], he.inputs[0])
    he.inputs[1].default_value = 0.85
    g.links.new(he.outputs[0], mix.inputs[0])
    g.links.new(rl.outputs["Image"], mix.inputs[6])
    g.links.new(kenh, mix.inputs[7])
    hs = g.nodes.new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = 1.03
    bc = g.nodes.new("CompositorNodeBrightContrast")
    bc.inputs["Contrast"].default_value = 0.10
    out = g.nodes.new("NodeGroupOutput")
    g.links.new(mix.outputs[2], hs.inputs["Image"])
    g.links.new(hs.outputs["Image"], bc.inputs["Image"])
    cuoi = bc.outputs["Image"]
    try:                                           # Color Balance trung tính (bỏ ám xanh bóng/ám cam sáng cũ)
        cb = g.nodes.new("CompositorNodeColorBalance")
        cb.inputs["Type"].default_value = "Lift/Gamma/Gain"
        for ten_, mau_ in (("Lift", (1.0, 1.0, 1.0, 1.0)), ("Gamma", (1.0, 1.0, 1.0, 1.0)), ("Gain", (1.0, 1.0, 1.0, 1.0))):
            so = next(i for i in cb.inputs if i.name == ten_ and i.type == "RGBA")        # Blender 5 có hai ổ cùng tên (VALUE và RGBA)
            so.default_value = mau_
        g.links.new(cuoi, cb.inputs["Image"])
        cuoi = cb.outputs["Image"]
    except Exception as ex:
        print("không dựng được Color Balance:", ex)
    try:                                           # Glare FOG_GLOW nhẹ cho đèn, thấu kính, nắng
        gl = g.nodes.new("CompositorNodeGlare")
        for ten_, v in (("Type", "Fog Glow"), ("Quality", "High"), ("Threshold", 1.1), ("Strength", 0.45), ("Size", 0.6), ("Smoothness", 0.5)):
            if ten_ in gl.inputs:
                try:
                    gl.inputs[ten_].default_value = v
                except Exception as ex:
                    print("glare", ten_, ex)
        g.links.new(cuoi, gl.inputs["Image"])
        cuoi = gl.outputs["Image"]
    except Exception as ex:
        print("không dựng được Glare:", ex)
    try:                                           # Vignette ~10%: elip mờ nhân vào ảnh, góc tối đi 10%
        el = g.nodes.new("CompositorNodeEllipseMask")
        el.inputs["Position"].default_value = (0.5, 0.5)
        el.inputs["Size"].default_value = (1.02, 1.02)
        bl = g.nodes.new("CompositorNodeBlur")
        bl.inputs["Size"].default_value = (res[0] * 0.22, res[1] * 0.22)
        g.links.new(el.outputs["Mask"], bl.inputs["Image"])
        ma = g.nodes.new("ShaderNodeMath")
        ma.operation = "MULTIPLY_ADD"
        ma.inputs[1].default_value, ma.inputs[2].default_value = VIGNETTE, 1.0 - VIGNETTE
        g.links.new(bl.outputs["Image"], ma.inputs[0])
        vm = g.nodes.new("ShaderNodeMix")
        vm.data_type, vm.blend_type = "RGBA", "MULTIPLY"
        vm.inputs[0].default_value = 1.0
        g.links.new(cuoi, vm.inputs[6])
        g.links.new(ma.outputs[0], vm.inputs[7])
        cuoi = vm.outputs[2]
    except Exception as ex:
        print("không dựng được Vignette:", ex)
    g.links.new(cuoi, out.inputs["Image"])
    sc.compositing_node_group = g
