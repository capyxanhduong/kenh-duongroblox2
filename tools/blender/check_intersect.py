"""Kiểm tra xuyên vật thể bằng BVHTree trên depsgraph đã evaluate (3 frame đầu/giữa/cuối mỗi cảnh)."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# Tiếp xúc hợp lệ: cùng nhân vật, chân/bánh xe chạm đất/đường, tay cầm đạo cụ, tường-mái cùng nhà
ALLOW_LIST = (
    "dat", "matdat", "mat_dat", "nen", "duong", "viahe", "via_he", "co", "thamco", "tham_co",
    "san", "sannha", "sanphong", "bacthem", "cauthang", "ghe", "ban",
    "xedap", "xe_dap", "xe", "the", "so", "hop", "but", "bando", "ban_do", "gay", "tien", "bongma",
    "tuong", "mai", "nha", "cua", "bancong", "cot", "gach", "soi", "da",
    "may", "nuoc", "ho", "cay", "la", "bui",
)

# Số cặp tam giác giao nhau tối thiểu để tính là xuyên thật (lọc tiếp xúc mỏng/sượt mép)
MIN_OVERLAP = 3


def _la_allow(ten, allow_list=ALLOW_LIST):
    t = ten.lower()
    return any(t.startswith(p) or p in t for p in allow_list)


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


class BoKiemGiaoCat:
    """Bộ kiểm tra giao cắt dùng BVHTree trên depsgraph đã evaluate."""

    def __init__(self, sc, allow_list=ALLOW_LIST, min_overlap=MIN_OVERLAP):
        self.sc = sc
        self.allow_list = allow_list
        self.min_overlap = min_overlap
        self.depsgraph = bpy.context.evaluated_depsgraph_get()
        self._static_aabb = {}
        self._static_bvh = {}
        for obj in sc.objects:
            if obj.type != "MESH" or obj.hide_render:
                continue
            if _la_allow(obj.name, self.allow_list):
                continue
            if obj.parent is not None or len(obj.data.polygons) > 15000:
                continue
            self._static_aabb[obj.name] = _aabb_the_gioi(obj)

    def _lay_bvh_tinh(self, name):
        bvh = self._static_bvh.get(name)
        if bvh is None:
            obj = self.sc.objects.get(name)
            if obj is not None and obj.type == "MESH" and not obj.hide_render:
                bvh = BVHTree.FromObject(obj, self.depsgraph)
                self._static_bvh[name] = bvh
        return bvh

    def kiem_khung(self, nguoi_dict, cam=None):
        """Trả về danh sách (ten_a, ten_b, loai) các cặp giao cắt ở khung hiện tại."""
        ket_qua = []
        cam_pos = Vector(cam.location) if cam is not None else None
        # Quét mesh đang bật (not hide_render) của nhân vật trong phạm vi 15m quanh máy quay
        char_meshes = {}
        for ten, c in nguoi_dict.items():
            if not getattr(c, "vis", True):
                continue
            if cam_pos is not None and (Vector(c.goc.location) - cam_pos).length > 15.0:
                continue
            meshes = []
            for attr in ("than", "dau"):
                o = getattr(c, attr, None)
                if o is not None and o.type == "MESH" and not o.hide_render:
                    meshes.append(o)
            if meshes:
                char_meshes[ten] = meshes

        for ten, meshes in char_meshes.items():
            for m_obj in meshes:
                m_aabb = _aabb_the_gioi(m_obj)
                m_bvh = None
                for st_name, st_aabb in self._static_aabb.items():
                    if not _aabb_giao(m_aabb, st_aabb, le=-0.01):
                        continue
                    if m_bvh is None:
                        m_bvh = BVHTree.FromObject(m_obj, self.depsgraph)
                    st_bvh = self._lay_bvh_tinh(st_name)
                    if st_bvh:
                        pairs = m_bvh.overlap(st_bvh)
                        if len(pairs) >= self.min_overlap:
                            ket_qua.append((ten, st_name, "nguoi_xuyen_vat"))
                            break

        if cam_pos is not None:
            cam_aabb = ((cam_pos.x - 0.12, cam_pos.y - 0.12, cam_pos.z - 0.12),
                        (cam_pos.x + 0.12, cam_pos.y + 0.12, cam_pos.z + 0.12))
            for st_name, st_aabb in self._static_aabb.items():
                if not _aabb_giao(cam_aabb, st_aabb, le=0.0):
                    continue
                st_bvh = self._lay_bvh_tinh(st_name)
                if st_bvh:
                    loc, _, _, dist = st_bvh.find_nearest(cam_pos, 0.12)
                    if loc is not None and dist < 0.12:
                        ket_qua.append(("CAM", st_name, "may_sat_vat"))
        return ket_qua
