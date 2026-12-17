"""Chép xưởng nhân vật của duongroblox ra thư mục tạm, thêm dàn nhân vật của kịch bản "con đường làng", vẽ ảnh in và đồng phục mới cho Dương."""
import io
import os
import shutil
import sys
import tempfile

SRC = r"C:\Projects\duongroblox\assets"
XUONG = os.path.join(tempfile.gettempdir(), "xuong_nhan_vat")
os.makedirs(XUONG, exist_ok=True)
for f in ("nhan_vat.py", "ve_ao.py", "trang_phuc.py", "toc_kieu.py", "doi_trang_phuc.py", "build_nhan_vat.py", "duong_rig.blend"):
    shutil.copy(os.path.join(SRC, f), os.path.join(XUONG, f))
for d in ("tex", "trang_phuc_src"):
    shutil.copytree(os.path.join(SRC, d), os.path.join(XUONG, d), dirs_exist_ok=True)

MOI = '''
CHARS.update({
    "ong_cu": dict(ten="Ông cụ", ao=(124, 82, 50), quan=(36, 30, 30), kieu="ba_ba", giay="lao", toc=("vuot", BAC), co=0.95,
                   mat=("nhan", "ria"), do=()),
    "bac_si": dict(ten="Bác sĩ", ao=(238, 242, 246), quan=(52, 82, 118), kieu="ba_ba", giay="da", toc=("mai_xeo", DEN), co=1.02,
                   mat=("kinh",), do=()),
    "ky_su": dict(ten="Kỹ sư", ao=(228, 112, 28), quan=(96, 88, 62), kieu="ba_ba", giay="da", toc=("vuot", NAU), co=1.04,
                  mat=(), do=("mu_luoi_trai",)),
    "bao_ve": dict(ten="Bảo vệ", ao=(34, 54, 102), quan=(24, 28, 46), kieu="ba_ba", giay="da", toc=("vuot", DEN), co=1.05,
                   mat=("ria",), do=("mu_luoi_trai",)),
    "doi_nam": dict(ten="Đội viên nam", ao=(244, 188, 22), quan=(66, 48, 32), kieu="ba_ba", giay="thethao", toc=("hai_mai", NAU), co=1.0,
                    mat=("tan_nhang",), do=()),
    "doi_nu": dict(ten="Đội viên nữ", ao=(244, 188, 22), quan=(66, 48, 32), kieu="ba_ba", giay="thethao", toc=("do_dai", DEN), co=0.96,
                   mat=("mi", "moi"), do=("toc_dai",)),
    "duong_doi": dict(ten="Đồng phục của Dương", ao=(244, 188, 22), quan=(26, 40, 78), kieu="ba_ba", giay="thethao", toc=("do_nguoc", DO), co=1.0,
                      mat=(), do=()),
})

'''
p = os.path.join(XUONG, "nhan_vat.py")
t = io.open(p, encoding="utf-8").read()
i = t.index("def make(code):")
io.open(p, "w", encoding="utf-8").write(t[:i] + MOI + t[i:])

sys.path.insert(0, XUONG)
sys.dont_write_bytecode = True
os.chdir(XUONG)
MA = ["ong_cu", "bac_si", "ky_su", "bao_ve", "doi_nam", "doi_nu", "duong_doi"]
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    import nhan_vat
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as pool:
        for m in pool.map(nhan_vat.make, MA):
            print("vẽ xong", m, flush=True)

    # phù hiệu và đồ nghề vẽ thêm lên mặt trước áo
    from PIL import Image, ImageDraw, ImageFont

    def mo(ma):
        f = os.path.join(XUONG, "nhan_vat", ma, "than_truoc.png")
        im = Image.open(f).convert("RGBA")
        return f, im, ImageDraw.Draw(im), im.width, im.height

    def font(s):
        return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s)

    # Dương: đồng phục Đội Ghi Nhớ Đường, thẻ THỰC TẬP / 2 THÁNG (khớp lời thoại), phù hiệu con đường
    for ma in ("duong_doi", "doi_nam", "doi_nu"):
        f, im, d, W, H = mo(ma)
        navy = (24, 40, 82, 255)
        d.rectangle([0, int(H * .47), W, int(H * .555)], fill=navy)
        d.text((W / 2, H * .512), "ĐỘI GHI NHỚ ĐƯỜNG", font=font(int(W * .072)), fill=(255, 233, 150, 255), anchor="mm")
        cx, cy, r = W * .73, H * .31, W * .105
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=navy, outline=(255, 255, 255, 255), width=int(W * .012))
        d.line([(cx - r * .55, cy + r * .5), (cx - r * .1, cy), (cx + r * .15, cy + r * .1), (cx + r * .5, cy - r * .55)], fill=(255, 233, 150, 255), width=int(W * .025))
        if ma == "duong_doi":
            d.rounded_rectangle([W * .13, H * .235, W * .47, H * .405], radius=int(W * .025), fill=(252, 252, 246, 255), outline=navy, width=int(W * .012))
            d.text((W * .30, H * .285), "THỰC TẬP", font=font(int(W * .058)), fill=(20, 20, 24, 255), anchor="mm")
            d.text((W * .30, H * .355), "2 THÁNG", font=font(int(W * .058)), fill=(200, 30, 28, 255), anchor="mm")
        im.save(f)
    f, im, d, W, H = mo("bac_si")        # ống nghe và chữ thập đỏ
    d.line([(W * .36, H * .06), (W * .30, H * .34), (W * .38, H * .46), (W * .50, H * .40)], fill=(40, 46, 56, 255), width=int(W * .028), joint="curve")
    d.line([(W * .64, H * .06), (W * .70, H * .34), (W * .62, H * .46), (W * .50, H * .40)], fill=(40, 46, 56, 255), width=int(W * .028), joint="curve")
    d.ellipse([W * .455, H * .39, W * .545, H * .475], fill=(150, 160, 170, 255), outline=(40, 46, 56, 255), width=int(W * .012))
    d.rectangle([W * .755, H * .56, W * .815, H * .72], fill=(214, 36, 36, 255))
    d.rectangle([W * .71, H * .615, W * .86, H * .665], fill=(214, 36, 36, 255))
    im.save(f)
    f, im, d, W, H = mo("ky_su")         # dải phản quang
    for y in (.52, .74):
        d.rectangle([0, H * y, W, H * (y + .055)], fill=(226, 232, 214, 255))
    im.save(f)
    f, im, d, W, H = mo("bao_ve")        # biển BẢO VỆ
    d.rounded_rectangle([W * .58, H * .26, W * .88, H * .36], radius=int(W * .02), fill=(240, 200, 60, 255))
    d.text((W * .73, H * .31), "BẢO VỆ", font=font(int(W * .055)), fill=(20, 24, 40, 255), anchor="mm")
    im.save(f)

    # đồng phục của Dương: chép ảnh in (thu một nửa) vào tủ đồ của repo
    ra = r"C:\Projects\kenh-duongroblox2\tools\blender\tai-nguyen\duong\trang_phuc\dong_phuc_doi"
    os.makedirs(ra, exist_ok=True)
    nguon = os.path.join(XUONG, "nhan_vat", "duong_doi")
    for ten in os.listdir(nguon):
        if ten.endswith(".png") and ten != "mat_5.png":
            im = Image.open(os.path.join(nguon, ten))
            if im.width > 800:
                im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
            im.save(os.path.join(ra, ten))
    print("đồng phục Dương:", len(os.listdir(ra)), "ảnh")
