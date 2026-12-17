"""Công thức look-dev nhân vật kiểu Rô (chốt 2026-12-11), áp sau khi đã nạp rig, không sửa file .blend:
  min_nhua(arms)   bỏ 100% bump/nhiễu, nhựa mịn Roughness 0,40, da đổi sang vàng kem sáng
  toc_moi(arm)     KHÔNG DÙNG: chủ sở hữu chốt giữ tóc cũ của Dương (2026-12-15)
  ao(sc, g, ...)   nhân Ambient Occlusion vào ảnh trong bộ ghép
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

ROUGH = 0.40
SPEC = 0.35
DA_CU = ((251, 198, 148), (255, 188, 128))      # da trong bảng mặt và trên bàn tay của rig
DA_MOI = (255, 222, 125)                        # #FFDE7D vàng kem tươi sáng (Tập 3, 2026-12-17); trước đó (250, 188, 82) vàng ấm bảng B


def _tuyen(c):
    return tuple((v / 255 / 12.92) if v / 255 <= 0.04045 else (((v / 255) + 0.055) / 1.055) ** 2.4 for v in c)


def _gan_da(rgb, nguong=0.10):
    return any(math.dist(rgb, _tuyen(c)) < nguong for c in DA_CU)


def _doi_da_trong_anh(nt, b):
    """Điểm ảnh có màu da cũ -> vàng kem; nét vẽ, má hồng, quần áo giữ nguyên."""
    anh = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
    if anh is None or not b.inputs["Base Color"].is_linked:
        return
    nguon = b.inputs["Base Color"].links[0].from_socket
    hs = nguon.node
    if hs.type == "HUE_SAT":
        la_mat = "o_mat" in nt.nodes
        hs.inputs["Saturation"].default_value = 1.0 if la_mat else 1.10

    def gan(da):
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        nt.links.new(anh.outputs["Color"], d.inputs[0])
        d.inputs[1].default_value = _tuyen(da)
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = 0.05
        r.inputs["From Max"].default_value = 0.13
        r.inputs["To Min"].default_value = 1.0
        r.inputs["To Max"].default_value = 0.0
        nt.links.new(d.outputs["Value"], r.inputs["Value"])
        return r.outputs["Result"]

    m = nt.nodes.new("ShaderNodeMath")
    m.operation = "MAXIMUM"
    nt.links.new(gan(DA_CU[0]), m.inputs[0])
    nt.links.new(gan(DA_CU[1]), m.inputs[1])
    tron = nt.nodes.new("ShaderNodeMix")
    tron.data_type = "RGBA"
    nt.links.new(m.outputs[0], tron.inputs[0])
    nt.links.new(nguon, tron.inputs[6])
    tron.inputs[7].default_value = (*_tuyen(DA_MOI), 1)
    nt.links.new(tron.outputs[2], b.inputs["Base Color"])


def _min_vat_lieu(m):
    if m is None or not m.use_nodes or m.get("lookdev"):
        return
    m["lookdev"] = True
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return
    for l in list(b.inputs["Normal"].links):
        nt.links.remove(l)
    for n in list(nt.nodes):
        if n.type == "BUMP":
            nt.nodes.remove(n)
    b.inputs["Roughness"].default_value = ROUGH
    b.inputs["Specular IOR Level"].default_value = SPEC
    if b.inputs["Base Color"].is_linked:
        _doi_da_trong_anh(nt, b)
    elif _gan_da(tuple(b.inputs["Base Color"].default_value)[:3]):
        b.inputs["Base Color"].default_value = (*_tuyen(DA_MOI), 1)


def luoi_cua(arm):
    return [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == arm or any(
        md.type == "ARMATURE" and md.object == arm for md in o.modifiers))]


def min_nhua(arms):
    for arm in arms:
        for o in luoi_cua(arm):
            if o.name.startswith(("toc_duong", "mu_toc")):
                continue                    # chủ sở hữu chốt 2026-12-15: giữ nguyên tóc cũ của Dương
            for s in o.material_slots:
                _min_vat_lieu(s.material)


# ---------------------------------------------------------------- tóc khối
def _vl_toc(ten, mau):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*_tuyen(mau), 1)
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Specular IOR Level"].default_value = SPEC
    m["lookdev"] = True
    return m


def _lon(bm, goc, giua, ngon, rong, day, mi, canh=7, doan=7):
    """Một lọn tóc dày: ống thuôn theo đường cong goc -> giua -> ngon, tiết diện bầu dẹt."""
    p0, p1, p2 = Vector(goc), Vector(giua), Vector(ngon)
    vong = []
    for i in range(doan + 1):
        t = i / doan
        p = p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t
        tt = (p1 - p0) * 2 * (1 - t) + (p2 - p1) * 2 * t
        tt.normalize()
        ngang = tt.cross(Vector((0, 0, 1)))
        if ngang.length < 0.2:
            ngang = tt.cross(Vector((0, 1, 0)))
        ngang.normalize()
        len_ = ngang.cross(tt).normalized()
        k = (1 - t ** 1.7) * (0.80 + 0.35 * math.sin(math.pi * min(1.0, t * 1.3))) + 0.04
        vong.append([bm.verts.new(p + ngang * (math.cos(2 * math.pi * j / canh) * rong * k)
                                  + len_ * (math.sin(2 * math.pi * j / canh) * day * k)) for j in range(canh)])
    for a, b in zip(vong, vong[1:]):
        for j in range(canh):
            f = bm.faces.new((a[j], a[(j + 1) % canh], b[(j + 1) % canh], b[j]))
            f.material_index = mi
    for v in (vong[0][::-1], vong[-1]):
        bm.faces.new(v).material_index = mi


def _khoi_bo(bm, tam, co, bo, mi):
    tam, co = Vector(tam), Vector(co)
    moi = bmesh.new()
    bmesh.ops.create_cube(moi, size=1.0)
    bmesh.ops.scale(moi, vec=co, verts=moi.verts)
    bmesh.ops.bevel(moi, geom=list(moi.edges), offset=bo, segments=4, profile=0.5, affect="EDGES", clamp_overlap=True)
    moi.verts.ensure_lookup_table()
    ban = {v: bm.verts.new(v.co + tam) for v in moi.verts}
    for f in moi.faces:
        g = bm.faces.new([ban[v] for v in f.verts])
        g.material_index = mi
    moi.free()


def toc_moi(arm):
    """Toạ độ theo đơn vị rig: đầu x, y trong ±1,26; z 9,29..11,65; mặt hướng +Y; lông mày cao nhất ~11,5."""
    da_co = [o for o in luoi_cua(arm) if o.name.startswith("toc_khoi")]
    if da_co:                               # đã thay tóc rồi: không chồng thêm lần hai
        return da_co[0]
    cu = [o for o in luoi_cua(arm) if o.name.startswith(("toc_duong", "mu_toc"))]
    if not cu:
        return None
    mau0 = cu[0]
    r = random.Random(5)
    bm = bmesh.new()
    # mũ nền: đỉnh, gáy, hai mai -> không hở da đầu
    _khoi_bo(bm, (0.0, -0.08, 11.72), (2.82, 2.78, 0.72), 0.34, 1)
    _khoi_bo(bm, (0.0, -1.10, 11.02), (2.80, 0.74, 1.72), 0.32, 1)
    for s in (-1, 1):
        _khoi_bo(bm, (s * 1.24, -0.42, 11.30), (0.40, 1.60, 1.04), 0.18, 1)
    # mái trước: lọn to vuốt lên và hất sang phải
    for i, x in enumerate((-1.08, -0.62, -0.14, 0.34, 0.80, 1.14)):
        cao = (0.62, 0.86, 1.04, 0.98, 0.78, 0.52)[i]
        _lon(bm, (x - 0.10, 1.04, 11.62), (x + 0.02, 1.62, 11.88 + cao * 0.45), (x + 0.42, 1.04, 12.08 + cao), 0.40, 0.30, i % 2)
    # hàng giữa
    for i, x in enumerate((-1.02, -0.50, 0.04, 0.58, 1.06)):
        cao = (0.60, 0.92, 1.00, 0.84, 0.56)[i]
        _lon(bm, (x, 0.28, 11.92), (x + 0.08, 0.46, 12.35 + cao * 0.55), (x + 0.38, -0.40, 12.12 + cao * 0.80), 0.43, 0.32, (i + 1) % 2)
    # hàng sau đổ về gáy
    for i, x in enumerate((-0.96, -0.34, 0.30, 0.94)):
        _lon(bm, (x, -0.38, 11.95), (x * 1.08, -1.20, 12.45), (x * 1.18, -1.74 - r.uniform(0, .12), 11.55), 0.46, 0.32, i % 2)
    # gáy và mai
    for i, x in enumerate((-0.84, -0.28, 0.30, 0.86)):
        _lon(bm, (x, -1.30, 11.30), (x, -1.66, 10.80), (x * 1.06, -1.40, 10.12), 0.40, 0.22, (i + 1) % 2)
    for s in (-1, 1):
        _lon(bm, (s * 1.20, 0.50, 11.86), (s * 1.62, 0.10, 11.70), (s * 1.42, -0.80, 10.90), 0.40, 0.24, 0)
        _lon(bm, (s * 1.16, 0.95, 11.74), (s * 1.50, 0.82, 11.55), (s * 1.38, 0.50, 10.98), 0.26, 0.17, 1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(48):
            e.smooth = False
    me = bpy.data.meshes.new("toc_khoi")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(_vl_toc("toc_cam_tuoi", (250, 90, 26)))
    me.materials.append(_vl_toc("toc_cam_dam", (226, 62, 16)))
    o = bpy.data.objects.new("toc_khoi", me)
    mau0.users_collection[0].objects.link(o)
    o.parent = mau0.parent
    o.matrix_parent_inverse = mau0.matrix_parent_inverse.copy()
    o.matrix_basis = mau0.matrix_basis.copy()
    o.vertex_groups.new(name="dau").add(range(len(me.vertices)), 1.0, "REPLACE")
    o.modifiers.new("xuong", "ARMATURE").object = arm
    for c in cu:
        c.hide_render = c.hide_viewport = True
    return o


# ---------------------------------------------------------------- AO
def ao(sc, nhom, nguon, xa=0.7, manh=0.85):
    """Nhân lớp Ambient Occlusion vào ảnh `nguon` (ổ ra trong bộ ghép `nhom`); trả về ổ ra mới."""
    vl = sc.view_layers[0]
    vl.use_pass_ambient_occlusion = True
    vl.use_pass_z = True
    vl.eevee.ambient_occlusion_distance = xa
    rl = next(n for n in nhom.nodes if n.type == "R_LAYERS")
    kenh = next(s for s in rl.outputs if s.name in ("Ambient Occlusion", "AO"))
    x = nhom.nodes.new("ShaderNodeMix")
    x.data_type = "RGBA"
    x.blend_type = "MULTIPLY"
    # trời có AO = 0 (Blender 5 cho Depth < 1000 cả ở trời): chỉ nhân ở điểm AO > 0, không làm tối bầu trời
    co_vat = nhom.nodes.new("ShaderNodeMath")
    co_vat.operation = "GREATER_THAN"
    nhom.links.new(kenh, co_vat.inputs[0])
    co_vat.inputs[1].default_value = 0.001
    he = nhom.nodes.new("ShaderNodeMath")
    he.operation = "MULTIPLY"
    nhom.links.new(co_vat.outputs[0], he.inputs[0])
    he.inputs[1].default_value = manh
    nhom.links.new(he.outputs[0], x.inputs[0])
    nhom.links.new(nguon, x.inputs[6])
    nhom.links.new(kenh, x.inputs[7])
    return x.outputs[2]
