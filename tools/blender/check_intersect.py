"""Kiểm tra xuyên vật thể bằng BVHTree trên depsgraph đã evaluate (3 frame đầu/giữa/cuối mỗi cảnh).

Ba phép kiểm:
  nguoi_xuyen_vat   nhân vật giao với vật tĩnh (mặt đường chỉ bỏ qua khi bàn chân chạm mặt, lún sâu vẫn báo)
  may_sat_vat       máy quay sát hoặc chui vào vật
  co_da_tren_duong  cỏ / đá / vụn chạm hoặc xuyên mặt đường nhựa (cỏ đá chạm đất, bãi cỏ thì được)
"""
import re

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# Mặt đường nhựa: phố chính, đường ven hồ (cả khớp nối tròn), con đường cũ hồi tưởng. Không gồm bó vỉa phoSv*.
MAT_DUONG = re.compile(r"^(phoSn?\d+|duongLn?\d+|R\.duong)$")

# Cỏ, đá, vụn rải: được chạm đất/bãi cỏ, KHÔNG được chạm mặt đường nhựa.
CO_DA = ("bai_hoang", "cum_co", "soi_la", "cuc_dat")
LA_CO = "co"          # lá cỏ của bãi: tên "co" hoặc "co.001"

# Vật tĩnh không tính khi người chạm: nền đất và đồ người cầm/ngồi/đứng lên. So khớp theo ĐẦU tên, không theo chuỗi con.
ALLOW_LIST = (
    "dat", "matdat", "mat_dat", "nen", "viahe", "via_he", "thamco", "tham_co", "bai_co",
    "san", "sannha", "sanphong", "bacthem", "cauthang", "ghe", "ban",
    "xedap", "xe_dap", "xe", "the", "so", "hop", "but", "bando", "ban_do", "gay", "tien", "bongma",
    "tuong", "mai", "nha", "cua", "bancong", "cot", "gach", "soi", "da",
    "may", "nuoc", "ho", "cay", "la", "bui", "cum_co", "bai_hoang", "cuc_dat",
)

# Số cặp tam giác giao nhau tối thiểu để tính là xuyên thật (lọc tiếp xúc mỏng/sượt mép)
MIN_OVERLAP = 3
# Người được lún dưới mặt đường tối đa chừng này (đế giày chạm mặt)
LUN_CHO_PHEP = 0.12
# Tấm mỏng có đỉnh thấp hơn mức này là nền (sàn, gạch lát, vạch sơn): người đứng lên được
CAO_NEN = 0.12
# Mặt bàn, quầy, ghế: người tì tay hoặc ngồi lên là tiếp xúc hợp lệ
DUOI_BAN = (".ban", ".mat_ban", ".ghe")


def _goc_ten(ten):
    """Bỏ đuôi .001 mà Blender tự thêm."""
    dau, _, cuoi = ten.rpartition(".")
    return dau if dau and cuoi.isdigit() else ten


def _co_hoat_hoa(o):
    ad = o.animation_data
    return bool(ad and (ad.action or ad.drivers))


def _gan_empty_tinh(obj):
    """True nếu vật chỉ gắn vào chuỗi Empty đứng yên (tường, cửa gom nhóm dưới Empty): vẫn là vật tĩnh.

    Gắn vào armature, nhân vật, hay Empty có hoạt hoạ/driver thì là vật động: bỏ qua như trước,
    vì AABB tính một lần lúc khởi tạo sẽ lệch.
    """
    p = obj.parent
    while p is not None:
        if p.type != "EMPTY" or _co_hoat_hoa(p):
            return False
        p = p.parent
    return not _co_hoat_hoa(obj)


def _la_duong(ten):
    return bool(MAT_DUONG.match(_goc_ten(ten)))


def _la_co_da(ten):
    g = _goc_ten(ten)
    return g == LA_CO or g in CO_DA


def _la_allow(ten, allow_list=ALLOW_LIST):
    if _la_duong(ten):
        return False
    if _goc_ten(ten) == LA_CO:
        return True
    t = ten.lower()
    if _goc_ten(t).endswith(DUOI_BAN):
        return True
    return any(t.startswith(p) for p in allow_list)


def _aabb_the_gioi(obj):
    mw = obj.matrix_world
    pts = [mw @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def _aabb_giao(a, b, le=-0.01):
    mn_a, mx_a = a
    mn_b, mx_b = b
    return all(mx_a[i] + le >= mn_b[i] and mx_b[i] + le >= mn_a[i] for i in range(3))


def _bvh_the_gioi(obj, depsgraph):
    """BVH theo toạ độ thế giới (BVHTree.FromObject trả toạ độ cục bộ nên không dùng được cho vật đã dời/phóng)."""
    ev = obj.evaluated_get(depsgraph)
    me = ev.to_mesh()
    mw = ev.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    if not polys:
        return None
    return BVHTree.FromPolygons(verts, polys)


class BoKiemGiaoCat:
    """Bộ kiểm tra giao cắt dùng BVHTree trên depsgraph đã evaluate."""

    def __init__(self, sc, allow_list=ALLOW_LIST, min_overlap=MIN_OVERLAP):
        self.sc = sc
        self.allow_list = allow_list
        self.min_overlap = min_overlap
        self.depsgraph = bpy.context.evaluated_depsgraph_get()
        self._static_aabb = {}
        self._static_bvh = {}
        self._obj = {}         # tên -> vật (tra sc.objects theo tên quá chậm với ~20 nghìn vật)
        self._duong = []       # tên mặt đường nhựa
        self._co_da = []       # tên cỏ, đá, vụn
        self._cap_nho = {}     # (cỏ đá, đường, trạng thái) -> có giao không
        bpy.context.view_layer.update()
        for obj in sc.objects:
            if obj.type != "MESH":
                continue
            self._obj[obj.name] = obj
            if _la_duong(obj.name):
                self._duong.append(obj.name)
                continue
            if _la_co_da(obj.name):
                self._co_da.append(obj.name)
                continue
            if obj.hide_render or _la_allow(obj.name, self.allow_list):
                continue
            if len(obj.data.polygons) > 15000:
                continue
            if obj.parent is not None and not _gan_empty_tinh(obj):
                continue
            aabb = _aabb_the_gioi(obj)
            if aabb[1][2] <= CAO_NEN:
                continue
            self._static_aabb[obj.name] = aabb

    def _lay_bvh_tinh(self, name):
        bvh = self._static_bvh.get(name)
        if bvh is None:
            obj = self._obj.get(name)
            if obj is not None and obj.type == "MESH" and not obj.hide_render:
                bvh = _bvh_the_gioi(obj, self.depsgraph)
                self._static_bvh[name] = bvh
        return bvh

    def kiem_co_da_duong(self):
        """Cỏ/đá đang hiện mà chạm hoặc xuyên mặt đường nhựa đang hiện."""
        ket_qua = []
        duong = []
        for ten in self._duong:
            o = self._obj[ten]
            if not o.hide_render:
                duong.append((o, _aabb_the_gioi(o), tuple(round(v, 3) for r in o.matrix_world for v in r)))
        if not duong:
            return ket_qua
        for ten in self._co_da:
            o = self._obj[ten]
            if o.hide_render:
                continue
            a = _aabb_the_gioi(o)
            bvh = None
            for d, da, khoa_d in duong:
                if not _aabb_giao(a, da, le=0.0):
                    continue
                # lá cỏ lay theo gió nhưng gốc đứng yên, làm tròn thô để không tính lại mỗi khung
                khoa = (ten, d.name, khoa_d, tuple(round(v, 1) for v in o.matrix_world.translation))
                if khoa not in self._cap_nho:
                    bvh = bvh or _bvh_the_gioi(o, self.depsgraph)
                    bvh_d = _bvh_the_gioi(d, self.depsgraph)
                    self._cap_nho[khoa] = bool(bvh and bvh_d and bvh.overlap(bvh_d))
                if self._cap_nho[khoa]:
                    ket_qua.append((ten, d.name, "co_da_tren_duong"))
                    break
        return ket_qua

    def kiem_khung(self, nguoi_dict, cam=None):
        """Trả về danh sách (ten_a, ten_b, loai) các cặp giao cắt ở khung hiện tại."""
        ket_qua = self.kiem_co_da_duong()
        cam_pos = Vector(cam.location) if cam is not None else None
        duong_hien = [t for t in self._duong if not self._obj[t].hide_render]
        # Quét mesh đang bật (not hide_render) của nhân vật trong phạm vi 15m quanh máy quay
        char_meshes = {}
        for ten, c in nguoi_dict.items():
            if not getattr(c, "vis", True):
                continue
            if cam_pos is not None and (Vector(c.goc.location) - cam_pos).length > 15.0:
                continue
            # c.than / c.dau là khớp rỗng: mesh thật nằm ở các vật con của gốc nhân vật
            meshes = [o for o in c.goc.children_recursive if o.type == "MESH" and not o.hide_render]
            if meshes:
                char_meshes[ten] = meshes

        for ten, meshes in char_meshes.items():
            for m_obj in meshes:
                m_aabb = _aabb_the_gioi(m_obj)
                m_bvh = None
                for st_name, st_aabb in self._static_aabb.items():
                    if not _aabb_giao(m_aabb, st_aabb, le=-0.01) or self._obj[st_name].hide_render:
                        continue
                    if m_bvh is None:
                        m_bvh = _bvh_the_gioi(m_obj, self.depsgraph)
                    st_bvh = self._lay_bvh_tinh(st_name)
                    if m_bvh and st_bvh:
                        pairs = m_bvh.overlap(st_bvh)
                        if len(pairs) >= self.min_overlap:
                            ket_qua.append((ten, st_name, "nguoi_xuyen_vat"))
                            break
                for d in duong_hien:
                    da = _aabb_the_gioi(self._obj[d])
                    if _aabb_giao(m_aabb, da, le=0.0) and m_aabb[0][2] < da[1][2] - LUN_CHO_PHEP:
                        ket_qua.append((ten, d, "nguoi_lun_duong"))
                        break

        if cam_pos is not None:
            cam_aabb = ((cam_pos.x - 0.12, cam_pos.y - 0.12, cam_pos.z - 0.12),
                        (cam_pos.x + 0.12, cam_pos.y + 0.12, cam_pos.z + 0.12))
            for st_name, st_aabb in self._static_aabb.items():
                if not _aabb_giao(cam_aabb, st_aabb, le=0.0) or self._obj[st_name].hide_render:
                    continue
                st_bvh = self._lay_bvh_tinh(st_name)
                if st_bvh:
                    loc, _, _, dist = st_bvh.find_nearest(cam_pos, 0.12)
                    if loc is not None and dist < 0.12:
                        ket_qua.append(("CAM", st_name, "may_sat_vat"))
        return ket_qua
