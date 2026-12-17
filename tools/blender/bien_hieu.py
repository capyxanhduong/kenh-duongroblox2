"""Biển hiệu, màn hình LED, mặt đồng hồ: Pillow vẽ PNG (cache tai-nguyen/bien_hieu_ve/), Blender dán lên tấm phẳng.

Blender không có Pillow nên file này tự gọi Python hệ thống (cùng cơ chế PYTHON_PILLOW của ve_trang_phuc).
    anh = bien_hieu.dam_bao("led", chu="00:02:00", nen="#07140C", mau="#3BFF7A")
    o = bien_hieu.tam("led_truoc", anh, (x, y, z), (rong, cao), phat_sang=2.2)
"""
import hashlib
import json
import math
import os
import subprocess
import sys

D = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.join(D, "tai-nguyen", "bien_hieu_ve")
PHIEN_BAN = 1
FONT = "C:/Windows/Fonts/arialbd.ttf"


# ------------------------------------------------------------ vẽ (chạy bằng Python hệ thống)
def _chu_vua(d, chu, hop_rong, hop_cao):
    from PIL import ImageFont
    co = int(hop_cao)
    while co > 8:
        f = ImageFont.truetype(FONT, co)
        trai, tren, phai, duoi = d.textbbox((0, 0), chu, font=f)
        if phai - trai <= hop_rong and duoi - tren <= hop_cao:
            return f
        co -= 2
    return ImageFont.truetype(FONT, 8)


def _ve_bang(chu, nen, mau, vien, w, h, day_vien):
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (w, h), vien)
    d = ImageDraw.Draw(im)
    d.rectangle((day_vien, day_vien, w - 1 - day_vien, h - 1 - day_vien), fill=nen)
    f = _chu_vua(d, chu, w - day_vien * 2 - w * 0.06, h - day_vien * 2 - h * 0.16)
    d.text((w / 2, h / 2), chu, font=f, fill=mau, anchor="mm")
    return im


def _ve_dong_ho(gio, phut, w):
    from PIL import Image, ImageDraw, ImageFont
    k = 3
    s = w * k
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse((0, 0, s - 1, s - 1), fill="#5A3A22")
    d.ellipse((s * 0.06, s * 0.06, s * 0.94, s * 0.94), fill="#FFF8E7")
    f = ImageFont.truetype(FONT, int(s * 0.095))
    for i in range(60):
        a = math.radians(i * 6)
        r0 = s * (0.385 if i % 5 == 0 else 0.415)
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + s * 0.43 * math.sin(a), c - s * 0.43 * math.cos(a)),
               fill="#2A2118", width=int(s * (0.012 if i % 5 == 0 else 0.005)))
    for so in range(1, 13):
        a = math.radians(so * 30)
        d.text((c + s * 0.31 * math.sin(a), c - s * 0.31 * math.cos(a)), str(so), font=f, fill="#2A2118", anchor="mm")
    for goc, dai, rong, mau in (((gio % 12 + phut / 60) * 30, 0.22, 0.038, "#1C1610"), (phut * 6, 0.35, 0.024, "#C22A1C")):
        a = math.radians(goc)
        d.line((c - s * 0.04 * math.sin(a), c + s * 0.04 * math.cos(a), c + s * dai * math.sin(a), c - s * dai * math.cos(a)),
               fill=mau, width=int(s * rong))
    d.ellipse((c - s * 0.03, c - s * 0.03, c + s * 0.03, c + s * 0.03), fill="#1C1610")
    return im.resize((w, w), Image.LANCZOS)


def ve(kieu, tham, ra):
    if kieu == "bien":
        im = _ve_bang(tham["chu"], tham["nen"], tham["mau"], tham["vien"], 1024, 232, 16)
    elif kieu == "led":
        im = _ve_bang(tham["chu"], tham["nen"], tham["mau"], tham.get("vien", tham["nen"]), 768, 384, 22)
    elif kieu == "dong_ho":
        im = _ve_dong_ho(tham["gio"], tham["phut"], 768)
    else:
        raise ValueError("kiểu %r chưa có (bien, led, dong_ho)" % kieu)
    os.makedirs(os.path.dirname(ra), exist_ok=True)
    im.save(ra, optimize=True)


# ------------------------------------------------------------ gọi từ Blender
def dam_bao(kieu, **tham):
    """Trả đường dẫn PNG; chưa có trong cache thì vẽ."""
    ma = hashlib.sha1(json.dumps([PHIEN_BAN, kieu, tham], sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:10]
    ra = os.path.join(GOC, "%s_%s.png" % (kieu, ma))
    if not os.path.exists(ra):
        import ve_trang_phuc
        r = subprocess.run([ve_trang_phuc.tim_python_pillow(), os.path.abspath(__file__),
                            json.dumps([kieu, tham, ra])], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise RuntimeError("vẽ biển hiệu lỗi: " + r.stderr[-800:])
    return ra


def vat_lieu(anh, phat_sang=0.0, trong_suot=False):
    """phat_sang > 0: tấm tự phát sáng (màn hình LED), nền đen để màu đúng ảnh."""
    import bpy
    m = bpy.data.materials.new("bien_" + os.path.basename(anh)[:-4])
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.name = "anh"
    tx.image = bpy.data.images.load(anh, check_existing=True)
    tx.extension = "EXTEND"
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Specular IOR Level"].default_value = 0.1
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    if phat_sang:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Strength"].default_value = phat_sang
    else:
        nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Emission Strength"].default_value = 0.12          # biển luôn đọc được trong bóng râm
    if trong_suot:
        nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    return m


def tam(ten, anh, vi_tri, co, xoay_z=0.0, phat_sang=0.0, trong_suot=False):
    """Tấm đứng rộng x cao (mét), mặt đọc đúng chiều khi nhìn từ phía -Y (xoay_z=pi để quay về +Y)."""
    import nen
    o = nen.vat(ten, "mat", vi_tri, (co[0], 1, co[1]), (0, 0, xoay_z))
    o.material_slots[0].material = vat_lieu(anh, phat_sang, trong_suot)
    return o


if __name__ == "__main__":
    ve(*json.loads(sys.argv[1]))
