"""Thư viện đạo cụ + biển hiệu + màn hình LED cho Tập 3 "Điểm May Mắn 01" (nhựa trơn Roughness 0,40, không bump).

    import tap3_dao_cu as DC
    DC.bang_diem_noi("diem_a", "99", (0, 3, 1.0))                  # màu theo preset của mốc điểm
    DC.the_may_man("the", "88", (0, 0.2, 1.2))
    DC.bien_boi_canh("bien_pho", "PHỐ MAY MẮN", (0, 6, 3.5))
    DC.hop_boc_tham("hop", (2, 1, 0))                              # vi_tri = tâm đáy
    DC.bang_xep_hang_dung("bxh", (0, 3, 0))                        # vi_tri = giữa hai chân, z = mặt sàn

Mọi hàm trả về Empty gốc (dời, xoay, ẩn cả đạo cụ bằng cách thao tác Empty). Mặt đọc đúng chiều khi nhìn từ phía -Y
(xoay_z = 0); xoay_z quay cả đạo cụ quanh trục Z. Chữ và LED vẽ bằng bien_hieu.dam_bao (Pillow, cache ngoài git).

Tự kiểm: blender -b --factory-startup --python-exit-code 1 -P tap3_dao_cu.py -- [<ảnh .jpg>]
"""
import math
import os
import sys

import bpy

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import bien_hieu
import goc_pho_ro as pho
import nen
from mathutils import Vector

ROUGH = 0.40
KHUNG = "#22262E"                  # nhựa khung tối
TY_LE_LED = 768 / 384              # ảnh "led" của bien_hieu
TY_LE_BIEN = 1024 / 232            # ảnh "bien" của bien_hieu

# mốc điểm -> (nền, chữ)
PRESET_DIEM = {
    "01": ("#1F0505", "#FF3B1F"),          # đỏ báo động
    "88": ("#061810", "#3BFF7A"),          # xanh lá
    "92": ("#061810", "#3BFF7A"),
    "99": ("#1F1604", "#FFD43B"),          # vàng kim
    "100": ("#1F1604", "#FFD43B"),
    "ĐỔI ĐIỂM": ("#101014", "#FF3B1F"),    # đỏ trên nền đen
}

# chữ biển theo set của Tập 3 (dùng cho bien_boi_canh)
CHU_SET = {
    "pho": ("PHỐ MAY MẮN", "TIỆM BÁNH CHÚ TƯ", "BỐC THĂM TRÚNG LỚN"),
    "truong": ("TRƯỜNG THCS BÌNH MINH", "BẢNG XẾP HẠNG MAY MẮN", "LỚP 8A"),
    "san": ("SÂN CHƠI KHU PHỐ", "KHU VỰC ĐANG THI CÔNG"),
}
# màu bản sắc từng biển bối cảnh (bien_boi_canh tự lấy theo chữ; tham số truyền vào thì thắng)
MAU_BIEN_MAC_DINH = dict(nen="#1E3A5F", mau="#FFFFFF", vien="#E2E8F0")      # Trường, Lớp, Bảng xếp hạng: viền trắng sạch
MAU_BIEN = {
    "TIỆM BÁNH CHÚ TƯ": dict(nen="#5C3317", mau="#FFF8E7", vien="#E07A2F"),        # tiệm bánh ấm
    "BỐC THĂM TRÚNG LỚN": dict(nen="#C81E1E", mau="#FFE066", vien="#F59E0B"),      # sự kiện rực
    "SÂN CHƠI KHU PHỐ": dict(nen="#15803D", mau="#FFFFFF", vien="#FACC15"),        # công viên tươi
    "PHỐ MAY MẮN": dict(nen="#1D4ED8", mau="#FFFFFF", vien="#60A5FA"),             # xanh hiện đại
    "KHU VỰC ĐANG THI CÔNG": dict(nen="#F2B01E", mau="#1B1B22", vien="#111827"),   # nền vàng chữ đen viền đen
}
MAU_BIEN_CANH_BAO = MAU_BIEN["KHU VỰC ĐANG THI CÔNG"]
# thẻ cầm tay điện tử: mốc -> (nền, chữ + viền)
THE_PRESET = {"01": ("#2A0808", "#FF3B1F"), "88": ("#062116", "#3BFF7A")}
KHUNG_THE = "#111827"


# ------------------------------------------------------------ nền tảng nhỏ
def _goc(ten, vi_tri, xoay_z):
    e = bpy.data.objects.new(ten, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.1
    nen.SC.collection.objects.link(e)
    e.location = vi_tri
    e.rotation_euler = (0, 0, xoay_z)
    return e


def _k(goc, ten, loc, size, mau, rot=(0, 0, 0), kind="cube"):
    """Khối nhựa trơn Roughness 0,40 (tọa độ cục bộ theo Empty gốc)."""
    return nen.vat(ten, kind=kind, loc=loc, scale=size, rot=rot, rgb=pho.hx(mau), cha=goc, rough=ROUGH)


def _vua(co, ty_le, le):
    """Khung lớn nhất đúng tỷ lệ ty_le nằm trong co trừ lề `le` mỗi phía."""
    w, h = co[0] - 2 * le, co[1] - 2 * le
    return (h * ty_le, h) if w / h > ty_le else (w, w / ty_le)


def _mat(goc, ten, anh, loc, co, xoay_z=0.0, phat_sang=0.0):
    o = bien_hieu.tam(ten, anh, loc, co, xoay_z=xoay_z, phat_sang=phat_sang)
    o.parent = goc                                  # tọa độ cục bộ, không bù nghịch đảo
    return o


def _anh_led_rong(chu, nen_, mau, vien, ty_le):
    """Ảnh LED đúng tỷ lệ `ty_le` (rộng hơn 2:1) vẽ bằng chính hàm vẽ của bien_hieu: chữ lớn theo chiều cao, không méo."""
    import hashlib
    import json
    import subprocess
    import ve_trang_phuc
    tham = [chu, nen_, mau, vien, round(ty_le, 3)]
    ra = os.path.join(bien_hieu.GOC, "led_rong_%s.png" % hashlib.sha1(json.dumps(tham).encode("utf-8")).hexdigest()[:10])
    if not os.path.exists(ra):
        os.makedirs(bien_hieu.GOC, exist_ok=True)
        ma = ("import sys,json\nd,chu,nen_,mau,vien,ty,ra=json.loads(sys.argv[1])\nsys.path.insert(0,d)\nimport bien_hieu\n"
              "w=1280;h=int(round(w/ty))\nbien_hieu._ve_bang(chu,nen_,mau,vien,w,h,int(22*w/768)).save(ra,optimize=True)\n")
        r = subprocess.run([ve_trang_phuc.tim_python_pillow(), "-c", ma, json.dumps([D, chu, nen_, mau, vien, ty_le, ra])],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise RuntimeError("vẽ LED rộng lỗi: " + r.stderr[-800:])
    return ra


def _led(goc, ten, so_str, loc, co, mau_chu=None, mau_nen=None, le=0.02):
    """Khung hộp nhựa dày 0,03 m tâm tại loc + mặt LED phát sáng 2,2 ở phía -Y.
    Khung rộng hơn 2:1 (vd "ĐỔI ĐIỂM" 0,56 m) dùng ảnh LED đúng tỷ lệ khung để chữ to theo bề rộng."""
    nen_p, chu_p = PRESET_DIEM.get(so_str, PRESET_DIEM["01"])
    mau_nen, mau_chu = mau_nen or nen_p, mau_chu or chu_p
    _k(goc, ten + "_khung", loc, (co[0], 0.03, co[1]), KHUNG)
    vung = (co[0] - 2 * le, co[1] - 2 * le)
    if vung[0] / vung[1] > TY_LE_LED * 1.05:
        anh, mat_co = _anh_led_rong(so_str, mau_nen, mau_chu, mau_chu, vung[0] / vung[1]), vung
    else:
        anh, mat_co = bien_hieu.dam_bao("led", chu=so_str, nen=mau_nen, mau=mau_chu, vien=mau_chu), _vua(co, TY_LE_LED, le)
    return _mat(goc, ten + "_mat", anh, (loc[0], loc[1] - 0.0165, loc[2]), mat_co, phat_sang=2.2)


def _bien(goc, ten, chu, loc, co, nen_, mau, vien, day=0.05, le=0.04):
    """Khung biển mỏng (màu viền) + mặt biển in chữ (không tự phát sáng)."""
    _k(goc, ten + "_khung", loc, (co[0], day, co[1]), vien)
    anh = bien_hieu.dam_bao("bien", chu=chu, nen=nen_, mau=mau, vien=vien)
    return _mat(goc, ten + "_mat", anh, (loc[0], loc[1] - day / 2 - 0.0015, loc[2]), _vua(co, TY_LE_BIEN, le))


# ------------------------------------------------------------ 1. bảng điểm nổi
def bang_diem_noi(ten, so_str, vi_tri, co=None, mau_chu=None, mau_nen=None, xoay_z=0.0):
    """Bảng điểm LED treo/đặt: khung nhựa tối dày 0,03 m + mặt LED. vi_tri = tâm bảng; co = kích thước cả khung
    (mặc định 0,42 x 0,24 m; "ĐỔI ĐIỂM" 0,56 x 0,24 m cho chữ dài to rõ ngang các bảng số).
    Màu mặc định lấy theo PRESET_DIEM[so_str] (không có preset thì đỏ báo động #FF3B1F trên nền #1F0505)."""
    co = co or ((0.56, 0.24) if so_str == "ĐỔI ĐIỂM" else (0.42, 0.24))
    g = _goc(ten, vi_tri, xoay_z)
    g["loai"] = "bang_diem_noi"
    _led(g, ten, so_str, (0, 0, 0), co, mau_chu, mau_nen, le=0.025)
    return g


# ------------------------------------------------------------ 2. thẻ may mắn cầm tay
def the_may_man(ten, so_str, vi_tri, mau_chu=None, mau_nen=None, xoay_z=0.0):
    """Thẻ điện tử cầm tay 0,18 x 0,11 x 0,012 m cho cảnh insert cận: khung nhựa đen, mặt LED tương phản cao phát sáng nhẹ
    (1,4), lỗ xỏ dây ở trên. Màu theo THE_PRESET[so_str] ("01" đỏ, "88" xanh lá); mốc khác thì mặc định như "01".
    vi_tri = tâm thẻ."""
    nen_p, chu_p = THE_PRESET.get(so_str, THE_PRESET["01"])
    mau_nen, mau_chu = mau_nen or nen_p, mau_chu or chu_p
    g = _goc(ten, vi_tri, xoay_z)
    g["loai"] = "the_may_man"
    _k(g, ten + "_the", (0, 0, 0), (0.18, 0.012, 0.11), KHUNG_THE)
    anh = bien_hieu.dam_bao("led", chu=so_str, nen=mau_nen, mau=mau_chu, vien=mau_chu)
    face = _vua((0.18, 0.11), TY_LE_LED, 0.012)
    _mat(g, ten + "_mat", anh, (0, -0.0075, -0.012), (face[0], face[1]), phat_sang=1.4)
    _k(g, ten + "_lo", (0, -0.0035, 0.0445), (0.022, 0.022, 0.016), "#4B5563", rot=(math.pi / 2, 0, 0), kind="cyl")
    return g


# ------------------------------------------------------------ 3. biển bối cảnh
def bien_boi_canh(ten, chu, vi_tri, co=(2.2, 0.52), nen=None, mau=None, vien=None, xoay_z=0.0):
    """Biển chữ Việt to cho set Phố / Trường / Sân (xem CHU_SET). Khung viền màu `vien` dày 0,05 m, 4 đinh tán ở góc.
    Màu: tham số truyền vào > MAU_BIEN[chu] (bản sắc riêng từng biển) > MAU_BIEN_MAC_DINH (xanh navy, chữ và viền trắng).
    vi_tri = tâm biển; co = kích thước cả khung."""
    m = dict(MAU_BIEN_MAC_DINH)
    m.update(MAU_BIEN.get(chu, {}))
    m.update({k: v for k, v in (("nen", nen), ("mau", mau), ("vien", vien)) if v})
    g = _goc(ten, vi_tri, xoay_z)
    g["loai"] = "bien_boi_canh"
    _bien(g, ten, chu, (0, 0, 0), co, m["nen"], m["mau"], m["vien"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            _k(g, ten + "_dinh", (sx * (co[0] / 2 - 0.03), -0.0275, sz * (co[1] / 2 - 0.03)), (0.026, 0.012, 0.026), "#3A3F4A",
               rot=(math.pi / 2, 0, 0), kind="cyl")
    return g


# ------------------------------------------------------------ 4. hộp bốc thăm
def hop_boc_tham(ten, vi_tri, xoay_z=0.0):
    """Hộp bốc thăm khối vuông 0,36 m: thân đỏ, nắp vàng có khe hở ở giữa, mặt trước dán chữ BỐC THĂM.
    vi_tri = tâm ĐÁY (z là mặt sàn)."""
    g = _goc(ten, vi_tri, xoay_z)
    g["loai"] = "hop_boc_tham"
    _k(g, ten + "_than", (0, 0, 0.15), (0.36, 0.36, 0.30), "#C93A2B")
    _k(g, ten + "_long_khe", (0, 0, 0.3025), (0.36, 0.05, 0.005), "#14161C")          # đáy khe tối nhìn xuyên xuống
    for dy in (-1, 1):
        _k(g, ten + "_nap", (0, dy * 0.1025, 0.32), (0.36, 0.155, 0.04), "#F2C23A")   # hai nửa nắp chừa khe 0,05 m
    # tấm chữ phủ 85% bề ngang mặt trước, đồng bộ màu với biển "BỐC THĂM TRÚNG LỚN" (kiểu "led" tỷ lệ 2:1 cho chữ cao hơn)
    anh = bien_hieu.dam_bao("led", chu="BỐC THĂM", nen="#C81E1E", mau="#FFE066", vien="#F59E0B")
    _mat(g, ten + "_chu", anh, (0, -0.1815, 0.15), (0.36 * 0.85, 0.36 * 0.85 / TY_LE_LED))
    return g


# ------------------------------------------------------------ 5. bảng xếp hạng đứng
def bang_xep_hang_dung(ten, vi_tri, xoay_z=0.0):
    """Bảng đứng cao 1,85 m rộng 1,25 m, hai chân chạm z = vi_tri[2]: biển "BẢNG XẾP HẠNG MAY MẮN" ở trên,
    thân bảng có 3 hàng LED nhỏ hiển thị 99 / 88 / 01. vi_tri = giữa hai chân, z = mặt sàn."""
    g = _goc(ten, vi_tri, xoay_z)
    g["loai"] = "bang_xep_hang_dung"
    for sx in (-1, 1):
        _k(g, ten + "_chan", (sx * 0.55, 0.0, 0.90), (0.08, 0.08, 1.80), "#8A5530")
        _k(g, ten + "_de", (sx * 0.55, 0.0, 0.02), (0.10, 0.46, 0.04), "#6E4122")       # đế ngang, đáy đúng z = 0
    _k(g, ten + "_than", (0, 0, 1.16), (1.25, 0.05, 0.68), "#F5EBD0")
    for dz in (0.82, 1.50):
        _k(g, ten + "_vien", (0, -0.0275, dz), (1.25, 0.005, 0.03), "#8A5530")
    _bien(g, ten + "_dau", "BẢNG XẾP HẠNG MAY MẮN", (0, 0, 1.68), (1.25, 0.32), "#1E3A5F", "#FFF8E7", "#E6A92E", day=0.06)
    hang = (("99", 1.37, "#FFD43B"), ("88", 1.16, "#C9CED6"), ("01", 0.95, "#C98A45"))     # vàng, bạc, đồng
    for so, z, huy in hang:
        _k(g, ten + "_hang", (-0.1975, -0.031, z), (0.735, 0.012, 0.17), "#FFF8E7")
        _k(g, ten + "_huy", (-0.47, -0.0395, z), (0.13, 0.13, 0.012), huy, rot=(math.pi / 2, 0, 0), kind="cyl")
        _k(g, ten + "_ten", (-0.10, -0.0385, z), (0.42, 0.01, 0.05), "#D9CBAA")            # thanh giữ chỗ tên
        _led(g, ten + "_led" + so, so, (0.36, -0.04, z), (0.34, 0.17), le=0.015)
    return g


# ------------------------------------------------------------ tự kiểm
def _hop_bao(goc):
    """Hộp bao thế giới (min, max) của mọi lưới con."""
    bpy.context.view_layer.update()
    xs = [o.matrix_world @ Vector(c) for o in goc.children_recursive if o.type == "MESH" for c in o.bound_box]
    return ((min(p.x for p in xs), min(p.y for p in xs), min(p.z for p in xs)),
            (max(p.x for p in xs), max(p.y for p in xs), max(p.z for p in xs)))


def _giao(a, b, le=0.0):
    return all(a[1][i] + le > b[0][i] and b[1][i] + le > a[0][i] for i in range(3))


def _tu_kiem(ra):
    import anh_sang_ro as AS
    nen.khoi_tao()
    nen.vat("san_thu", "cube", (0, 3, -0.1), (40, 26, 0.2), rgb=pho.hx("#CFC6AE"), rough=0.7)
    nen.vat("tuong_thu", "cube", (0, 6.5, 3.0), (40, 0.2, 7.0), rgb=pho.hx("#F4EEDD"), rough=0.8)
    AS.ap_dung("NGAY_SANG", cuong_do=0.9, goc_nang=(205, 48))
    AS.cau_hinh_render((1920, 1080), 32, exposure=0.2)

    def be(ten, x, y, cao):                         # bệ thử: cột nhỏ + đế (chỉ có ở sân khấu thử)
        nen.vat(ten + "_cot", "cube", (x, y, cao / 2), (0.06, 0.06, cao), rgb=pho.hx("#9AA3AE"), rough=0.5)
        nen.vat(ten + "_de", "cube", (x, y, 0.02), (0.34, 0.34, 0.04), rgb=pho.hx("#9AA3AE"), rough=0.5)

    do = []
    # hai hàng biển trên tường sau (y = 6,3): 8 biển của 3 set
    bien = [(c, "pho") for c in CHU_SET["pho"]] + [(c, "truong") for c in CHU_SET["truong"]] + [(c, "san") for c in CHU_SET["san"]]
    for i, (chu, _) in enumerate(bien):
        hang, cot = divmod(i, 4)
        x, z = -3.75 + cot * 2.5, (4.3, 3.5)[hang]
        do.append(bien_boi_canh("bien_%02d" % i, chu, (x, 6.35, z)))
    # bảng xếp hạng giữa, hộp bốc thăm, thẻ may mắn
    do.append(bang_xep_hang_dung("bxh", (0.0, 3.6, 0.0)))
    do.append(hop_boc_tham("hop", (-1.2, -0.2, 0.0)))
    do.append(hop_boc_tham("hop2", (1.2, -0.2, 0.0), xoay_z=math.radians(-14)))
    be("be_the1", -0.7, -1.0, 1.14)
    be("be_the2", 0.7, -1.0, 1.14)
    do.append(the_may_man("the_88", "88", (-0.7, -1.0, 1.2)))
    do.append(the_may_man("the_01", "01", (0.7, -1.0, 1.2), mau_chu="#FF3B1F"))
    # sáu bảng điểm nổi trên bệ, hai nhóm hai bên bảng xếp hạng
    for i, (so, x) in enumerate(zip(("01", "88", "92", "99", "100", "ĐỔI ĐIỂM"), (-3.7, -2.95, -2.2, 2.2, 2.95, 3.7))):
        be("be_led%d" % i, x, 2.5, 1.03)
        do.append(bang_diem_noi("diem_%s" % so, so, (x, 2.5, 1.2), xoay_z=0.0))

    # kiểm: không giao nhau; chân bảng chạm z = 0
    hop = [(o.name, _hop_bao(o)) for o in do]
    cham = [(a, b) for i, (a, ba) in enumerate(hop) for b, bb in hop[i + 1:] if _giao(ba, bb)]
    chan_z = min((o.matrix_world @ Vector(c)).z for o in bpy.data.objects
                 if o.type == "MESH" and (o.name.startswith("bxh_chan") or o.name.startswith("bxh_de")) for c in o.bound_box)
    print("KIEM_CHAM_NHAU", cham or "khong")
    print("KIEM_CHAN_BANG_Z", round(chan_z, 4))

    sc = nen.SC
    cd = bpy.data.cameras.new("cam_thu")
    cd.sensor_fit, cd.sensor_height, cd.lens, cd.clip_end = "VERTICAL", 36.0, 62.0, 200.0
    cd.dof.use_dof = False
    cam = bpy.data.objects.new("cam_thu", cd)
    sc.collection.objects.link(cam)
    cam.location = (0.0, -7.2, 2.75)
    cam.rotation_euler = (Vector((0.0, 3.2, 1.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    os.makedirs(os.path.dirname(ra), exist_ok=True)
    sc.render.filepath = ra
    bpy.ops.render.render(write_still=True)
    print("ANH", ra, os.path.getsize(ra), "byte", sc.render.resolution_x, "x", sc.render.resolution_y)


if __name__ == "__main__":
    mac_dinh = r"C:\Projects\kenh-duongroblox2-out\tap3-diem-may-man\bang-dao-cu-tap3.jpg"
    _tu_kiem(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv and sys.argv.index("--") + 1 < len(sys.argv) else mac_dinh)
