"""Lớp làm đẹp sau cùng của thế giới: núi hai lớp có sương xa, mặt hồ gợn, mây mềm, tán cây nhiều khối, cỏ hoang tự nhiên,
đồ trên mái và biển hiệu nhà phố, sân trụ sở, trang trí ba phòng (ốp tường, dầm trần, đèn thả, sa bàn, bàn làm việc).
Vật thêm vào bãi cỏ được ghi vào tg.CO để ẩn đúng lúc như cỏ cũ (cảnh con đường cũ và lối nhìn C36)."""
import math
import random

import bpy

import nen
import the_gioi as tg
from nen import vat, thanh, chu

H = tg.hx


def them(chua):
    rnd = random.Random(77)
    _nui_va_ho(rnd)
    _may(rnd)
    _tan_cay(rnd)
    _co_hoang(rnd)
    _mai_va_bien(chua, rnd)
    _san_tru_so(rnd)
    _noi_that(rnd)
    for khoa, o in tg.DEN.items():       # đèn chính hạ dưới dầm trần để không bị dầm che, bù sáng cho ốp tường tối
        o.location.z = 4.12
        o.data.energy *= {"T": 1.45, "K": 1.05, "B": 1.4}[khoa]


def _doi_mau(o, rgb, kieu=None, emit=0.0, rough=0.9):
    o.material_slots[0].material = nen.mat(rgb, rough, emit, 1.0, kieu)


def _nui_va_ho(rnd):
    for o in list(bpy.data.objects):
        if o.name.startswith("doi"):
            _doi_mau(o, rnd.choice([H("#3F8A4A"), H("#4B9650"), H("#357C48")]), "co")
        elif o.name == "ho":
            _doi_mau(o, H("#2F86C4"), "nuoc", rough=0.8)
    # dãy núi xa nhạt màu dần (sương xa) để có chiều sâu
    for vong, (r0, cao, mau, sang, n) in enumerate(((430, 105, H("#6F9FB0"), 0.12, 26), (560, 150, H("#9CC3D8"), 0.26, 22))):
        for i in range(n):
            a = i * 2 * math.pi / n + vong * 0.13 + rnd.uniform(-.05, .05)
            r = r0 + rnd.uniform(-25, 25)
            h = cao * rnd.uniform(0.65, 1.2)
            w = rnd.uniform(150, 220)
            vat("nui_xa", "cone", (r * math.cos(a), r * math.sin(a) + 60, h / 2 - 2), (w, w, h), rgb=mau, ntap="dat", emit=sang)


def _may(rnd):
    for o in list(bpy.data.objects):
        if o.name.startswith("may_trang"):
            bpy.data.objects.remove(o, do_unlink=True)
    for k in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(200, 380)
        x, y, z = r * math.cos(a), r * math.sin(a) + 40, rnd.uniform(75, 150)
        huong = a + math.pi / 2
        dai = rnd.randint(5, 8)
        for i in range(dai):
            u = (i - dai / 2) * 8.5
            to = 1.0 - abs(i - dai / 2) / dai
            s = (13 + 17 * to) * rnd.uniform(0.85, 1.15)
            vat("may_mem", "cau", (x + math.cos(huong) * u, y + math.sin(huong) * u, z + s * 0.12 * to), (s, s, s * 0.52),
                rgb=(.98, .99, 1.0), ntap="dat", emit=0.62)
        vat("may_day", "cau", (x, y, z - 2.5), (dai * 8.0, dai * 4.5, 7.0), rgb=(.93, .95, .99), ntap="dat", emit=0.55)


def _tan_cay(rnd):
    """Mỗi tán cây thêm 3-4 khối lá con sáng tối khác nhau, gắn vào tán chính nên lay cùng."""
    mau = [H("#4FAE3A"), H("#2F8A2E"), H("#67BD3C"), H("#237812")]
    for o in list(tg.CAY):
        n = rnd.randint(3, 4)
        goc = rnd.uniform(0, 6.28)
        for k in range(n):
            a = goc + k * 2 * math.pi / n
            s = rnd.uniform(0.52, 0.72)
            vat("tan_phu", "ico2", (math.cos(a) * 0.34, math.sin(a) * 0.34, rnd.uniform(-.08, .22)), (s, s, s * 0.95),
                rgb=rnd.choice(mau), cha=o, ntap="cay", kieu=None)
        vat("tan_dinh", "ico2", (0.02, 0.0, 0.36), (0.55, 0.55, 0.5), rgb=H("#7CC943"), cha=o, ntap="cay")


def _vao_bai(o, x, y):
    o["_gx"], o["_gy"] = x, y
    tg.CO.insert(0, o)


def _co_hoang(rnd):
    """Bãi cỏ um tùm: lá khô vàng, bông cỏ lau, hoa dại, mảng cỏ thấp phủ đất."""
    def trong_tram(x, y):
        return -37.6 < x < -31.4 and 37.8 < y < 44.2
    for i in range(420):          # mảng cỏ thấp phủ kín mặt đất
        x, y = rnd.uniform(-45.5, -14.5), rnd.uniform(37.6, 66)
        if trong_tram(x, y):
            continue
        s = rnd.uniform(0.45, 1.0)
        _vao_bai(vat("co_thap", "ico2", (x, y, 0.03), (s, s * 0.8, rnd.uniform(0.12, 0.26)), (0, 0, rnd.uniform(0, 3)),
                     rgb=rnd.choice([H("#3A9A1E"), H("#55A82A"), H("#2C8015"), H("#7DB032")]), ntap="co"), x, y)
    for i in range(170):          # cụm lá khô vàng
        x, y = rnd.uniform(-45.5, -14.5), rnd.uniform(38, 66)
        if trong_tram(x, y):
            continue
        mau = rnd.choice([H("#C9B84A"), H("#A9A53A"), H("#D8C766")])
        for k in range(4):
            a = rnd.uniform(0, 6.28)
            hh = rnd.uniform(0.45, 0.95)
            _vao_bai(vat("co_kho", "pyr", (x + math.cos(a) * .07, y + math.sin(a) * .07, hh / 2), (0.05, 0.025, hh),
                         (-0.35 * math.sin(a), 0.35 * math.cos(a), a), rgb=mau, ntap="co"), x, y)
    for i in range(230):          # bông lau trắng và hoa dại
        x, y = rnd.uniform(-45.5, -14.5), rnd.uniform(38, 66)
        if trong_tram(x, y):
            continue
        if i % 2:
            hh = rnd.uniform(0.7, 1.15)
            _vao_bai(vat("lau_than", "cube", (x, y, hh / 2), (0.018, 0.018, hh), rgb=H("#8FA04A"), ntap="co"), x, y)
            _vao_bai(vat("lau_bong", "ico2", (x, y, hh + 0.07), (0.09, 0.09, 0.24), rgb=H("#EFE6C8"), ntap="co"), x, y)
        else:
            hh = rnd.uniform(0.25, 0.5)
            _vao_bai(vat("hoa_than", "cube", (x, y, hh / 2), (0.015, 0.015, hh), rgb=H("#4E8F22"), ntap="co"), x, y)
            _vao_bai(vat("hoa_dai", "ico2", (x, y, hh + 0.03), (0.12, 0.12, 0.08),
                         rgb=rnd.choice([H("#FFFFFF"), H("#F7D32B"), H("#E58AD0")]), ntap="co"), x, y)


def _mai_va_bien(chua, rnd):
    """Bồn nước inox, ống khói, cục nóng máy lạnh; biển hiệu quán trên nhà mặt phố."""
    ten_quan = ["TẠP HOÁ", "PHỞ BÒ", "CÀ PHÊ", "SỬA XE", "BÁNH MÌ", "THUỐC TÂY", "CHÈ NGON", "MAY ĐO", "HIỆU SÁCH", "CƠM TẤM"]
    nen_bien = [H("#C8321F"), H("#1F6FAE"), H("#2E7D46"), H("#E0901B")]
    k_bien = 0
    for ten, cx, cy, w, d, h in list(tg.NHA_DS):
        if ten == "ts":
            continue
        r = rnd.random()
        if r < 0.30:        # bồn nước trên giá
            x, y = cx + w * 0.22, cy - d * 0.12
            for sx in (-.3, .3):
                vat("bon_chan", "cube", (x + sx, y, h + 1.25), (0.07, 0.07, 1.1), rgb=H("#5A626B"), ntap="nha")
            vat("bon_nuoc", "cyl", (x, y, h + 2.1), (0.85, 0.85, 0.95), rgb=H("#C9D3DC"), ntap="nha", rough=0.35)
            vat("bon_nap", "cone", (x, y, h + 2.7), (0.9, 0.9, 0.25), rgb=H("#9AA6B2"), ntap="nha", rough=0.35)
        elif r < 0.55:      # ống khói gạch
            vat("ong_khoi", "cube", (cx - w * 0.24, cy + d * 0.1, h + 1.35), (0.5, 0.5, 1.3), rgb=H("#A8513A"), ntap="nha", kieu="tuong")
            vat("ong_mu", "cube", (cx - w * 0.24, cy + d * 0.1, h + 2.05), (0.65, 0.65, 0.14), rgb=H("#6E3424"), ntap="nha")
        if ten.startswith("p") and k_bien < 18 and rnd.random() < 0.6:
            s = 1 if tg.S_y(cx) > cy else -1
            y = cy + s * (d / 2 + 0.12)
            mau = nen_bien[k_bien % 4]
            vat("bien_nen", "cube", (cx, y, 2.98), (min(w * 0.78, 3.6), 0.12, 0.55), rgb=mau, ntap="nha")
            chu(ten_quan[k_bien % len(ten_quan)], (cx, y + s * 0.075, 2.98), (math.pi / 2, 0, math.pi if s > 0 else 0), 0.30, (1, .97, .85), ntap="nha")
            k_bien += 1
        if rnd.random() < 0.35:
            vat("may_lanh", "cube", (cx + w / 2 + 0.14, cy + d * 0.22, 2.55), (0.28, 0.75, 0.45), rgb=H("#E8EAEC"), ntap="nha")


def _san_tru_so(rnd):
    """Sân trụ sở: ghế đá, giá dựng xe, bồn cây."""
    for x in (-41.8, -18.2):
        for y in (-7.2, -11.0):
            vat("bon_cay_san", "cube", (x, y, 0.25), (1.3, 1.3, 0.5), rgb=H("#B9B1A2"), ntap="nha")
            vat("cay_san", "ico2", (x, y, 0.95), (1.25, 1.25, 1.15), rgb=H("#3E9E33"), ntap="cay", kieu="co")
            for i in range(6):
                vat("hoa_san", "ico2", (x + rnd.uniform(-.55, .55), y + rnd.uniform(-.55, .55), 0.56), (.18, .18, .15),
                    rgb=rnd.choice([H("#F2557A"), H("#F7C52B")]), ntap="cay")


def _op_tuong(cx, cy, mau, vien):
    """Ốp tường cao 1,05 m quanh phòng 14x10 và nẹp trên."""
    for (px, py, sx, sy) in ((cx, cy + 4.985, 13.9, 0.025), (cx, cy - 4.985, 13.9, 0.025), (cx - 6.985, cy, 0.025, 9.9), (cx + 6.985, cy, 0.025, 9.9)):
        vat("op_tuong", "cube", (px, py, 0.55), (sx, sy, 0.95), rgb=mau, ntap="phong", kieu="go")
        vat("nep_tuong", "cube", (px, py, 1.06), (sx + 0.03, sy + 0.03, 0.08), rgb=vien, ntap="phong")


def _dam_va_den(cx, cy, mau_dam, mau_den, cho_den, nang_luong):
    for y in (-3.3, 0.0, 3.3):
        vat("dam_tran", "cube", (cx, cy + y, 4.40), (13.9, 0.28, 0.22), rgb=mau_dam, ntap="phong", kieu="go")
    for i, (dx, dy) in enumerate(cho_den):
        x, y = cx + dx, cy + dy
        vat("day_den", "cube", (x, y, 3.92), (0.025, 0.025, 0.95), rgb=(.1, .1, .1), ntap="phong")
        vat("chao_den", "cone", (x, y, 3.38), (0.75, 0.75, 0.38), rgb=H("#2E5E50"), ntap="phong")
        vat("bong", "cau", (x, y, 3.18), (0.24, 0.24, 0.2), rgb=H("#FFE3A6"), ntap="phong", emit=3.0)
        L = bpy.data.lights.new("den_tha", "POINT")
        L.energy = nang_luong
        L.color = mau_den
        L.shadow_soft_size = 0.2
        L.use_shadow = False
        o = bpy.data.objects.new("den_tha", L)
        nen.SC.collection.objects.link(o)
        o.location = (x, y, 3.0)


def _ghe_dau(x, y):
    vat("ghe_dau_mat", "cyl", (x, y, 0.46), (0.45, 0.45, 0.09), rgb=H("#8A5A32"), ntap="phong", kieu="go")
    vat("ghe_dau_chan", "cube", (x, y, 0.22), (0.12, 0.12, 0.42), rgb=H("#5A3A1E"), ntap="phong")


def _sa_ban(x, y, rnd):
    """Sa bàn thị trấn: bàn lớn có mô hình nhà, đường, hồ, cây."""
    vat("sb_chan", "cube", (x, y, 0.33), (1.9, 1.15, 0.66), rgb=H("#6E401C"), ntap="phong", kieu="go", chan=True)
    vat("sb_mat", "cube", (x, y, 0.71), (2.25, 1.45, 0.1), rgb=H("#8A5A32"), ntap="phong", kieu="go")
    vat("sb_co", "cube", (x, y, 0.775), (2.05, 1.27, 0.03), rgb=H("#7DBA4A"), ntap="phong")
    vat("sb_ho", "cube", (x + 0.2, y + 0.45, 0.80), (1.3, 0.28, 0.02), rgb=H("#4FA6DD"), ntap="phong", rough=0.2)
    vat("sb_duong", "cube", (x, y - 0.05, 0.80), (2.0, 0.11, 0.02), rgb=H("#5B626B"), ntap="phong")
    vat("sb_duong2", "cube", (x - 0.35, y, 0.801), (0.09, 1.2, 0.02), rgb=H("#5B626B"), ntap="phong")
    for i in range(26):
        px, py = x + rnd.uniform(-.92, .92), y + rnd.uniform(-.55, .22)
        if abs(py - (y - 0.05)) < 0.13 or abs(px - (x - 0.35)) < 0.12:
            continue
        s = rnd.uniform(.09, .15)
        vat("sb_nha", "cube", (px, py, 0.80 + s / 2), (s, s, s), rgb=rnd.choice([H("#E9C47E"), H("#A9CFE0"), H("#D89B84"), H("#F4EFE4")]), ntap="phong")
        vat("sb_mai", "pyr", (px, py, 0.80 + s * 1.3), (s * 1.2, s * 1.2, s * 0.65), rgb=H("#B0402C"), ntap="phong")


def _quyen(x, y, z, rnd, n=3):
    for i in range(n):
        vat("sach_chong", "cube", (x + rnd.uniform(-.03, .03), y + rnd.uniform(-.03, .03), z + 0.04 + i * 0.075), (0.36, 0.26, 0.075),
            (0, 0, rnd.uniform(-.25, .25)), rnd.choice([H("#B0402C"), H("#1F6FAE"), H("#2E7D46"), H("#E0901B")]), ntap="phong")


def _noi_that(rnd):
    tx, ty = tg.PHONG["T"]
    kx, ky = tg.PHONG["K"]
    bx, by = tg.PHONG["B"]
    # phòng bản đồ: ấm, gỗ, sa bàn giữa phòng
    _op_tuong(tx, ty, H("#B07A48"), H("#E0B45A"))
    _dam_va_den(tx, ty, H("#6E401C"), H("#FFD089"), ((-3.4, -1.6), (0.6, -1.9), (3.2, 1.8), (-4.2, 2.2)), 95)
    _sa_ban(tx + 0.3, ty - 1.9, rnd)
    for dx, dy in ((-1.2, -1.9), (1.8, -1.9), (0.0, -3.15)):
        _ghe_dau(tx + dx, ty + dy)
    _quyen(tx - 4.9, ty + 2.5, 0.80, rnd, 4)
    for k, x in enumerate((-4.4, -3.9, 4.4)):
        vat("cuon_treo", "cyl", (tx + x, ty + 4.9, 3.15), (0.14, 0.14, 1.1), (0, math.pi / 2, 0), H("#E2CB8C"), ntap="phong")
    # kho lưu trữ: bàn phân loại, xe đẩy hộp, lối đi trải thảm
    _op_tuong(kx, ky, H("#A8B6C2"), H("#6A7884"))
    _dam_va_den(kx, ky, H("#6B747D"), H("#E8F4FF"), ((-2.6, -1.6), (2.8, -1.4), (2.8, 2.6), (-2.6, 2.4)), 80)
    vat("tham_dai", "cube", (kx - 0.7, ky + 0.4, 0.012), (1.7, 6.8, 0.01), rgb=H("#8C2F26"), ntap="phong")
    vat("tham_dai2", "cube", (kx - 0.7, ky + 0.4, 0.019), (1.35, 6.45, 0.008), rgb=H("#B8483A"), ntap="phong")
    vat("ban_pl", "cube", (kx - 2.9, ky - 1.2, 0.74), (0.9, 1.7, 0.09), rgb=H("#A86832"), ntap="phong", kieu="go", chan=True)
    for sy in (-.75, .75):
        vat("ban_pl_chan", "cube", (kx - 2.9, ky - 1.2 + sy, 0.35), (0.8, 0.09, 0.70), rgb=H("#6E401C"), ntap="phong")
    _quyen(kx - 2.9, ky - 1.7, 0.79, rnd, 4)
    _quyen(kx - 2.85, ky - 0.9, 0.79, rnd, 2)
    x, y = kx + 3.3, ky + 1.0
    vat("xe_day_san", "cube", (x, y, 0.28), (0.9, 1.3, 0.09), rgb=H("#3D4650"), ntap="phong")
    for sx in (-.36, .36):
        for sy in (-.55, .55):
            vat("xe_day_banh", "cyl", (x + sx, y + sy, 0.12), (0.22, 0.22, 0.1), (0, math.pi / 2, 0), (.08, .08, .08), ntap="phong")
    for i, (dy, z) in enumerate(((-0.35, 0.52), (0.35, 0.52), (0.0, 0.92))):
        vat("xe_day_hop", "cube", (x, y + dy, z), (0.7, 0.6, 0.38), (0, 0, rnd.uniform(-.15, .15)), H("#C9A06A"), ntap="phong")
    # thang gỗ dựa giá
    for sx in (-.22, .22):
        thanh("thang", (kx + 5.1, ky - 0.7 + sx, 0.0), (kx + 5.75, ky - 0.7 + sx, 2.6), 0.07, H("#B07A48"), ntap="phong")
    for i in range(7):
        u = (i + 1) / 8.0
        thanh("bac_thang", (kx + 5.1 + 0.65 * u, ky - 0.92, 2.6 * u), (kx + 5.1 + 0.65 * u, ky - 0.48, 2.6 * u), 0.05, H("#B07A48"), ntap="phong")
    # phòng đối chiếu: ốp xanh, bảng ghim sơ đồ, sách trên bàn phụ
    _op_tuong(bx, by, H("#7C9DBA"), H("#4A6A86"))
    _dam_va_den(bx, by, H("#7A4720"), H("#FFE2B0"), ((-3.4, 1.2), (3.6, 0.4), (-3.2, -2.8), (3.4, -2.8)), 55)
    _quyen(bx - 5.1, by - 0.6, 0.80, rnd, 4)
    _quyen(bx + 5.1, by - 1.8, 0.80, rnd, 3)
    vat("bang_ghim", "cube", (bx + 1.0, by + 4.95, 2.35), (2.4, 0.05, 1.3), rgb=H("#B5835A"), ntap="phong")
    for i in range(10):
        px = bx + 0.05 + (i % 5) * 0.47
        pz = 2.65 - (i // 5) * 0.55
        vat("to_ghim", "cube", (px, by + 4.91, pz), (0.36, 0.02, 0.40), (0, rnd.uniform(-.12, .12), 0),
            rnd.choice([H("#F4EFE4"), H("#F2E2A0"), H("#CFE3F2")]), ntap="phong")
        vat("dinh", "ico", (px, by + 4.88, pz + 0.17), (0.05, 0.05, 0.05), rgb=H("#C8321F"), ntap="phong")
    thanh("chi_do", (bx + 0.05, by + 4.88, 2.8), (bx + 1.93, by + 4.88, 2.27), 0.014, H("#C8321F"), ntap="phong")
