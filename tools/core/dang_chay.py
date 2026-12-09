"""Dáng chạy có trọng lực cho rig người khối (goc/than/dau/tay/dui/cang).
Mỗi bước: tiếp đất -> chùng gối hạ trọng tâm -> đạp -> bay. Độ cao hông tính theo lưới chân nên bàn chân chạm đất thật."""
import math
import bpy
from nen import dang

# (đùi, gối) của MỘT chân qua cả chu kỳ 2 bước, 8 mốc cách đều
CHAN = [(38, -28), (16, -74), (-24, -18), (-36, -62), (-18, -108), (14, -118), (52, -92), (58, -46)]


def _vong(ds, p):
    """nội suy Catmull-Rom tuần hoàn, p tính theo vòng 0..1"""
    n = len(ds)
    x = (p % 1.0) * n
    i, u = int(x), x - int(x)
    p0, p1, p2, p3 = (ds[(i + k) % n] for k in (-1, 0, 1, 2))
    return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)


def _thap_nhat(sk):
    dg = bpy.context.evaluated_depsgraph_get()
    z = []
    for o in sk.users_collection[0].objects:
        if o.type == "MESH" and o.name.startswith("chan_"):
            ev = o.evaluated_get(dg)
            m = ev.to_mesh()
            mw = ev.matrix_world
            z.append(min((mw @ v.co).z for v in m.vertices))
            ev.to_mesh_clear()
    return min(z)


def chay_that(sk, buoc, manh=1.0, bay=1.4, nen_dat=0.0, chung_sau=.85, nghieng=0.0):
    """buoc: số bước đã chạy (số thực); manh: biên độ; nghieng: đổ người thêm khi chạy nhanh (độ); bay: độ cao pha bay; nen_dat: cao độ mặt đất"""
    p = buoc / 2.0
    dui = [k[0] for k in CHAN]
    cang = [k[1] for k in CHAN]
    s = buoc % 1.0                                              # 0 tiếp đất, .25 chùng, .5 đạp, .75 bay
    chung = max(0.0, math.cos(2 * math.pi * (s - .25))) ** 2    # mức chùng người khi chịu lực
    xoay = math.sin(2 * math.pi * p)
    st = {}
    for ben, lech in (("L", 0.0), ("R", .5)):
        d, c = _vong(dui, p + lech), _vong(cang, p + lech)
        if ben == ("L" if int(math.floor(buoc)) % 2 == 0 else "R"):   # chân đang chịu lực: gập gối sâu, hạ trọng tâm
            d += 24 * chung * chung_sau
            c -= 50 * chung * chung_sau
        st["dui." + ben] = (d * manh, 0, 0)
        st["cang." + ben] = (c * manh, 0, 0)
        tay = -(d - 10) * 1.25 * manh
        st["tay_tren." + ben] = (tay, 0, 6 if ben == "L" else -6)
        st["tay_duoi." + ben] = (62 + .35 * max(0, tay), 0, 0)
    st["than"] = (-15 - nghieng - 15 * chung * manh, 9 * xoay * manh, 0)
    st["dau"] = (8 + .7 * nghieng + 13 * _lech(s) * manh, -7 * xoay * manh, 0)   # đầu trễ một nhịp so với thân
    dang(sk, st)
    bpy.context.view_layer.update()
    cao_bay = bay * math.sin(math.pi * (s - .5) / .5) if s > .5 else 0.0
    st["_n"] = (nen_dat - _thap_nhat(sk) + cao_bay * manh) / sk.scale.z
    dang(sk, st)
    return st


def _lech(s):
    return max(0.0, math.cos(2 * math.pi * (s - .36))) ** 2
