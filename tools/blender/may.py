"""Máy quay 37 cảnh (C01..C37) và ánh sáng từng cảnh. Máy là hàm của thời gian: trong cảnh nội suy tuyến tính giữa A và B.
Hai kiểu: 'abs' (vị trí máy A->B và điểm nhìn A->B, có thể là toạ độ hoặc ('ac', tên, (dx_phai, dy_truoc, dz)));
          'orb' (quay quanh mục tiêu: fr = tỉ lệ chiều cao người trong khung HOẶC d = khoảng cách, az độ so với hướng người, el độ).
Khung dọc 9:16, cảm biến dọc 36 mm: chiều cao khung tại khoảng cách d = d * 36 / tiêu cự.
"""
import math

from mathutils import Matrix, Quaternion, Vector

import dien
import nen
import the_gioi as tg
from nen import huong

CAO = 1.72
PHONG = tg.PHONG


def _p():
    cxT, cyT = PHONG["T"]
    cxK, cyK = PHONG["K"]
    cxB, cyB = PHONG["B"]
    return cxT, cyT, cxK, cyK, cxB, cyB


def tao_shots():
    cxT, cyT, cxK, cyK, cxB, cyB = _p()
    A = lambda n, o=(0, 0, 1.0): ("ac", n, o)
    P = lambda n: ("pt", n)
    S = {}

    def ab(ma, pa, pb, la, lb, lens=45, anh="sang", sub=None, roll=0.0, lu=1.0, ru=0.0, loai=(), lia=None):
        S[ma] = dict(k="abs", pa=pa, pb=pb, la=la, lb=lb, lens=lens, anh=anh, sub=sub, roll=roll, lu=lu, ru=ru, loai=tuple(loai), lia=lia or {})

    def ob(ma, tgt, a, b, lens=45, anh="sang", sub=None, roll=0.0, ru=0.0, loai=(), lia=None):
        S[ma] = dict(k="orb", tgt=tgt, a=a, b=b, lens=lens, anh=anh, sub=sub, roll=roll, ru=ru, loai=tuple(loai), lia=lia or {})

    # ---- mở: thị trấn, luật, cụ già, cả phố quên, nhà biến mất (C01-C07)
    ab("C01", (-90, -30, 70), (-30, 4.2, 3.2), (10, 6, 1.0), (22, 6.2, 1.6), (24, 40), "som")               # cẩu lao từ trời xuống phố
    ab("C02", (10, 6.6, 0.35), (24, 3.9, 0.40), (34, 2.0, 1.2), (31, 0.5, 1.2), 28, "som", ru=0.01)          # lướt thấp sát mặt đường
    ab("C03", (30.7, 1.9, 1.5), (30.4, 1.2, 1.5), (29.3, -6.0, 1.25), (29.3, -6.0, 1.3), (48, 50), "xien", "cu")  # máy dọc trục hẻm, sau vai cụ: cụ ở phần phải khung, con hẻm chạy thẳng phía trước; người 55-75% khung
    ab("C04", A("dan5", (0.3, 6.0, 1.5)), A("dan5", (0.3, 13.0, 1.7)), A("dan5", (0, 0, 1.4)), A("dan5", (0, 0, 1.4)), (28, 60.7), "nhat")                # dolly zoom: cả phố khựng
    ab("C05", (30, -4, 9.0), (30, -14, 1.8), (30, -34, 1.5), (30, -34, 2.0), 35, "chieu")                     # cẩu hạ vào hẻm tới nhà gỗ
    ab("C06", (30, -20, 1.0), (30, -23, 1.1), (30, -34, 2.2), (30, -34, 2.4), 45, ("chieu", "som"), ru=0.008)  # nhà tan, trời sáng dần
    ab("C07", (30, -39, 4.0), (30, -47, 8.0), (30, -20, 1.8), (30, -14, 2.0), 28, "nhat")                  # nhìn thẳng xuống chỗ trống, quay chậm
    # ---- nghề ghi nhớ đường (C08-C15)
    ob("C08", A("dan5", (0, 0, 1.0)), dict(fr=.40, az=20, el=3), dict(fr=.40, az=38, el=3), 45, "sang", "dan5")  # dân ngoái lại lo lắng
    ab("C09", (-90.15, -63.35, 1.95), (-90.0, -63.2, 1.98), (-90.0, -59.4, 1.05), (-90.0, -59.45, 1.1), 22, "sangB")   # quầy phát lương thật: bác sĩ, kỹ sư nhìn xấp tiền dày của người áo vàng
    ab("C10", ("ac", "bacsi", (4.8, 0.5, 1.4)), ("ac", "kysu", (4.8, 0.5, 1.4)), A("bacsi", (0, 0, 1.1)), A("kysu", (0, 0, 1.1)), 35, "sang", ru=0.012)  # trượt ngang theo hai người
    ab("C11", (-30, -1.5, 0.40), (-30, -2.5, 0.55), (-30, -18.9, 3.6), (-30, -18.9, 4.4), 24, "sang")         # góc thấp lên biển hiệu, đội đứng trước
    ab("C12", (-30, -1.0, 14), (-30, -5.5, 8.5), (-30, -10, 0.5), (-30, -12, 0.5), 28, "som")                 # từ trên cao: cả đội toả ra
    ob("C13", A("nv1", (0, 0, 0.9)), dict(fr=.40, az=0, el=8), dict(fr=.40, az=18, el=6), 28, "som", "nv1", ru=0.012)  # máy đi lùi trước mặt người đạp xe
    ob("C14", A("nv5", (0, 0, 1.0)), dict(fr=.60, az=160, el=2), dict(fr=.66, az=176, el=3), 35, "xien", "nv5")   # sau vai nhân viên: thấy người đọc và biển ngõ, 55-75% khung
    ab("C15", (-8.0, -15.35, 2.05), (-7.98, -15.30, 1.90), ("ac", "nv5", (0, 0.44, 1.25)), ("ac", "nv5", (0, 0.44, 1.25)), 35, "sang")  # sổ: chữ hiện dần
    # ---- bản đồ quý, người nhớ lại nhờ bản đồ (C16-C19)
    ab("C16", (cxT - 2, cyT - 0.8, 2.1), (cxT - 2.6, cyT + 3.2, 1.6), (cxT - 2, cyT + 4.77, 2.1), (cxT - 1.1, cyT + 4.77, 1.55), 45, "tr")  # đẩy vào: góc bản đồ sụt
    ob("C17", (cxT + 6.2, cyT + 0.4, 1.1), dict(d=1.9, az=60, el=4), dict(d=1.7, az=112, el=14), 45, "tr")   # quay quanh bản đồ và thỏi vàng
    ab("C18", (cxT + 3.0, cyT - 2.8, 1.6), (cxT + 4.0, cyT - 0.8, 1.7), A("baove", (0, 0, 1.5)), (cxT + 6.1, cyT + 0.4, 1.1), 45, "tr", lu=1.6)  # qua vai bảo vệ khoá tủ
    ab("C19", ("ac", "khach", (1.15, -1.78, 1.72)), ("ac", "khach", (1.15, -1.74, 1.72)), ("ac", "dan9", (0.42, 0, 1.18)), ("ac", "dan9", (0.43, 0, 1.18)),
       40, "sang", "dan9")             # OTS: đầu khách nằm trọn mép trái, người chỉ đường rõ mặt bên phải
    # ---- Dương xuất hiện (C20-C23)
    ob("C20", A("duong", (0, 0, 1.0)), dict(fr=.64, az=12, el=-4), dict(fr=.68, az=-22, el=-2), 35, "sang", "duong")  # góc thấp trước mặt: Dương chào, 55-75% khung
    ob("C21", A("duong", (0.05, 0.10, 1.40)), dict(d=1.95, az=18, el=1), dict(d=1.75, az=8, el=2), 45, "sang", "duong")  # đại cận thẻ THỰC TẬP / 2 THÁNG
    ob("C22", A("duong", (0, 0, 0.9)), dict(fr=.32, az=90, el=22), dict(fr=.32, az=112, el=26), 35, "sang", "duong", ru=0.01)  # cao, trượt ngang: hồ phía sau
    ab("C23", (cxK + 0.2, cyK - 3.9, 1.75), (cxK + 2.4, cyK - 3.2, 1.8), (cxK, cyK - 4.85, 1.7), A("duong", (0, 0, 1.2)), 45, "tr", lu=2.2)  # từ tờ lịch sang Dương bê hộp
    # ---- phát hiện (C24-C29)
    ab("C24", (cxK - 1.9, cyK + 1.8, 0.25), (cxK - 1.3, cyK + 2.2, 0.3), (cxK - 0.6, cyK + 3.0, 1.0), (cxK - 0.4, cyK + 2.9, 1.5), 28, "tr", ru=0.012)  # góc thấp sát sàn
    ab("C25", (cxK - 1.40, cyK + 1.48, 0.84), (cxK - 1.12, cyK + 1.97, 0.82), (cxK - 0.75, cyK + 3.1, 1.03), (cxK - 0.75, cyK + 3.1, 1.03), 45, "tr")      # đại cận nhãn 1995, máy dịch sang phải 15 độ để tay không che chữ
    ab("C26", (cxK + 1.0, cyK + 0.5, 1.4), (cxK + 2.5, cyK - 0.5, 1.8), (cxK - 0.75, cyK + 4.0, 1.0), (cxK - 0.75, cyK + 4.0, 1.0), 35, "tr", roll=(4, 2), ru=0.02)  # nghiêng nhẹ, giật
    ab("C27", (cxB - 0.4, cyB - 2.2, 4.0), (cxB + 1.3, cyB - 1.8, 1.7), A("duong", (0, 0.2, 1.0)), (cxB + 0.7, cyB + 1.5, 1.0), 35, "tr", lu=1.0)  # từ trên bàn trượt sang màn hình
    ab("C28", (cxB - 0.9, cyB + 4.5, 1.45), (cxB - 0.7, cyB + 4.0, 1.4), (cxB - 0.4, cyB + 0.55, 1.10), (cxB - 0.4, cyB + 0.55, 1.15), (40, 48), "tr", "duong")  # đẩy+zoom: khựng lại, người 55-75% khung, mép bàn ở tiền cảnh
    ab("C29", (cxB - 0.60, cyB + 1.02, 2.65), (cxB - 0.24, cyB + 1.06, 2.35), (cxB - 0.60, cyB + 1.47, 0.78), (cxB - 0.24, cyB + 1.47, 0.78), 52, "tr")                      # bám đầu ngón tay trên bản đồ
    # ---- con đường hiện ra trong trí nhớ (C30-C32)
    ab("C30", (-30, 42.0, 6.0), (-30, 56, 8.5), P("dau_duong"), P("dau_duong"), 28, "hoi")                    # bay theo con đường mọc dần ra hồ
    ab("C31", (cxB - 0.52, cyB + 1.04, 2.50), (cxB - 0.30, cyB + 1.08, 2.25), (cxB - 0.52, cyB + 1.49, 0.78), (cxB - 0.30, cyB + 1.49, 0.78), 54, "tr")  # ngón tay gạch dưới nhãn
    ab("C32", (-30.0, 41.5, 1.5), (-30.0, 57, 2.0), (-30, 66, 1.4), (-30, 66, 1.6), 35, "hoi", ru=0.01)       # bay thấp giữa những bóng ma đang đi
    # ---- thực tế: bãi cỏ (C33-C37)
    ob("C33", A("duong", (0, 0, 0.9)), dict(fr=.32, az=90, el=22), dict(fr=.32, az=112, el=26), 35, "xam", "duong", ru=0.01)  # lặp bố cục C22 nhưng lạnh, không còn ai
    ab("C34", ("ac", "duong", (-0.6, -2.0, 1.6)), ("ac", "duong", (-0.2, -3.4, 2.1)), (-30, 48, 0.8), (-30, 48, 0.8), 35, "xam")   # sau lưng Dương nhìn quanh
    ab("C35", (-20, 36.4, 0.45), (-27, 40.0, 0.5), (-40, 52, 0.7), (-34, 52, 0.7), 45, "xam", ru=0.006)       # luồn thấp qua ngọn cỏ lay
    ab("C36", (-29.30, 40.62, 0.42), (-29.40, 40.38, 0.40), (-30.0, 38.74, 0.43), (-30.0, 38.74, 0.41), 35, "xam")      # thấp phía trước, nhìn chếch lên: mặt Dương cúi + hai tay gạt cỏ lộ đất nâu
    ab("C37", (-30, 31.5, 1.8), (-30, 23.5, 3.4), (-30, 42, 1.4), (-30, 46, 1.1), 45, "xam")                  # Dương giơ bản đồ 1995 trước bãi cỏ, máy lùi lên cao
    # ---- thẻ loại cảnh (để đo đa dạng) và các cú lia nhanh ghép cặp theo hướng hành động
    TAG = {"C01": ("cau", "goc"), "C02": ("luot",), "C03": ("goc",), "C04": ("goc",), "C05": ("cau", "goc"), "C07": ("goc",),
           "C08": ("bam",), "C09": ("cau",), "C10": ("bam",), "C11": ("goc",), "C12": ("cau", "goc"), "C13": ("bam",),
           "C14": ("goc",), "C15": ("lap", "goc"), "C18": ("goc",), "C20": ("goc",), "C22": ("bam", "lap"), "C24": ("goc",),
           "C26": ("goc",), "C27": ("cau",), "C29": ("lap", "goc"), "C30": ("cau",), "C31": ("lap", "goc"), "C32": ("luot",),
           "C33": ("bam", "lap"), "C34": ("bam",), "C35": ("luot",), "C36": ("goc",), "C37": ("cau",)}
    LIA = {"C09": {"ra": (-3, 0.20)}, "C10": {"vao": (40, 0.30)},          # hai cảnh liền theo hướng đông
           "C12": {"ra": (-45, 0.30)}, "C13": {"vao": (10, 0.30)},          # đội toả ra rồi tới người đạp xe
           "C19": {"ra": (-2, 0.20)}, "C20": {"vao": (7, 0.30)},          # từ phố sang sân trụ sở
           "C26": {"ra": (-50, 0.30)}, "C27": {"vao": (50, 0.30)},          # kéo cuộn giấy sang trải bản đồ
           "C32": {"ra": (-45, 0.30)}, "C33": {"vao": (45, 0.30)}}          # từ con đường ma sang đường thật
    for ma, tags in TAG.items():
        S[ma]["loai"] = tags
    for ma, l in LIA.items():
        S[ma]["lia"] = l
    # ---- tông ánh sáng đổi đột ngột tại các mốc gài (chớp rồi lắng xuống)
    S["C04"]["anh"] = ("chop", "nhat", 6)
    S["C30"]["anh"] = ("chop", "hoi", 6)
    S["C33"]["anh"] = ("chop", "xam", 6)
    return S


# đèn phòng: (khoá phòng, màu, hệ số cường độ, chớp). Phòng không nêu thì giữ màu gốc.
DEN_CANH = {"C16": ("T", (1.0, .86, .65), 1.0, False), "C17": ("T", (1.0, .78, .40), 1.25, False), "C18": ("T", (1.0, .90, .80), 1.0, False),
            "C23": ("K", (1.0, .85, .60), 1.0, False), "C24": ("K", (1.0, .78, .45), 1.15, False), "C25": ("K", (1.0, .78, .45), 1.15, False),
            "C26": ("K", (1.0, .85, .60), 1.0, False), "C27": ("B", (1.0, .88, .70), 1.0, False),
            "C28": ("B", (.55, .75, 1.0), 1.4, True),      # khựng lại: ánh xanh lạnh và chớp trắng
            "C29": ("B", (1.0, .80, .45), 1.1, False), "C31": ("B", (1.0, .80, .45), 1.1, False)}
BASE_DEN = {}


SHOTS = {}

hx = tg.hx

# Bảng màu và đèn theo prompt/anh-sang.md: nắng ấm cường độ 3,5-4,5 + trời chuyển sắc #166AD4 (đỉnh) -> #63BFFF (chân trời); đèn viền ở dat_rim
ANH = {   # màu mặt trời, cường độ, độ cao (độ), hướng (độ), màu chân trời, cường độ trời
    "som": ((1.0, .78, .55), 3.6, 18, 120, hx("#F2C99A"), 0.7),
    "sang": ((1.0, .95, .85), 4.2, 45, 140, hx("#63BFFF"), 0.8),
    "sangB": ((1.0, .95, .85), 4.2, 45, 320, hx("#63BFFF"), 0.8),          # nắng từ phía máy: mặt người đối diện máy được chiếu sáng
    "xien": ((1.0, .85, .65), 3.9, 28, 200, hx("#A8D2F0"), 0.8),
    "chieu": ((1.0, .70, .40), 3.5, 14, 250, hx("#F0B07A"), 0.55),
    "nhat": ((.90, .92, .95), 2.4, 50, 140, hx("#C8D2DC"), 0.6),
    "xam": ((.78, .82, .88), 2.0, 55, 140, hx("#A9B6C2"), 0.65),          # thực tế lạnh: sau đó hạ bão hòa trong dựng hình
    "hoi": ((1.0, .74, .36), 3.4, 30, 160, hx("#F2B45A"), 0.65),           # hồi tưởng: vàng hổ phách #D4882A
    "tr": ((1.0, 1.0, 1.0), 0.5, 60, 140, (.35, .35, .38), 0.6),
    "lanh": ((.65, .78, 1.0), 1.6, 55, 140, hx("#9DB8D0"), 0.6),
    "chop": ((1.0, 1.0, 1.0), 7.0, 60, 140, (1.0, 1.0, 1.0), 3.0),
}
SKY_TOP = {"som": hx("#4C7FC4"), "sang": hx("#166AD4"), "sangB": hx("#166AD4"), "xien": hx("#2C74C8"), "chieu": hx("#4B6FB0"), "nhat": hx("#7C93B0"),
           "xam": hx("#6E859E"), "hoi": hx("#C77C26"), "lanh": hx("#5A7FA8")}
RIM = {"sangB": 2.0, "som": 1.8, "sang": 2.0, "xien": 1.8, "chieu": 2.0, "nhat": 1.0, "xam": 0.9, "hoi": 1.6, "lanh": 1.0, "chop": 0.0, "tr": 0.0}
SAT = {"C33": 0.38, "C34": 0.36, "C35": 0.36, "C36": 0.40, "C37": 0.34, "C32": 1.12}      # cô đơn, hụt hẫng: bão hòa 0,25-0,40; hồi tưởng đậm hơn
# cảnh đối thoại, phản ứng, chỉ trỏ: người chiếm 55-75% chiều cao khung (vượt TRAN có chủ đích, đưa vào CHUA)
TRUNG = ("C03", "C14", "C19", "C20", "C28")

SUN = None
WORLD = None
CAM = None
RIM_SUN = None
RIM_PT = None
GRADE = None


def khoi_tao(w, h):
    """Tạo máy, mặt trời, trời."""
    import bpy
    global SUN, WORLD, CAM, SHOTS
    SHOTS = tao_shots()
    cd = bpy.data.cameras.new("may")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 2000
    CAM = bpy.data.objects.new("may", cd)
    nen.SC.collection.objects.link(CAM)
    nen.SC.camera = CAM
    sd = bpy.data.lights.new("mat_troi", "SUN")
    sd.angle = math.radians(2.0)
    SUN = bpy.data.objects.new("mat_troi", sd)
    nen.SC.collection.objects.link(SUN)
    WORLD = bpy.data.worlds.new("troi")
    WORLD.use_nodes = True
    nen.SC.world = WORLD
    # trời chuyển sắc: chân trời -> đỉnh theo cao độ hướng nhìn (Generated.Z = sin độ cao)
    nt = WORLD.node_tree
    nd = nt.nodes
    bg = nd.get("Background")
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    mr = nd.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.9
    mx = nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs[0])
    nt.links.new(mx.outputs[2], bg.inputs["Color"])
    WORLD["_mix"] = mx.name
    # đèn viền: mặt trời thứ hai sau lưng chủ thể (ngoài trời) và đèn điểm không bóng (trong nhà)
    global RIM_SUN, RIM_PT
    rs = bpy.data.lights.new("vien_nang", "SUN")
    rs.angle = math.radians(4.0)
    RIM_SUN = bpy.data.objects.new("vien_nang", rs)
    nen.SC.collection.objects.link(RIM_SUN)
    rp = bpy.data.lights.new("vien_den", "POINT")
    rp.shadow_soft_size = 0.2
    rp.use_shadow = False
    rp.color = (0.85, 0.93, 1.0)
    RIM_PT = bpy.data.objects.new("vien_den", rp)
    nen.SC.collection.objects.link(RIM_PT)
    # chỉnh màu sau cùng (bão hòa theo cảnh): bộ dựng hình ghép, không đụng tới vật liệu
    global GRADE
    g = bpy.data.node_groups.new("chinh_mau", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = g.nodes.new("CompositorNodeRLayers")
    GRADE = g.nodes.new("CompositorNodeHueSat")
    bc = g.nodes.new("CompositorNodeBrightContrast")       # đường cong chữ S nhẹ: bóng sâu hơn, sáng rõ hơn
    bc.inputs["Contrast"].default_value = 0.10
    out = g.nodes.new("NodeGroupOutput")
    g.links.new(rl.outputs["Image"], GRADE.inputs["Image"])
    g.links.new(GRADE.outputs["Image"], bc.inputs["Image"])
    g.links.new(bc.outputs["Image"], out.inputs["Image"])
    nen.SC.compositing_node_group = g
    nen.SC.render.use_compositing = True


def ma_tai(t):
    last = None
    for ma, (a, b) in dien.TG.items():
        if a <= t < b:
            return ma
        last = ma
    return last


def _ref(r, t):
    if isinstance(r, tuple) and len(r) == 2 and r[0] == "pt":
        return Vector(dien.PTS.get(r[1], Vector((0, 0, 1)))), 0.0
    if isinstance(r, tuple) and len(r) == 3 and r[0] == "ac":
        c = dien.NGUOI[r[1]]
        pos = Vector(c.goc.location)
        h = c.goc.rotation_euler.z
        fw = huong(h)
        rt = Vector((fw.y, -fw.x, 0))
        o = r[2]
        return pos + rt * o[0] + fw * o[1] + Vector((0, 0, o[2])), h
    return Vector(r), 0.0


def _lerp(a, b, u):
    return a + (b - a) * u


def _bien(v, u):
    return _lerp(v[0], v[1], u) if isinstance(v, (tuple, list)) else v


def _rung(t, a):
    if a <= 0:
        return Vector((0, 0, 0))
    return Vector((math.sin(t * 7.3) + 0.6 * math.sin(t * 13.1 + 1.0), math.sin(t * 6.1 + 2.0) + 0.5 * math.sin(t * 11.7),
                   0.5 * math.sin(t * 9.3 + 4.0))) * a


def tinh_may(ma, t):
    """Trả (vị trí, điểm nhìn, tiêu cự, roll độ, u)."""
    sp = SHOTS[ma]
    t0, t1 = dien.TG[ma]
    u = max(0.0, min(1.0, (t - t0) / max(t1 - t0, 1e-6)))
    lens = _bien(sp["lens"], u)
    roll = _bien(sp["roll"], u)
    if sp["k"] == "abs":
        pa, _ = _ref(sp["pa"], t)
        pb, _ = _ref(sp["pb"], t)
        la, _ = _ref(sp["la"], t)
        lb, _ = _ref(sp["lb"], t)
        return pa.lerp(pb, u) + _rung(t, sp.get("ru", 0)), la.lerp(lb, min(1.0, u * sp.get("lu", 1.0))), lens, roll, u
    tgt, h = _ref(sp["tgt"], t)
    a, b = sp["a"], sp["b"]
    az = math.radians(_lerp(a["az"], b["az"], u))
    el = math.radians(_lerp(a["el"], b["el"], u))
    if "fr" in a:
        fr = _lerp(a["fr"], b["fr"], u)
        d = CAO * lens / (36.0 * fr)
    else:
        d = _lerp(a["d"], b["d"], u)
    fw = huong(h + az)
    pos = tgt + fw * (d * math.cos(el)) + Vector((0, 0, d * math.sin(el)))
    return pos + _rung(t, sp.get("ru", 0)), tgt, lens, roll, u


PUSH = 0.08   # mặc định của kênh Rô: đẩy vào chậm khoảng 8% trong mỗi cảnh, không rung


def dat_may(ma, t):
    pos, look, lens, roll, u = tinh_may(ma, t)
    if not SHOTS[ma].get("khong_day"):
        pos = pos.lerp(look, PUSH * u)
    CAM.location = pos
    d = look - pos
    sp = SHOTS[ma]
    t0, t1 = dien.TG[ma]
    yaw = 0.0
    lia = sp.get("lia") or {}
    if "vao" in lia:                 # lia nhanh vào: bắt đầu lệch rồi giảm tốc về mục tiêu
        ang, dur = lia["vao"]
        x = (t - t0) / dur
        if 0 <= x < 1:
            yaw += ang * (1 - x) ** 3
    if "ra" in lia:                  # lia nhanh ra: tăng tốc lệch đi ở cuối cảnh
        ang, dur = lia["ra"]
        x = 1 - (t1 - t) / dur
        if 0 < x <= 1:
            yaw += ang * x ** 3
    if abs(yaw) > 1e-6:
        d = Matrix.Rotation(math.radians(yaw), 3, "Z") @ d
    q = d.to_track_quat("-Z", "Y")
    if abs(roll) > 1e-6:
        q = q @ Quaternion((0, 0, 1), math.radians(roll))
    CAM.rotation_mode = "QUATERNION"
    CAM.rotation_quaternion = q
    CAM.data.lens = lens
    return pos, look, lens, u


def ngoai_troi(ma):
    s = SHOTS[ma]["anh"]
    return (s[0] if isinstance(s, (tuple, list)) else s) != "tr"


def dat_anh(ma, t=None):
    spec = SHOTS[ma]["anh"]
    t0, t1 = dien.TG[ma]
    u = 0.0 if t is None else max(0.0, min(1.0, (t - t0) / max(t1 - t0, 1e-6)))
    if isinstance(spec, (tuple, list)):
        k = spec[2] if len(spec) == 3 else 1.0
        uu = min(1.0, u * k)
        A_, B_ = ANH[spec[0]], ANH[spec[1]]
        c = tuple(_lerp(A_[0][i], B_[0][i], uu) for i in range(3))
        e = _lerp(A_[1], B_[1], uu)
        el = _lerp(A_[2], B_[2], uu)
        az = _lerp(A_[3], B_[3], uu)
        tc = tuple(_lerp(A_[4][i], B_[4][i], uu) for i in range(3))
        te = _lerp(A_[5], B_[5], uu)
    else:
        c, e, el, az, tc, te = ANH[spec]
    SUN.data.color = c
    SUN.data.energy = e
    SUN.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    bg = WORLD.node_tree.nodes.get("Background")
    mx = WORLD.node_tree.nodes[WORLD["_mix"]]
    if isinstance(spec, (tuple, list)):
        ta, tb = SKY_TOP.get(spec[0], tc), SKY_TOP.get(spec[1], tc)
        top = tuple(_lerp(ta[i], tb[i], uu) for i in range(3))
    else:
        top = SKY_TOP.get(spec, tc)
    mx.inputs[6].default_value = (tc[0] ** 2.2, tc[1] ** 2.2, tc[2] ** 2.2, 1)      # chân trời
    mx.inputs[7].default_value = (top[0] ** 2.2, top[1] ** 2.2, top[2] ** 2.2, 1)   # đỉnh
    bg.inputs[1].default_value = te
    # đèn trong nhà theo cảnh
    if not BASE_DEN:
        for kk, o in tg.DEN.items():
            BASE_DEN[kk] = (tuple(o.data.color), o.data.energy)
    for kk, o in tg.DEN.items():
        o.data.color, o.data.energy = BASE_DEN[kk][0], BASE_DEN[kk][1]
    dc = DEN_CANH.get(ma)
    if dc and dc[0] in tg.DEN:
        o = tg.DEN[dc[0]]
        col, sc, flash = dc[1], dc[2], dc[3]
        en = BASE_DEN[dc[0]][1] * sc
        if flash and t is not None:
            f = max(0.0, 1.0 - (t - t0) / 0.18)
            col = tuple(_lerp(col[i], 1.0, f) for i in range(3))
            en *= 1 + 5 * f
        o.data.color = col
        o.data.energy = en


def _rim_k(spec, u):
    if isinstance(spec, (tuple, list)):
        k = spec[2] if len(spec) == 3 else 1.0
        uu = min(1.0, u * k)
        return _lerp(RIM.get(spec[0], 1.0), RIM.get(spec[1], 1.0), uu)
    return RIM.get(spec, 1.0)


def dat_rim(ma, t):
    """Đèn viền tách mép vai, tóc khỏi nền: mặt trời viền sau chủ thể ngoài trời, đèn điểm không bóng trong nhà."""
    sp = SHOTS[ma]
    t0, t1 = dien.TG[ma]
    u = max(0.0, min(1.0, (t - t0) / max(t1 - t0, 1e-6)))
    pos = Vector(CAM.location)
    q = CAM.rotation_quaternion
    fwd = q @ Vector((0, 0, -1))
    fh = Vector((fwd.x, fwd.y, 0.0))
    fh = fh.normalized() if fh.length > 1e-4 else Vector((0, 1, 0))
    if ngoai_troi(ma):
        d = Vector((-fh.x, -fh.y, -0.55)).normalized()
        RIM_SUN.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        RIM_SUN.data.energy = _rim_k(sp["anh"], u)
        RIM_SUN.data.color = (1.0, 0.92, 0.80)
        RIM_PT.data.energy = 0.0
    else:
        RIM_SUN.data.energy = 0.0
        foc = pos + fwd * 3.0                       # chủ thể ở khoảng 3 m trước máy
        RIM_PT.location = foc + fh * 1.7 + Vector((-fh.y, fh.x, 0.0)) * 0.6 + Vector((0, 0, 1.2))
        RIM_PT.data.energy = 110.0


def dat_grade(ma, t):
    """Độ bão hòa toàn khung theo nhịp cảm xúc: C04 màu rút đi, C33-C37 cô đơn hụt hẫng, C32 hồi tưởng đậm."""
    t0, t1 = dien.TG[ma]
    u = max(0.0, min(1.0, (t - t0) / max(t1 - t0, 1e-6)))
    s = SAT.get(ma, 1.0)
    if ma == "C04":
        s = _lerp(1.0, 0.55, min(1.0, u * 1.3))
    if ma == "C05":
        s = _lerp(0.55, 1.0, min(1.0, u * 2.0))
    GRADE.inputs["Saturation"].default_value = s


def mau_chua(chu_ki=5):
    """Mẫu vị trí máy ngoài trời (x, y) để thế giới tránh đặt nhà/cây (hàm chua)."""
    out = []
    for ma, (a, b) in dien.TG.items():
        if ma not in SHOTS:
            continue
        for i in range(chu_ki + 1):
            t = a + (b - a) * i / chu_ki
            dien.ap_dung(t)
            pos, look, lens, roll, u = tinh_may(ma, t)
            if pos.x < 150:
                out.append((pos.x, pos.y))
    return out
