"""Tập 3 "Điểm May Mắn 01", SET 2: SÂN TRƯỚC + HÀNH LANG TẦNG TRỆT TRƯỜNG THCS BÌNH MINH (tap3_truong.blend).
Trường 3 tầng dài 30 m, mặt tiền ở y = 0 quay -Y; hành lang tầng trệt sâu 2,7 m có hàng cột y = -2,5 (mái hành lang là sàn ban công tầng 2);
sân trường y = -24..-2,7. Bảng xếp hạng đứng ở giữa sân trước cửa chính, cửa lớp 8A ở x = 4,5.

blender -b --factory-startup --python-exit-code 1 -P tap3_set_truong.py -- [--ra <.blend>] [--luoi <ảnh.jpg>] [--ghi-de] [--khong-render] [--cam Cam_Test_02]
Không ghi đè .blend đã có (giữ góc máy chủ sở hữu đã chỉnh) trừ khi có --ghi-de.
Ánh sáng NGAY_SANG (anh_sang_ro, AgX Punchy + exposure khoá cứng); cảnh bằng do_canh_hien_dai + vat_lieu_ro; biển/bảng bằng tap3_dao_cu; người bằng tap3_chung.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

import bpy
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import actions_ro
import anh_sang_ro as AS
import check_intersect
import check_safe_frame
import chinh_rig_ro
import do_canh_hien_dai as DCH
import lookdev_ro
import nen
import tap3_chung as chung
import tap3_dao_cu as DC
import tap3_set_pho as SP                      # dùng lại go/son/hop/dinh_dau/MA_GHEP (module chỉ chạy dựng khi gọi main)
import vat_lieu_ro as VL
import ve_trang_phuc
from dien_xuat import dien

OUT = r"C:\Projects\kenh-duongroblox2-out\tap3-diem-may-man"
XR, Y_SAN, TANG, H = 15.0, 24.0, 3, 3.2        # nửa bề dài, độ dài sân, số tầng, cao một tầng
HL = 2.7                                       # chiều sâu hành lang
BXH = (0.0, -5.2)                              # bảng xếp hạng đứng (x, y), mặt quay -Y
CUA_8A = 4.5
hop, go, son = SP.hop, SP.go, SP.son
_m = DCH._m

# (tên máy: (vị trí, điểm nhìn, tiêu cự mm, [người cần kiểm khung an toàn]))
MAY = {
    "Cam_Test_01": ((0.0, -18.5, 2.4), (0.0, 0.0, 3.5), 32, ["duong"]),         # toàn cảnh mặt tiền, biển trường, bảng xếp hạng nhỏ ở sân
    "Cam_Test_02": ((0.0, -12.2, 1.4), (0.0, -5.6, 1.45), 30, ["duong", "minh"]),   # trung cận trước bảng xếp hạng
    "Cam_Test_03": ((0.2, -12.4, 0.25), (0.0, -6.6, 1.3), 28, ["duong", "minh"]),   # góc thấp hai người kiểu Rô
    "Cam_Test_04": ((-0.6, -1.55, 1.35), (4.6, -1.2, 1.25), 30, ["ban2", "ban3"]),    # dọc hành lang tới cửa lớp 8A
}


def tuong_den_dat():
    """Nền sân, đường dẫn vào cửa chính, sàn hành lang, tường rào hai bên."""
    s = (90, 80, 0.4)
    hop("nen_dat", (0, -10, -0.5), s, _m(VL.da_cong_trinh, mau="#B9B4A6", mau2="#9A9588", bump=0.1, ti_le=tuple(v * 0.3 for v in s)))
    s = (2 * XR + 2, Y_SAN - HL, 0.2)
    hop("nen_san", (0, -(HL + Y_SAN) / 2, -0.1), s, _m(VL.da_lat, mau="#CFC9B8", mau2="#BDB7A5", vua="#8E897B", bump=0.15, ti_le=tuple(v * 0.5 for v in s)))
    s = (3.4, Y_SAN - HL, 0.04)
    hop("nen_loi_vao", (0, -(HL + Y_SAN) / 2, 0.01), s, _m(VL.da_lat, mau="#8FB3D4", mau2="#7AA0C4", vua="#587BA0", bump=0.12, ti_le=tuple(v * 0.6 for v in s)))
    s = (2 * XR + 2, HL, 0.2)
    hop("nen_hanh_lang", (0, -HL / 2, -0.1), s, _m(VL.da_lat, mau="#EBE3CF", mau2="#DDD3BB", vua="#A39B86", bump=0.12, ti_le=tuple(v * 0.7 for v in s)))
    for sx in (-1, 1):                                                              # tường rào hai bên sân
        sz = (0.4, Y_SAN + 6, 3.2)
        hop("nen_rao", (sx * (XR + 1.0), -(Y_SAN - 6) / 2, 1.6), sz, _m(VL.da_cong_trinh, mau="#E9DFC9", mau2="#CFC3A8", bump=0.1, ti_le=sz))
        for y in range(-22, 0, 4):
            sc_ = (0.5, 0.5, 3.5)
            hop("nen_rao_tru", (sx * (XR + 1.0), y, 1.75), sc_, _m(VL.da_cong_trinh, mau="#C9603A", mau2="#A94E2C", bump=0.12, ti_le=sc_))
    sz = (2 * XR + 2.4, 0.4, 2.4)
    hop("nen_rao", (0, -Y_SAN - 0.2, 1.2), sz, _m(VL.da_cong_trinh, mau="#E9DFC9", mau2="#CFC3A8", bump=0.1, ti_le=sz))


def toa_nha():
    """Thân trường 3 tầng + mặt tiền gạch chân, mái hành lang, cột, cửa, cửa sổ kính bóng, ban công tầng 2, biển."""
    cao = TANG * H
    rong = 2 * XR
    s = (rong, 10.0, cao)
    hop("nha_truong_than", (0, 5.0, cao / 2), s, _m(VL.da_cong_trinh, mau="#FBE79A", mau2="#EAD47E", bump=0.1, ti_le=s))
    sg = (rong, 0.06, 1.1)
    hop("nha_truong_chan_gach", (0, -0.03, 0.55), sg, _m(VL.gach, mau="#C8553D", vua="#D9CDB8", bump=0.22, xoay=(-math.pi / 2, 0, 0), ti_le=tuple(v * 1.2 for v in sg)))
    xanh = _m(VL.da_cong_trinh, mau="#2E6FB5", mau2="#255C97", bump=0.06, ti_le=(1, 1, 1))
    trang = _m(VL.da_cong_trinh, mau="#F4EFE4", mau2="#E6D8B8", bump=0.06, ti_le=(1, 1, 1))
    hop("nha_truong_mai", (0, 0.1, cao + 0.3), (rong + 0.6, 1.0, 0.6), xanh)
    hop("nha_truong_gio", (0, -0.05, H * 2 + 0.0), (rong + 0.1, 0.2, 0.22), trang)
    # hành lang: sàn tầng 2 (mái hành lang), hàng cột, lan can ban công
    hop("nha_hl_mai", (0, -HL / 2, H + 0.1), (rong + 0.4, HL + 0.2, 0.2), _m(VL.da_lat, mau="#F1EBDA", mau2="#E4DCC6", vua="#B9B09A", bump=0.08, ti_le=(rong * 0.5, HL * 0.5, 1)))
    hop("nha_hl_ria", (0, -HL - 0.08, H + 0.02), (rong + 0.4, 0.18, 0.5), xanh)
    kl = _m(VL.ong_kim_loai, mau="#2E6FB5")
    for x in range(-12, 13, 3):
        hop("cot_hl", (x - 1.5 + 1.5, -HL + 0.2, H / 2), (0.36, 0.36, H), trang)
    wood = go("#B9763B")
    hop("nha_hl_rao_tay", (0, -HL, H + 0.2 + 1.0), (rong, 0.07, 0.08), wood)
    for i in range(int(rong / 0.5) + 1):
        hop("nha_hl_rao_cot", (-XR + i * 0.5, -HL, H + 0.2 + 0.5), (0.05, 0.05, 0.95), wood)
    # cửa sổ tầng 2, 3 (chừa giữa cho biển trường)
    khung = _m(VL.da_cong_trinh, mau="#F4EFE4", mau2="#E6D8B8", bump=0.06, ti_le=(1, 1, 1))
    kinh = _m(VL.kinh_bong, mau="#3F7FBF")
    for t in range(1, TANG):
        for k in range(-5, 6):
            x = k * 2.7
            if abs(x) < 4.0:
                continue
            zc = t * H + 1.85
            hop("nha_cs_khung", (x, -0.04, zc), (1.7, 0.08, 1.55), khung)
            hop("nha_cs_kinh", (x, -0.09, zc), (1.5, 0.04, 1.35), kinh)
            hop("nha_cs_bec", (x, -0.10, zc - 0.82), (1.9, 0.16, 0.09), khung)
    # tầng trệt: cửa chính giữa, 4 cửa lớp, cửa sổ lớp, bảng tin
    for x in (-10.5, -4.5, 4.5, 10.5):
        hop("nha_cua_khung", (x, -0.04, 1.2), (1.3, 0.08, 2.4), khung)
        hop("nha_cua", (x, -0.09, 1.15), (1.1, 0.05, 2.25), go("#2E7D8C"))
        hop("nha_cua_kinh", (x, -0.125, 1.75), (0.7, 0.03, 0.8), kinh)
    hop("nha_cuachinh_khung", (0, -0.04, 1.35), (2.7, 0.1, 2.7), khung)
    for dx in (-0.6, 0.6):
        hop("nha_cuachinh", (dx, -0.1, 1.25), (1.1, 0.05, 2.5), go("#7C3A16"))
        hop("nha_cuachinh_kinh", (dx, -0.135, 1.65), (0.8, 0.03, 1.2), kinh)
    for x in (-13.5, -7.5, 7.5, 13.5):
        hop("nha_cs_khung", (x, -0.04, 1.75), (2.0, 0.08, 1.5), khung)
        hop("nha_cs_kinh", (x, -0.09, 1.75), (1.8, 0.04, 1.3), kinh)
        hop("nha_cs_bec", (x, -0.10, 0.95), (2.2, 0.16, 0.09), khung)
    for x, mau in ((-2.4, "#F2557A"), (2.4, "#FFD54A"), (-6.0, "#5CD6FF"), (6.0, "#9BE564"), (-12.0, "#FF8A3D"), (12.0, "#F2557A")):
        hop("nha_bang_tin", (x, -0.06, 1.55), (0.9, 0.06, 1.1), go("#C98A45"))
        for i, (dx, dz) in enumerate(((-0.2, 0.25), (0.2, 0.2), (-0.1, -0.2), (0.22, -0.18))):
            hop("nha_giay_tin", (x + dx, -0.1, 1.55 + dz), (0.28, 0.02, 0.32), son(("#FFFFFF", mau, "#FFF4DE", "#FFFFFF")[i]), rot=(0, 0, 0.12 * (i - 1.5)))
    # biển: TRƯỜNG THCS BÌNH MINH giữa mặt tiền tầng 3, LỚP 8A trên cửa lớp, cờ
    DC.bien_boi_canh("cot_bien_truong", "TRƯỜNG THCS BÌNH MINH", (0, -0.12, 2 * H + 1.85), co=(7.4, 1.35))
    DC.bien_boi_canh("cot_bien_lop8a", "LỚP 8A", (CUA_8A, -0.14, 2.82), co=(1.5, 0.42))
    km = _m(VL.ong_kim_loai, mau="#9AA3AE")
    hop("cot_co", (8.0, -9.0, 4.5), (0.12, 0.12, 9.0), km, kind="cyl")
    hop("cot_co_de", (8.0, -9.0, 0.1), (0.5, 0.5, 0.2), trang)
    hop("cot_co_la", (8.7, -9.0, 8.1), (1.4, 0.03, 0.9), _m(VL.da_cong_trinh, mau="#D62828", mau2="#B81E1E", bump=0.03, ti_le=(1, 1, 1)))
    hop("cot_co_sao", (8.7, -9.025, 8.1), (0.4, 0.02, 0.4), _m(VL.da_cong_trinh, mau="#FFD43B", mau2="#E5B52E", bump=0.03, ti_le=(1, 1, 1)), rot=(0, 0, 0.79))


def do_san():
    for x, y, to in ((-12.5, -8.0, 0.9), (12.5, -12.0, 0.9), (-12.5, -16.0, 0.85), (12.5, -19.5, 0.85), (-6.5, -21.0, 0.8), (6.5, -21.0, 0.8)):
        DCH.cay_pho(x, y, to)
    for x, y, h in ((-3.2, -3.6, "#F2557A"), (3.2, -3.6, "#FFD54A"), (-1.9, -14.0, "#FF8A3D"), (1.9, -14.0, "#F2557A"), (-12.0, -3.8, "#FFD54A"), (12.0, -3.8, "#F2557A")):
        DCH.cum_do_via_he((x, y, 0), "chau_cay", mau=h)
    DCH.cum_do_via_he((-8.0, -5.5, 0), "ban_ghe", mau="#F2B01E")
    DCH.cum_do_via_he((9.5, -6.5, 0), "ban_ghe", mau="#38BDF8")
    DCH.cum_do_via_he((-7.5, -3.9, 0), "thung_rac")
    DCH.cum_do_via_he((7.5, -3.9, 0), "thung_rac")
    for x in (-4.0, 4.0):
        hop("cot_bong", (x, -16.0, 1.6), (0.10, 0.10, 3.2), _m(VL.ong_kim_loai, mau="#2F3B4A"), kind="cyl")
    DC.bang_xep_hang_dung("bxh", (BXH[0], BXH[1], 0.0), xoay_z=0.0)


def nhan_vat():
    cac = {}
    ke = [
        ("duong", (-1.3, -6.7, 0.0), -0.85, "chi_tay", 0.6, "ngac_nhien", dict(phu_kien=())),    # chỉ tay lên bảng, hơi ngạc nhiên
        ("minh", (1.3, -6.6, 0.0), 0.85, "dung_tho", 0.8, "quyet_tam", {}),
        ("ban1", (-3.3, -6.1, 0.0), -0.6, "dung_noi", 0.5, "cuoi_lon", {}),
        ("ban2", (2.4, -1.9, 0.0), -0.93, "dung_tho", 0.4, "cuoi_nua", {}),                # hành lang, cạnh cửa 8A
        ("ban3", (4.0, -0.7, 0.0), 2.21, "cui_nhin", 0.7, "to_mo", {}),
    ]
    for kh, vt, hg, hd, t, mat, ghi in ke:
        cac[kh] = (chung.nguoi(kh, vt, hg, **ghi), hd, t, mat)
    lookdev_ro.min_nhua([n.goc for n, *_ in cac.values()])
    for kh, (n, hd, t, mat) in cac.items():
        dien(n.goc, n.ma, mat, giu_dang=True)
        actions_ro.ap_dang(n.goc, actions_ro.dang(hd, t))
        chinh_rig_ro.cham_dat(n.goc, 0.0)
    return {kh: v[0] for kh, v in cac.items()}


def bang_diem(nv):
    """LED 01 / 88 / 92 cách đỉnh tóc 0,22 m, mặt chính quay về phía -Y (các máy sân), mặt sau quay +Y."""
    for kh, so in (("duong", "01"), ("minh", "88"), ("ban1", "92")):
        n = nv[kh]
        vt = (n.goc.location.x, n.goc.location.y, SP.dinh_dau(n.goc) + 0.34)
        DC.bang_diem_noi("so_led_" + kh, so, vt, xoay_z=0.0)
        DC.bang_diem_noi("so_led_" + kh + "_sau", so, vt, xoay_z=math.pi)


def may_quay():
    col = bpy.data.collections.new("Cameras")
    nen.SC.collection.children.link(col)
    for ten, (vt, dich, lens, _) in MAY.items():
        cd = bpy.data.cameras.new(ten)
        cd.sensor_fit, cd.sensor_height, cd.lens = "VERTICAL", 36.0, lens
        cd.clip_start, cd.clip_end = 0.05, 200.0
        cd.dof.use_dof = False
        o = bpy.data.objects.new(ten, cd)
        col.objects.link(o)
        o.location = vt
        o.rotation_euler = (Vector(dich) - Vector(vt)).to_track_quat("-Z", "Y").to_euler()
    nen.SC.camera = bpy.data.objects["Cam_Test_01"]


def kiem(nv):
    bo = check_intersect.BoKiemGiaoCat(nen.SC)
    loi = []
    for ten in MAY:
        loi += [(ten,) + tuple(map(str, x)) for x in bo.kiem_khung(dict(nv), cam=bpy.data.objects[ten])]
    kq = sorted({x[1:] for x in loi})
    print("KIEM_INTERSECT cap_loi=%d" % len(kq), flush=True)
    for x in kq[:20]:
        print("    giao", x, flush=True)
    loi_kd = 0
    for ten, (_, _, _, ai) in MAY.items():
        cam = bpy.data.objects[ten]
        for vai in ai:
            r = check_safe_frame.kiem_khung_an_toan(nen.SC, cam, nv, vai, ten, ngoai_le=None)
            print("SAFE_FRAME %s %s %s %s head=%s face=%s" % (ten, vai, r["muc"], ",".join(r["ly_do"]), r["head_uv"], r["face_uv"]), flush=True)
            loi_kd += r["muc"] == "ERROR"
    print("KIEM_SAFE_FRAME error=%d" % loi_kd, flush=True)
    return len(kq), loi_kd


def render_luoi(ra_luoi, thu_muc, chi_cam=None):
    sc = nen.SC
    sc.render.image_settings.file_format = "PNG"
    ds = []
    for ten in (chi_cam.split(",") if chi_cam else MAY):
        sc.camera = bpy.data.objects[ten]
        sc.render.filepath = os.path.join(thu_muc, ten + ".png")
        bpy.ops.render.render(write_still=True)
        ds.append(sc.render.filepath)
        print("RENDER", sc.render.filepath, flush=True)
    if chi_cam:
        return
    r = subprocess.run([ve_trang_phuc.tim_python_pillow(), "-c", SP.MA_GHEP, json.dumps([ds, ra_luoi, list(MAY)])], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError("ghép lưới lỗi: " + r.stderr[-800:])
    print("LUOI", ra_luoi, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ra", default=os.path.join(OUT, "tap3_truong.blend"))
    p.add_argument("--luoi", default=os.path.join(OUT, "luoi-set-truong-tap3.jpg"))
    p.add_argument("--ghi-de", action="store_true")
    p.add_argument("--khong-render", action="store_true")
    p.add_argument("--cam", default=None, help="chỉ render các máy này, không ghép lưới, không lưu .blend")
    p.add_argument("--sat", type=float, default=1.15)
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    ra = os.path.abspath(a.ra)
    if os.path.exists(ra) and not a.ghi_de and not a.cam:
        raise SystemExit("đã có %s (có thể chứa góc máy đã chỉnh). Thêm --ghi-de nếu muốn dựng lại." % ra)
    nen.khoi_tao()
    tuong_den_dat()
    toa_nha()
    do_san()
    nv = nhan_vat()
    bang_diem(nv)
    AS.ap_dung("NGAY_SANG", goc_nang=(-40, 38))
    may_quay()
    AS.cau_hinh_render((540, 960), 24, scene=nen.SC)
    for g in bpy.data.node_groups:
        for nd in g.nodes:
            if nd.bl_idname == "CompositorNodeHueSat":
                nd.inputs["Saturation"].default_value = a.sat
    nen.SC.view_layers[0].eevee.ambient_occlusion_distance = 1.0
    bpy.context.view_layer.update()
    kiem(nv)
    if not a.cam:
        os.makedirs(os.path.dirname(ra), exist_ok=True)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=ra)
        print("DA_LUU", ra, flush=True)
    if not a.khong_render:
        render_luoi(os.path.abspath(a.luoi), tempfile.mkdtemp(prefix="set_truong_"), a.cam)


if __name__ == "__main__":
    main()
