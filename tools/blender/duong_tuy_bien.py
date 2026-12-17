"""Tuỳ biến ngoại hình theo bối cảnh từng video (chuan-duong.md mục 2). Dùng chung cho Dương VÀ mọi nhân vật phụ.

Lõi KHÔNG đổi (mọi nhân vật): rig chunky, nhựa mịn Roughness 0,40 không bump, hệ 24 mặt + 20 cảm xúc.
Dương (la_duong=True): chỉ giữ nhận diện nam trẻ tóc đỏ (đổi màu tóc lệch tông đỏ sẽ bị cảnh báo).
Nhân vật phụ (la_duong=False): dựng MỚI hoàn toàn trang phục, kiểu tóc, màu tóc, giày kín cho từng vai diễn; cấm đưa
dàn nhân vật Tập 1 (Đội Ghi Nhớ Đường: áo công nhân, cà vạt đỏ, khăn quàng đỏ, dép xỏ ngón) sang tập khác.
Gọi qua goc_pho_ro.goi_nguoi / goi_duong. Phụ kiện bám xương nên đi theo dáng (cùng cách khuy áo ông nội đã dùng).
Trang phục vẽ 2D (hoa=): gile_co_dien, ao_len_khuy, ao_choang_quy_toc, ao_dan_lang, ao_khoac_mo (ve_trang_phuc.py vẽ texture Pillow, áp lên thân, tay, quần, giày).
Kiểu tóc: "rig" (tóc sợi của rig), "khoi" (lookdev_ro.toc_moi), "ngan", "dai", "bui", "tet", "bac", "hoi" (hình khối, bám xương dau).
Phụ kiện: kinh, mu, khan_co, balo, non_la, mu_vai, mu_long, khan_choang, tap_de, vay, ao_choang, cau_vai, khuy (tên hoặc (tên, hex[, tham số])).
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


def _doi_vat_lieu(arm, tien_to, hexc, cac_luoi=None, bo_luoi=()):
    """Thay các vật liệu có tên bắt đầu bằng tiền tố trên thân/tay/chân bằng một màu nhựa trơn (mất hoa văn in).
    cac_luoi: chỉ đổi các mesh có tên này (ví dụ tay_mau chỉ đổi tay_R/tay_L); bo_luoi: bỏ qua các mesh này."""
    moi = _nhua(hexc)
    for o in lookdev_ro.luoi_cua(arm):
        if (cac_luoi is not None and o.name.split(".")[0] not in cac_luoi) or o.name.split(".")[0] in bo_luoi:
            continue
        for sl in o.material_slots:
            if sl.material and sl.material.name.startswith(tien_to):
                sl.link = "OBJECT"
                sl.material = moi


def _doi_mau_toc(arm, hexc, la_duong=True):
    if la_duong and not _la_do(hexc):
        print("[duong_tuy_bien] CẢNH BÁO: mau_toc %s không phải tông đỏ/đỏ cam: mất nhận diện Dương" % hexc)
    r, g, b0 = _lin(_hx(hexc))
    for o in lookdev_ro.luoi_cua(arm):
        if not o.name.startswith(TOC):
            continue
        for sl in o.material_slots:
            m = sl.material
            if not m:
                continue
            he = (0.92 if la_duong else 0.55) if m.name.startswith("toc_nen") else (0.75 if m.name.startswith("toc_cam_dam") else 1.0)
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
        _k(arm, "dau", (s * 0.64, 1.36, 10.62), (1.14, 0.05, 0.94), mau)
        _k(arm, "dau", (s * 0.64, 1.39, 10.62), (1.02, 0.05, 0.82), "#BFE3F5", rough=0.1)
    _k(arm, "dau", (0.0, 1.36, 10.70), (0.34, 0.05, 0.06), mau)


def _kinh_gong(arm, mau="#1B1B22"):
    """Kính chỉ có gọng (tròng rỗng) để mắt và biểu cảm vẫn đọc được khi quay cận."""
    for s in (-1, 1):
        for dz in (-0.44, 0.44):
            _k(arm, "dau", (s * 0.66, 1.39, 10.62 + dz), (1.14, 0.05, 0.05), mau)
        for dx in (-0.53, 0.53):
            _k(arm, "dau", (s * 0.66 + dx, 1.39, 10.62), (0.05, 0.05, 0.93), mau)
    _k(arm, "dau", (0.0, 1.39, 10.72), (0.28, 0.05, 0.05), mau)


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


def _non_la(arm, mau="#D9B56A"):
    _k(arm, "dau", (0.0, 0.0, 12.55), (6.8, 6.8, 2.3), mau, kind="cone", rough=0.7)
    _k(arm, "dau", (0.0, 0.0, 11.5), (2.9, 2.9, 0.20), "#7A5A33")                 # quai nón ôm đầu


def _mu_vai(arm, mau="#6D7F5A"):
    _k(arm, "dau", (0.0, -0.05, 12.0), (3.2, 3.2, 0.9), mau, kind="cyl", rough=0.7)
    _k(arm, "dau", (0.0, 0.0, 11.58), (4.7, 4.7, 0.18), mau, kind="cyl", rough=0.7)


def _mu_long(arm, mau="#4F5A3F"):
    _k(arm, "dau", (0.0, -0.05, 12.0), (3.15, 3.05, 0.75), mau, rough=0.7)
    _k(arm, "dau", (0.0, 1.75, 11.66), (2.6, 1.25, 0.14), mau, rough=0.7)


def _khan_choang(arm, mau="#8A5A3C"):
    _k(arm, "than", (0.0, 0.0, 9.22), (3.5, 3.0, 0.85), mau, rough=0.7)
    for s in (-1, 1):
        _k(arm, "than", (s * 0.55, 1.45, 8.05), (0.95, 0.25, 2.5), mau, rough=0.7)


def _tap_de(arm, mau="#D9C9A3"):
    _k(arm, "than", (0.0, 1.14, 6.5), (3.4, 0.22, 4.4), mau, rough=0.7)
    for s in (-1, 1):
        _k(arm, "than", (s * 1.05, 1.08, 8.85), (0.38, 0.2, 1.4), mau, rough=0.7)


def _vay(arm, mau="#3B4A6B"):
    _k(arm, "goc", (0.0, 0.0, 3.9), (4.5, 3.2, 2.0), mau, rough=0.7)
    _k(arm, "goc", (0.0, 0.0, 2.75), (5.1, 3.7, 0.5), mau, rough=0.7)


def _ao_choang(arm, mau="#EFE6CF", vien="#D9A93A"):
    """Áo choàng dài: tấm lưng chạm gần gót, hai vạt sườn, viền vàng ở gấu; bám xương than. Họa tiết mặt trước do ve_trang_phuc vẽ."""
    _k(arm, "than", (0.0, -1.5, 4.6), (5.5, 0.5, 9.0), mau, rough=0.6)
    for s in (-1, 1):
        _k(arm, "than", (s * 2.55, -0.1, 3.5), (0.5, 2.8, 5.6), mau, rough=0.6)
        _k(arm, "than", (s * 2.55, 0.5, 0.75), (0.6, 3.0, 0.3), vien, rough=0.4)
    _k(arm, "than", (0.0, -1.5, 0.45), (5.6, 0.62, 0.38), vien, rough=0.4)


def _cau_vai(arm, mau="#D9A93A"):
    for s in (-1, 1):
        _k(arm, "than", (s * 3.0, 0.0, 9.45), (2.0, 2.3, 0.45), mau, rough=0.4)
        _k(arm, "than", (s * 3.0, 0.0, 9.1), (2.1, 2.4, 0.16), "#8A6A1F", rough=0.4)


def _khuy(arm, mau="#C9873A", chi_so=(0, 1, 2, 3)):
    """Hàng khuy tròn trên ngực (4 vị trí); chi_so chọn khuy còn lại (bớt một khuy = khuy đã rơi)."""
    for i, z in enumerate((6.8, 7.4, 8.0, 8.6)):
        if i not in chi_so:
            continue
        _k(arm, "than", (0.0, 1.12, z), (0.46, 0.46, 0.10), "#3A2410", kind="cyl", rot=(1.5708, 0, 0), rough=0.5)
        _k(arm, "than", (0.0, 1.16, z), (0.34, 0.34, 0.12), mau, kind="cyl", rot=(1.5708, 0, 0), rough=0.35)


PHU_KIEN = {"kinh": _kinh, "kinh_gong": _kinh_gong, "mu": _mu, "khan_co": _khan, "balo": _balo, "non_la": _non_la, "mu_vai": _mu_vai,
            "mu_long": _mu_long, "khan_choang": _khan_choang, "tap_de": _tap_de, "vay": _vay, "ao_choang": _ao_choang,
            "cau_vai": _cau_vai, "khuy": _khuy}


def _giay(arm, mau, kieu="giay"):
    """Giày kín che hẳn bàn chân (không dép). kieu "bot": bốt cao tới giữa cẳng chân."""
    for s, xuong in ((-1, "cang.L"), (1, "cang.R")):
        _k(arm, xuong, (s * 1.0, 0.35, 0.32), (2.15, 2.75, 0.68), mau)
        if kieu == "bot":
            _k(arm, xuong, (s * 1.0, 0.0, 1.30), (2.15, 2.12, 1.45), mau)
            _k(arm, xuong, (s * 1.0, 0.0, 2.05), (2.25, 2.2, 0.16), mau)


# ------------------------------------------------------------ kiểu tóc hình khối (nhân vật phụ): toạ độ rig, mu_toc làm mũ nền
def _an_toc_rig(arm, giu_mu=True):
    for o in lookdev_ro.luoi_cua(arm):
        if o.name.startswith("toc_duong") or (not giu_mu and o.name.startswith("mu_toc")):
            o.hide_render = o.hide_viewport = True


def _toc_mu_tron(arm, kieu, mau):
    """Kiểu ngan / dai / bui: mũ tóc bo tròn ôm gọn đỉnh đầu (rộng hơn đầu chỉ ~0,08 mỗi bên, không chĩa cánh ngang, cao hơn đỉnh đầu ~0,5) kèm ba lọn
    mái vát rủ nhẹ xuống trán (đáy lọn cao hơn lông mày ~11,5). Đầu rig: x, y trong ±1,26; z 9,29..11,65; mặt hướng +Y."""
    kt = lambda loc, size, kind="cau", rot=(0, 0, 0): _k(arm, "dau", loc, size, mau, rot=rot, kind=kind, rough=0.6)
    kt((0.0, -0.10, 11.45), (2.66, 2.66, 1.50))                    # vòm ôm đỉnh đầu (mặt trước nằm sau mặt phẳng mặt, không che mắt)
    kt((0.0, -0.55, 10.65), (2.60, 2.00, 1.70))                    # ôm gáy
    kt((0.0, 0.92, 11.88), (2.72, 0.80, 1.00))                     # khối mái bo tròn phủ trán (đáy cong, lên tới lông mày ~11,5)
    for x, z, ry, w in ((-0.78, 11.66, 0.30, 0.66), (0.02, 11.60, -0.12, 0.72), (0.80, 11.64, -0.30, 0.64)):
        kt((x, 1.27, z), (w, 0.26, 0.50), "cau", (0, ry, 0))       # ba lọn mái vát rủ xuống trán, mỗi lọn nghiêng một kiểu
    if kieu == "dai":                                              # tóc dài: khối sau lưng tròn thay cho tấm ván, hai lọn ôm má
        kt((0.0, -0.95, 9.60), (2.40, 1.30, 3.60))
        for s in (-1, 1):
            kt((s * 1.38, -0.40, 10.00), (0.36, 1.20, 2.40))
    elif kieu == "bui":                                            # búi tròn trên đỉnh
        kt((0.0, -0.55, 12.75), (1.50, 1.50, 1.50))


def _toc_khoi_hinh(arm, kieu, mau):
    kt = lambda loc, size, kind="cube": _k(arm, "dau", loc, size, mau, kind=kind, rough=0.6)
    if kieu == "hoi":                                            # hói đỉnh, tóc hai bên và gáy
        _an_toc_rig(arm, giu_mu=False)
        for s in (-1, 1):
            kt((s * 1.32, -0.25, 10.55), (0.5, 2.0, 1.3))
        kt((0.0, -1.32, 10.55), (2.6, 0.6, 1.3))
        return
    if kieu in ("ngan", "dai", "bui"):
        _an_toc_rig(arm, giu_mu=False)                              # ẩn cả mũ tóc nền của rig (tấm đen lộ trên đầu)
        _toc_mu_tron(arm, kieu, mau)
        return
    _an_toc_rig(arm)
    kt((0.0, 0.95, 11.78), (2.7, 0.95, 0.42))                      # mái ôm trán (đáy cao hơn lông mày ~11,5)
    if kieu == "tet":
        for s in (-1, 1):
            kt((s * 1.95, -0.35, 10.45), (1.25, 1.25, 1.6), "cau")
            kt((s * 1.4, -0.3, 11.0), (0.5, 1.0, 1.1))
    elif kieu == "bac":                                           # bạc, vuốt ra sau, dày hơn
        kt((0.0, -0.15, 12.22), (2.75, 2.35, 0.70))
        kt((0.0, -1.32, 10.9), (2.7, 0.6, 1.6))
        for s in (-1, 1):
            kt((s * 1.30, -0.2, 11.1), (0.34, 1.4, 0.95))
    else:
        raise ValueError("kieu_toc %r chưa có" % (kieu,))


KIEU_TOC_KHOI = ("ngan", "dai", "bui", "tet", "bac", "hoi")


def _ap_hoa(arm, hoa, bang):
    """Áp 12 texture trang phục vẽ 2D (ve_trang_phuc) lên thân, tay, chân; ô màu trơn trên đầu/đáy khối đổi theo màu áo/tay/quần.
    Vật liệu bản sao riêng từng nhân vật (đổi màu, hoa văn không ảnh hưởng người khác)."""
    import os
    import ve_trang_phuc
    thu_muc = ve_trang_phuc.dam_bao(hoa, bang)
    P = ve_trang_phuc.bang_day_du(bang)
    mau_vung = {"mau_3_138_31": P["ao"], "mau_14_14_16": P["quan"]}
    for o in lookdev_ro.luoi_cua(arm):
        goc = o.name.split(".")[0]
        da_lam = {}
        for sl in o.material_slots:
            m = sl.material
            if not m:
                continue
            ten = m.name.split(".")[0]
            if ten in mau_vung:
                hexc = P["tay"] if (ten == "mau_3_138_31" and goc in ("tay_R", "tay_L")) else mau_vung[ten]
                if ten not in da_lam:
                    da_lam[ten] = _nhua(hexc)
                sl.link = "OBJECT"
                sl.material = da_lam[ten]
            elif ten.startswith("in_") and os.path.exists(os.path.join(thu_muc, ten[3:] + ".png")):
                if ten not in da_lam:
                    mc = m.copy()
                    mc.node_tree.nodes["anh"].image = bpy.data.images.load(os.path.join(thu_muc, ten[3:] + ".png"), check_existing=True)
                    da_lam[ten] = mc
                sl.link = "OBJECT"
                sl.material = da_lam[ten]


def ap_dung(arm, kieu_toc="rig", mau_toc=None, ao_mau=None, quan_mau=None, giay_mau=None, phu_kien=(), *,
            tay_mau=None, giay_kieu="giay", la_duong=True, hoa=None, bang_hoa=None):
    """Áp tuỳ biến lên một nhân vật dùng rig Dương (đã nhân bản riêng vật liệu tóc/mặt).
    kieu_toc: "rig" | "khoi" | "ngan" | "dai" | "bui" | "tet" | "bac" | "hoi".
    mau_toc, ao_mau, tay_mau, quan_mau, giay_mau: mã hex (None = giữ nguyên). tay_mau: màu riêng của hai tay áo (áo trong);
    mặc định tay cùng màu thân. giay_kieu: "giay" | "bot". phu_kien: tên hoặc (tên, hex[, tham số]).
    hoa: tên mẫu trang phục vẽ 2D (ve_trang_phuc.MAU) thay cho màu trơn; bang_hoa: màu phụ (trong, dai, dong, khuy, bien).
    Có hoa thì giày/bốt được vẽ ngay trên chân (không dùng hộp giày).
    la_duong=False: nhân vật phụ, được dùng mọi màu tóc (Dương lệch tông đỏ bị cảnh báo)."""
    if kieu_toc == "khoi":
        lookdev_ro.toc_moi(arm)
    elif kieu_toc in KIEU_TOC_KHOI:
        _toc_khoi_hinh(arm, kieu_toc, mau_toc or "#3A2A22")
    elif kieu_toc != "rig":
        raise ValueError("kieu_toc phải là rig, khoi hoặc %s; nhận %r" % (", ".join(KIEU_TOC_KHOI), kieu_toc))
    if mau_toc:
        _doi_mau_toc(arm, mau_toc, la_duong)
    if hoa:
        bang = dict(bang_hoa or {})
        bang.update(ao=ao_mau, tay=tay_mau or ao_mau, quan=quan_mau, giay=giay_mau, kieu_giay=giay_kieu)
        _ap_hoa(arm, hoa, bang)
    else:
        if ao_mau:
            _doi_vat_lieu(arm, AO, ao_mau, bo_luoi=("tay_R", "tay_L") if tay_mau else ())
        if tay_mau:
            _doi_vat_lieu(arm, AO, tay_mau, cac_luoi=("tay_R", "tay_L"))
        if quan_mau:
            _doi_vat_lieu(arm, QUAN, quan_mau)
        if giay_mau:
            _giay(arm, giay_mau, giay_kieu)
    for pk in phu_kien:
        if isinstance(pk, str):
            ten, args = pk, ()
        else:
            ten, args = pk[0], tuple(pk[1:])
        if ten not in PHU_KIEN:
            raise KeyError("phụ kiện %r chưa có; có: %s" % (ten, ", ".join(PHU_KIEN)))
        PHU_KIEN[ten](arm, *args)
