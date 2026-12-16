"""Tập 2: ghép khung đã render thành video duyệt 540x960/24 fps + giọng đọc + phụ đề.

python tap2_video.py <thư mục render của tap2_dong.py> <giong.mp3> <ra.mp4>

C13: ghép hai lớp a (lóa gắt) và b (dịu) theo mặt nạ vành kính của từng khung, bên trong kính là chuỗi khung C15
(cùng cách ghep_hoi2.py). Âm thanh: loudnorm 2 lượt, -15 LUFS, đỉnh <= -1 dBTP.
"""
import glob
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.abspath(os.path.join(D, "..", "..", "video", "thap-anh-sang"))
FPS = 24
GIOI_HAN = 25 * 1024 * 1024


def ghep_c13(ra, canh):
    c = {x["ma"]: x for x in canh}
    c15 = [os.path.join(ra, "k", "f%05d.png" % f) for f in range(round(c["C15"]["bat_dau"] * FPS), round(c["C15"]["ket_thuc"] * FPS))]
    for n, f in enumerate(range(round(c["C13"]["bat_dau"] * FPS), round(c["C13"]["ket_thuc"] * FPS))):
        with open(os.path.join(ra, "c13", "m_%05d.json" % f), encoding="utf-8") as fh:
            m = json.load(fh)
        a = Image.open(os.path.join(ra, "c13", "a_%05d.png" % f)).convert("RGB")
        b = Image.open(os.path.join(ra, "c13", "b_%05d.png" % f)).convert("RGB")
        b = ImageChops.multiply(b, Image.new("RGB", b.size, (228, 244, 255)))

        def disc(rr):
            mk = Image.new("L", a.size, 0)
            ImageDraw.Draw(mk).ellipse((m["cx"] - rr, m["cy"] - rr, m["cx"] + rr, m["cy"] + rr), fill=255)
            return mk.filter(ImageFilter.GaussianBlur(1.2))

        ket = Image.composite(b, a, disc(m["r"]))
        rt = m["r"] * m.get("r_trong", 0.78)
        side = int(2 * rt)
        cx0, cy0, w0 = 270, 400, 330                                        # vùng thấu kính trong khung C15
        crop = Image.open(c15[n % len(c15)]).convert("RGB")
        crop = crop.crop((cx0 - w0 // 2, cy0 - w0 // 2, cx0 + w0 // 2, cy0 + w0 // 2)).resize((side, side), Image.LANCZOS)
        crop = crop.filter(ImageFilter.GaussianBlur(1.2))
        crop = ImageChops.multiply(crop, Image.new("RGB", crop.size, (214, 238, 255)))
        crop = Image.blend(crop, Image.new("RGB", crop.size, (184, 216, 232)), 0.22)
        crop = ImageEnhance.Brightness(crop).enhance(0.92)
        lop = ket.copy()
        lop.paste(crop, (int(m["cx"] - rt), int(m["cy"] - rt)))
        ket = Image.composite(lop, ket, disc(rt - 1.5))
        ve = ImageDraw.Draw(ket)
        for p, q in m.get("nut", []):
            ve.line((p[0], p[1], q[0], q[1]), fill=(43, 42, 46), width=2)
        ket.save(os.path.join(ra, "k", "f%05d.png" % f))


def chay(lenh, **kw):
    return subprocess.run(lenh, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def do_am(duong_dan, loc):
    r = chay(["ffmpeg", "-hide_banner", "-i", duong_dan, "-vn", "-af", loc + ":print_format=json", "-f", "null", "-"])
    return json.loads(re.findall(r"\{[^{}]+\}", r.stderr)[-1])


def main():
    ra, giong, dich = (os.path.abspath(p) for p in sys.argv[1:4])
    with open(os.path.join(VIDEO, "canh.json"), encoding="utf-8") as f:
        canh = json.load(f)
    ghep_c13(ra, canh)
    tong = canh[-1]["ket_thuc"]
    so_khung = round(tong * FPS)
    thieu = [f for f in range(so_khung) if not os.path.exists(os.path.join(ra, "k", "f%05d.png" % f))]
    if thieu:
        sys.exit("thiếu %d khung, ví dụ %s" % (len(thieu), thieu[:8]))
    goc = "loudnorm=I=-15:TP=-1.5:LRA=11"
    d = do_am(giong, goc)
    loc = goc + (":measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
                 % (d["input_i"], d["input_tp"], d["input_lra"], d["input_thresh"], d["target_offset"]))
    for crf in (21, 23, 25, 27, 29):
        chay(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(ra, "k", "f%05d.png"), "-i", giong,
              "-vf", "ass=phu_de.ass,format=yuv420p", "-af", loc + ",aresample=48000", "-c:v", "libx264", "-preset", "slow",
              "-crf", str(crf), "-c:a", "aac", "-b:a", "128k", "-t", "%.3f" % tong, "-movflags", "+faststart",
              "-map_metadata", "-1", dich], cwd=VIDEO)
        if os.path.getsize(dich) <= GIOI_HAN:
            break
    info = chay(["ffprobe", "-v", "error", "-show_entries", "format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,sample_rate",
                 "-of", "json", dich]).stdout
    am = do_am(dich, "loudnorm=I=-15:TP=-1")
    print(info)
    print("crf=%d, %.2f MB, I=%s LUFS, TP=%s dBTP" % (crf, os.path.getsize(dich) / 1048576, am["input_i"], am["input_tp"]))


if __name__ == "__main__":
    main()
