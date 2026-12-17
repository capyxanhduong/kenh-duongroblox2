"""Ghép ảnh tĩnh thành bảng có mã cảnh (Cổng 3).
python bang_anh.py <thư mục ảnh> <ra.png> [số cột=4] [chiều rộng ô=270]
Mỗi ảnh tên 'C05_0.5.png' được ghi nhãn 'C05 @0.5' ở góc trên trái. Sắp xếp theo tên."""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def main():
    kd, ra = sys.argv[1], sys.argv[2]
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    w = int(sys.argv[4]) if len(sys.argv) > 4 else 270
    fs = sorted(glob.glob(os.path.join(kd, "*.png")))
    if not fs:
        sys.exit("không có ảnh trong " + kd)
    ims = [Image.open(f).convert("RGB") for f in fs]
    h = int(w * ims[0].height / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 20))
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
    for i, (f, im) in enumerate(zip(fs, ims)):
        im = im.resize((w, h), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        nm = os.path.splitext(os.path.basename(f))[0].replace("_", " @")
        d.rectangle([0, 0, 118, 24], fill=(0, 0, 0))
        d.text((5, 2), nm, fill=(255, 255, 255), font=font)
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(ra)
    print("ra", ra, sheet.size)


if __name__ == "__main__":
    main()
