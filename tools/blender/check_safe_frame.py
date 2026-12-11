"""Kiểm tra vùng an toàn khung dọc 9:16 bằng world_to_camera_view (3 frame đầu/giữa/cuối mỗi cảnh)."""
import json
import os

from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

_CANH_JSON = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "video", "con-duong-lang", "canh.json")
)


def doc_ngoai_le(canh_json=_CANH_JSON):
    """Đọc danh sách cảnh OTS/insert từ canh.json để miễn kiểm tra cắt mép."""
    ngoai_le = set()
    if not os.path.exists(canh_json):
        return ngoai_le
    try:
        with open(canh_json, "r", encoding="utf-8") as f:
            items = json.load(f)
        for idx, it in enumerate(items, start=1):
            ma = "C%02d" % idx
            co = (it.get("co") or "").lower()
            may = (it.get("may") or "").lower()
            gc = (it.get("gc") or "").lower()
            text = " ".join((co, may, gc))
            if any(k in text for k in ("ots", "insert", "qua vai", "sau vai", "đại cận", "đặc tả", "bám đầu ngón tay")):
                ngoai_le.add(ma)
    except Exception:
        pass
    return ngoai_le


def kiem_khung_an_toan(sc, cam, nguoi_dict, sub_name, ma_canh=None, ngoai_le=None, cao_dau=1.72, cao_mat=1.50):
    """Kiểm tra đỉnh đầu/tóc đỏ và mặt nhân vật `sub_name` trên khung dọc 9:16 (z > 0).

    - ERROR: đỉnh đầu y > 0.96 hoặc mặt cắt mép trái/phải (x < 0.05 hoặc x > 0.95).
    - WARN:  đỉnh đầu y > 0.90 hoặc mặt x > 0.85 (vùng UI Shorts).
    - Hỗ trợ ngoại lệ cảnh OTS/insert trong canh.json.
    """
    if not sub_name or sub_name not in nguoi_dict:
        return dict(muc="OK", ly_do=[], head_uv=None, face_uv=None)
    if ngoai_le and ma_canh in ngoai_le:
        return dict(muc="OK", ly_do=["ngoai_le_ots_insert"], head_uv=None, face_uv=None)
    c = nguoi_dict[sub_name]
    if not getattr(c, "vis", True):
        return dict(muc="OK", ly_do=[], head_uv=None, face_uv=None)

    g = Vector(c.goc.location)
    head = world_to_camera_view(sc, cam, g + Vector((0.0, 0.0, cao_dau)))
    face = world_to_camera_view(sc, cam, g + Vector((0.0, 0.0, cao_mat)))

    errors = []
    warns = []
    if head.z > 0.0 and face.z > 0.0:
        if head.y > 0.96:
            errors.append("dau_vuot_tran_y>0.96")
        elif head.y > 0.90:
            warns.append("dau_sat_tran_y>0.90")

        if face.x < 0.05 or face.x > 0.95:
            errors.append("mat_cat_mep_x")
        elif face.x > 0.85:
            warns.append("mat_vao_ui_shorts_x>0.85")

    muc = "ERROR" if errors else ("WARN" if warns else "OK")
    return dict(
        muc=muc,
        ly_do=errors + warns,
        head_uv=(round(head.x, 3), round(head.y, 3), round(head.z, 2)),
        face_uv=(round(face.x, 3), round(face.y, 3), round(face.z, 2)),
    )
