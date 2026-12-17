"""Chỉnh tỷ lệ kiểu Rô trên rig Dương ĐANG NẠP (không sửa duong_rig.blend): thu nhỏ đầu (HE_DAU = 0,92), chân còn 0,92, chân chạm đất.

    from chinh_rig_ro import ap_dung_ty_le_ro, cham_dat
    ap_dung_ty_le_ro(arm)        # sau goi_nguoi / goi_duong
    cham_dat(arm)                # gọi lại mỗi khi đổi dáng để bàn chân đúng z = 0
"""
import bpy

HE_DAU = 0.92
HE_CHAN = 0.92


def _luoi_chan(arm):
    """Lưới chân (skin) và hộp giày/bốt bám xương cang: những thứ có thể là điểm thấp nhất."""
    return [o for o in arm.children_recursive if o.type == "MESH" and not o.hide_render
            and (o.name.startswith("chan") or (o.parent_type == "BONE" and o.parent_bone.startswith("cang")))]


def diem_thap_nhat(arm):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    thap = None
    for o in _luoi_chan(arm):
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        z = min((mw @ v.co).z for v in me.vertices)
        ev.to_mesh_clear()
        thap = z if thap is None else min(thap, z)
    if thap is None:
        raise RuntimeError("không thấy lưới chân của " + arm.name)
    return thap


def cham_dat(arm, nen_z=0.0):
    """Dời gốc armature theo Z để điểm thấp nhất của bàn chân đúng bằng nen_z."""
    arm.location.z += nen_z - diem_thap_nhat(arm)
    bpy.context.view_layer.update()


def ap_dung_ty_le_ro(arm):
    """Đầu x0,92; chân còn 0,92 chiều dài. Dùng scale xương pose (dữ liệu rig gốc giữ nguyên).

    Chỉ scale Y của dui: cang là con nên thừa hưởng, cả đùi lẫn cẳng đều còn 0,92 (scale thêm cang sẽ thành 0,85)."""
    arm.animation_data_clear()                 # action gốc của rig không được ghi đè scale vừa đặt
    pb = arm.pose.bones
    pb["dau"].scale = (HE_DAU, HE_DAU, HE_DAU)
    for ben in ("R", "L"):
        pb["dui." + ben].scale = (1.0, HE_CHAN, 1.0)
        pb["cang." + ben].scale = (1.0, 1.0, 1.0)
    cham_dat(arm)
    return arm
