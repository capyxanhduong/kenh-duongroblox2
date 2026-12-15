"""Tuỳ biến ngoại hình Dương theo bối cảnh từng video (chuan-duong.md mục 2).

Lõi KHÔNG đổi: rig chunky, nhựa mịn Roughness 0,40 không bump, hệ 24 mặt + 20 cảm xúc, nam trẻ tóc đỏ.
Được đổi: kiểu tóc đỏ, màu tóc đỏ, áo, quần, giày, phụ kiện. Gọi qua tham số của goc_pho_ro.goi_duong.
Phụ kiện bám xương nên đi theo dáng (cùng cách khuy áo ông nội đã dùng).
"""
import colorsys

import bpy
from mathutils import Matrix

import lookdev_ro
import nen

TOC = ("toc_duong", "mu_toc", "toc_khoi")
AO = ("in_than", "in_tay", "mau_3_138_31")
QUAN = ("in_chan", "mau_14_14_16")


def _hx(s):
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def _lin(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def _la_do(hexc):
    h, s, v = colorsys.rgb_to_hsv(*_hx(hexc))
    return s > 0.35 and (h <= 0.08 or h >= 0.93)


def _nhua(hexc, he=1.0):
    """Nhựa mịn Roughness 0,40, không bump (cùng chuẩn nhân vật)."""
    m = bpy.data.materials.new("duong_nhua")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    r, g, bl = _lin(_hx(hexc))
    b.inputs["Base Color"].default_value = (r * he, g * he, bl * he, 1)
    b.inputs["Roughness"].default_value = lookdev_ro.ROUGH
    b.inputs["Specular IOR Level"].default_value = lookdev_ro.SPEC
    return m


def _doi_vat_lieu(arm, tien_to, hexc):
    """Thay các vật liệu có tên bắt đầu bằng tiền tố trên thân/tay/chân bằng một màu nhựa trơn (mất hoa văn in)."""
    moi = _nhua(hexc)
    for o in lookdev_ro.luoi_cua(arm):
        for sl in o.material_slots:
            if sl.material and sl.material.name.startswith(tien_to):
                sl.link = "OBJECT"
                sl.material = moi


def _doi_mau_toc(arm, hexc):
    if not _la_do(hexc):
        print("[duong_tuy_bien] CẢNH BÁO: mau_toc %s không phải tông đỏ/đỏ cam: mất nhận diện Dương" % hexc)
    r, g, b0 = _lin(_hx(hexc))
    for o in lookdev_ro.luoi_cua(arm):
        if not o.name.startswith(TOC):
            continue
        for sl in o.material_slots:
            m = sl.material
            if not m:
                continue
            he = 0.55 if m.name.startswith("toc_nen") else (0.75 if m.name.startswith("toc_cam_dam") else 1.0)
            m.use_nodes = True
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None:
                continue
            for lk in list(m.node_tree.links):
                if lk.to_socket == bsdf.inputs["Base Color"]:
                    m.node_tree.links.remove(lk)
            bsdf.inputs["Base Color"].default_value = (r * he, g * he, b0 * he, 1)


def _gan_xuong(arm, o, xuong):
    """Gắn vật vào xương, giữ nguyên vị trí hiện tại."""
    bpy.context.view_layer.update()
    W = o.matrix_world.copy()
    o.parent_type, o.parent_bone = "BONE", xuong
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.location, o.rotation_euler, o.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    bpy.context.view_layer.update()
    o.matrix_parent_inverse = o.matrix_world.inverted() @ W


def _k(arm, xuong, loc, size, mau, rot=(0, 0, 0), kind="cube", rough=0.45, emit=0.0):
    """Khối theo toạ độ rig (đơn vị rig; đầu x,y trong ±1,26, z 9,29..11,65; mặt hướng +Y)."""
    o = nen.vat("pk", kind, loc, size, rot, rgb=_hx(mau), rough=rough, emit=emit, cha=arm)
    _gan_xuong(arm, o, xuong)
    return o


def _kinh(arm, mau="#1B1B22"):
    for s in (-1, 1):
        _k(arm, "dau", (s * 0.64, 1.30, 10.62), (1.14, 0.10, 0.94), mau)
        _k(arm, "dau", (s * 0.64, 1.36, 10.62), (0.90, 0.10, 0.70), "#BFE3F5", rough=0.1)
    _k(arm, "dau", (0.0, 1.30, 10.70), (0.34, 0.10, 0.12), mau)


def _mu(arm, mau="#2B6CB0"):
    _k(arm, "dau", (0.0, -0.05, 12.10), (3.05, 3.05, 1.10), mau)
    _k(arm, "dau", (0.0, 1.95, 11.78), (2.70, 1.45, 0.16), mau)


def _khan(arm, mau="#E0B040"):
    _k(arm, "than", (0.0, 0.0, 9.28), (3.05, 2.55, 0.60), mau)
    _k(arm, "than", (0.7, 1.28, 8.30), (0.75, 0.22, 1.70), mau)


def _balo(arm, mau="#2E7D4F"):
    _k(arm, "than", (0.0, -1.55, 7.00), (2.80, 1.00, 3.20), mau)
    for s in (-1, 1):
        _k(arm, "than", (s * 1.10, 1.06, 7.40), (0.42, 0.16, 3.00), mau)


PHU_KIEN = {"kinh": _kinh, "mu": _mu, "khan_co": _khan, "balo": _balo}


def _giay(arm, mau):
    for s, xuong in ((-1, "cang.L"), (1, "cang.R")):
        _k(arm, xuong, (s * 1.0, 0.35, 0.32), (2.15, 2.75, 0.68), mau)


def ap_dung(arm, kieu_toc="rig", mau_toc=None, ao_mau=None, quan_mau=None, giay_mau=None, phu_kien=()):
    """kieu_toc: "rig" (tóc sợi hai mái vuốt của rig) | "khoi" (tóc khối dựng bằng hình học, lookdev_ro.toc_moi).
    mau_toc/ao_mau/quan_mau/giay_mau: mã hex, None = giữ nguyên. phu_kien: tên ("kinh","mu","khan_co","balo")
    hoặc (tên, mã hex)."""
    if kieu_toc == "khoi":
        lookdev_ro.toc_moi(arm)
    elif kieu_toc != "rig":
        raise ValueError("kieu_toc phải là 'rig' hoặc 'khoi', nhận %r" % (kieu_toc,))
    if mau_toc:
        _doi_mau_toc(arm, mau_toc)
    if ao_mau:
        _doi_vat_lieu(arm, AO, ao_mau)
    if quan_mau:
        _doi_vat_lieu(arm, QUAN, quan_mau)
    if giay_mau:
        _giay(arm, giay_mau)
    for pk in phu_kien:
        ten, mau = (pk, None) if isinstance(pk, str) else (pk[0], pk[1])
        if ten not in PHU_KIEN:
            raise KeyError("phụ kiện %r chưa có; có: %s" % (ten, ", ".join(PHU_KIEN)))
        PHU_KIEN[ten](arm, *([mau] if mau else []))
