"""Nhân vật chuẩn Rô (thu-vien/nhan-vat) lắp vào phim: giữ nguyên giao diện của nen.Nguoi (dat, bieu_cam, hien)
nên toàn bộ diễn xuất trong dien.py dùng lại được. Bộ khớp rỗng cũ vẫn tính tư thế và IK (theo số đo của rig mới),
rồi chép góc xoay từng khớp sang xương rig. Mặt lấy từ bảng 24 mặt, tự chớp mắt và mấp máy khi nói.
"""
import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

import nen
from ve_mat_ro import TEN, COT, HANG

D = os.path.dirname(os.path.abspath(__file__))
DUONG = os.path.join(D, "tai-nguyen", "duong")
MAT = os.path.join(D, "tai-nguyen", "mat_ro")

# vai trong phim -> (mã trong thư viện, cao m)
VAI_DIEN = {
    "duong": ("duong", 1.75), "cu": ("ong_cu", 1.66), "bacsi": ("bac_si", 1.76), "kysu": ("ky_su", 1.80), "baove": ("bao_ve", 1.82),
    "nv1": ("doi_nam", 1.76), "nv2": ("doi_nu", 1.68), "nv3": ("doi_nam", 1.74), "nv4": ("doi_nu", 1.70), "nv5": ("doi_nu", 1.70),
    "dan1": ("thay", 1.80), "dan2": ("tai_xe", 1.78), "dan3": ("nho_1", 1.24), "dan4": ("ba_tu", 1.62), "dan5": ("me", 1.70),
    "dan6": ("nho_2", 1.18), "dan7": ("thay", 1.78), "dan8": ("tai_xe", 1.76), "dan9": ("ba_tu", 1.64), "khach": ("thay", 1.76),
    "ma1": ("doi_nam", 1.74), "ma2": ("doi_nu", 1.68), "ma3": ("me", 1.68), "ma4": ("thay", 1.78),
}

# mặt cũ (8 trạng thái trong dien.py) -> mặt mới
DOI_MAT = {"binh_thuong": "binh_thuong", "vui": "vui", "ngac_nhien": "ngac_nhien", "so_hai": "hoang", "buon": "buon",
           "gian_du": "gian", "chan_ghet": "chan_ghet", "ngai_ngung": "ngai"}

# diễn riêng theo cảnh: (mã cảnh, vai) -> mặt; "*" = mọi người trong cảnh đó chưa được kể riêng
DIEN_CANH = {
    ("C01", "*"): "vui", ("C02", "*"): "vui", ("C02", "cu"): "cuoi_tit", ("C03", "cu"): "cuoi_nua",
    ("C04", "*"): "hoang", ("C04", "dan5"): "to_mo", ("C04", "dan7"): "ngac_nhien", ("C04", "dan1"): "ngac_nhien",
    ("C08", "dan5"): "liec", ("C08", "*"): "nghi_ngo",
    ("C09", "bacsi"): "buon", ("C09", "kysu"): "ngac_nhien", ("C09", "nv1"): "tu_man",
    ("C10", "bacsi"): "met", ("C10", "kysu"): "chan_ghet",
    ("C11", "*"): "quyet_tam", ("C12", "*"): "quyet_tam", ("C12", "nv2"): "vui", ("C13", "nv1"): "vui",
    ("C15", "nv5"): "to_mo", ("C18", "baove"): "nghi_ngo",
    ("C19", "dan9"): "vui", ("C19", "khach"): "to_mo",
    ("C20", "duong"): "vui", ("C21", "duong"): "ngai", ("C22", "duong"): "vui",
    ("C23", "duong"): "met", ("C24", "duong"): "to_mo", ("C25", "duong"): "ngac_nhien", ("C26", "duong"): "quyet_tam",
    ("C27", "duong"): "to_mo", ("C28", "duong"): "hoang", ("C29", "duong"): "nghi_ngo", ("C31", "duong"): "ngac_nhien",
    ("C33", "duong"): "nghi_ngo", ("C34", "duong"): "ngac_nhien", ("C36", "duong"): "rung_rung", ("C37", "duong"): "buon",
}
MIENG_NOI = {"binh_thuong", "vui", "to_mo", "liec", "cuoi_nua"}
KHONG_CHOP = {"nham", "tu_man", "cuoi_tit", "khoc_oa", "dau", "ngac_nhien", "hoang"}

GIO = [0.0, "C01"]          # thời điểm và mã cảnh đang quay, dien.ap_dung đặt mỗi khung
_MAU = {}                   # mã -> (armature mẫu, danh sách lưới mẫu)


def xoa_mau():
    _MAU.clear()


def _mau(ma):
    """Nạp rig một lần cho mỗi mã; các vai sau chỉ nhân bản (dùng chung lưới và ảnh)."""
    if ma in _MAU:
        return _MAU[ma]
    if ma == "duong":
        with bpy.data.libraries.load(os.path.join(DUONG, "duong_rig.blend")) as (src, dst):
            dst.collections = ["Duong"]
        col = dst.collections[0]
        nen.SC.collection.children.link(col)        # thay áo cần vật liệu đã nằm trong cảnh
        import sys
        if DUONG not in sys.path:
            sys.path.insert(0, DUONG)
        import doi_trang_phuc
        doi_trang_phuc.mac("", "dong_phuc_doi")
        nen.SC.collection.children.unlink(col)
    else:
        with bpy.data.libraries.load(os.path.join(D, "tai-nguyen", "nhan_vat", ma + ".blend")) as (src, dst):
            dst.collections = [ma]
        col = dst.collections[0]
    arm = next(o for o in col.all_objects if o.type == "ARMATURE")
    luoi = [o for o in col.all_objects if o.type == "MESH"]
    _MAU[ma] = (arm, luoi)
    return _MAU[ma]


def _vl_ma():
    k = "bong_ma_vang"
    m = bpy.data.materials.get(k)
    if m:
        return m
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    mau = (0.90, 0.62, 0.10, 1)
    b.inputs["Base Color"].default_value = mau
    b.inputs["Emission Color"].default_value = mau
    b.inputs["Emission Strength"].default_value = 1.3
    b.inputs["Alpha"].default_value = 0.38
    m.surface_render_method = "BLENDED"
    return m


class NguoiRo(nen.Nguoi):
    def __init__(self, ten, ma_bong=False, **_bo_qua):
        self.ten = ten
        self.ma, cao = VAI_DIEN[ten]
        arm0, luoi0 = _mau(self.ma)
        arm = arm0.copy()
        arm.animation_data_clear()
        nen.SC.collection.objects.link(arm)
        arm.name = "vai_" + ten
        luoi = []
        for o0 in luoi0:
            o = o0.copy()
            o.animation_data_clear()
            nen.SC.collection.objects.link(o)
            if o0.parent == arm0:
                o.parent = arm
                o.matrix_parent_inverse = o0.matrix_parent_inverse.copy()
            for md in o.modifiers:
                if md.type == "ARMATURE":
                    md.object = arm
            for c in o.constraints:
                if getattr(c, "target", None) == arm0:
                    c.target = arm
            luoi.append(o)
        self.arm = arm
        # chiều cao thật của rig này (đỉnh lưới khi đứng thẳng)
        dinh = max((o0.matrix_basis @ Vector(c)).z for o0 in luoi0 for c in o0.bound_box)
        dinh = dinh if dinh > 6 else 12.62
        s = cao / (12.62 if self.ma == "duong" else dinh)
        self.s = s
        xuong = arm.data.bones
        hong_z = xuong["than"].head_local.z
        self.hong_goc = hong_z
        self.A = (hong_z - xuong["cang.R"].head_local.z) * s
        self.B = xuong["cang.R"].head_local.z * s
        self.HONG = abs(xuong["dui.R"].head_local.x) * s
        vai = xuong["tay_tren.R"].head_local
        self.VAI = (abs(vai.x) * s, 0.0, (vai.z - hong_z) * s)
        self.DAI_T = (vai.z - xuong["tay_duoi.R"].head_local.z) * s
        self.DAI_D = xuong["tay_duoi.R"].length * s
        # bộ khớp rỗng tính tư thế
        self.goc = nen.khop(ten + ".goc")
        self.hong = nen.khop(ten + ".hong", self.goc, (0, 0, self.A + self.B))
        self.than = nen.khop(ten + ".than", self.hong)
        self.dau = nen.khop(ten + ".dau", self.than, (0, 0, (xuong["dau"].head_local.z - hong_z) * s))
        self.tt, self.td, self.dui, self.cang = {}, {}, {}, {}
        for n, sg in (("L", -1), ("R", 1)):
            self.tt[n] = nen.khop(ten + ".tay_tren." + n, self.than, (sg * self.VAI[0], 0, self.VAI[2]))
            self.td[n] = nen.khop(ten + ".tay_duoi." + n, self.tt[n], (0, 0, -self.DAI_T))
            self.dui[n] = nen.khop(ten + ".dui." + n, self.hong, (sg * self.HONG, 0, 0))
            self.cang[n] = nen.khop(ten + ".cang." + n, self.dui[n], (0, 0, -self.A))
            for j in (self.tt[n], self.td[n], self.dui[n], self.cang[n]):
                j.rotation_mode = "QUATERNION"
        arm.parent = self.goc
        arm.matrix_parent_inverse = Matrix.Identity(4)
        arm.location = (0, 0, 0)
        arm.rotation_mode = "XYZ"
        arm.rotation_euler = (0, 0, 0)
        arm.scale = (s, s, s)
        for pb in arm.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.location = (0, 0, 0)
        self.nghi = {b.name: b.matrix_local.to_quaternion() for b in xuong}
        self.parts = [arm] + luoi
        self.node_mat = None
        self.tt_mac_dinh = "binh_thuong"
        self._tt = None
        if ma_bong:
            vl = _vl_ma()
            for o in luoi:
                for slot in o.material_slots:
                    slot.link = "OBJECT"
                    slot.material = vl
        else:
            self._gan_mat(luoi)
        self.vis = None
        self.hien(False)

    def _gan_mat(self, luoi):
        for o in luoi:
            for slot in o.material_slots:
                m = slot.material
                if m and m.name.startswith("mat_duong"):
                    m2 = m.copy()
                    slot.link = "OBJECT"
                    slot.material = m2
                    nt = m2.node_tree
                    if nt.animation_data:
                        for fc in list(nt.animation_data.drivers):
                            nt.animation_data.drivers.remove(fc)
                    nt.nodes["anh"].image = bpy.data.images.load(os.path.join(MAT, self.ma + ".png"), check_existing=True)
                    self.node_mat = nt.nodes["o_mat"]
                    self.node_mat.inputs["Scale"].default_value = (1 / COT, 1 / HANG, 1)
                    return
        raise KeyError("không thấy vật liệu mặt của " + self.ten)

    def bieu_cam(self, mo=0.0, to=0.0, tt=None):
        if self.node_mat is None:
            return
        t, ma_canh = GIO
        mat = DIEN_CANH.get((ma_canh, self.ten)) or DIEN_CANH.get((ma_canh, "*"))
        if mat is None:
            if tt is None:
                tt = "ngac_nhien" if to > 0.55 else self.tt_mac_dinh
            mat = DOI_MAT[tt]
        pha = (sum(ord(c) for c in self.ten) % 17) * 0.4
        if mo > 0.5 and mat in MIENG_NOI:
            mat = ("noi_a", "noi_o", "noi_e")[int(t * 7 + pha) % 3]
        elif mat not in KHONG_CHOP and (t + pha) % 3.4 < 0.12:
            mat = "nham"
        if mat == self._tt:
            return
        self._tt = mat
        i = TEN.index(mat)
        self.node_mat.inputs["Location"].default_value = ((i % COT) / COT, (HANG - 1 - i // COT) / HANG, 0)

    def dat(self, p, h, hz=None, **kw):
        if hz is not None and abs(hz - 0.88) < 1e-3:      # yên xe: chân rig ngắn hơn khối cũ
            hz = min(0.88, self.A + self.B + 0.14)
        Mg = nen.Nguoi.dat(self, p, h, hz=hz, **kw)
        rut = kw.get("rut", 0.0)
        pb = self.arm.pose.bones
        hong = self.hong.location
        goc = pb["goc"]
        goc.location = (hong.x / self.s, hong.z / self.s - self.hong_goc, 0)     # trục Y của xương gốc là chiều đứng
        q = {"than": self.than.rotation_euler.to_quaternion(), "dau": self.dau.rotation_euler.to_quaternion()}
        for n in ("L", "R"):
            q["tay_tren." + n] = self.tt[n].rotation_quaternion
            q["tay_duoi." + n] = self.td[n].rotation_quaternion
            q["dui." + n] = self.dui[n].rotation_quaternion
            q["cang." + n] = self.cang[n].rotation_quaternion
        for ten, qq in q.items():
            r = self.nghi[ten]
            pb[ten].rotation_quaternion = r.inverted() @ qq @ r
        pb["dau"].location = (0, -0.35 * rut, 0)
        return Mg
