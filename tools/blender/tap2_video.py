"""Tập 2: ghép khung đã render + giọng đọc + nhạc nền/tiếng động + phụ đề thành video 9:16, 24 fps.

Bản duyệt (khung 540x960 đã render):
    python tap2_video.py <thư mục render> <giong.mp3> <ra.mp4>
Bản Final, một lệnh (tự render đủ 26 cảnh bằng 2 tiến trình Blender rồi ghép; chạy lại được vì khung đã có thì bỏ qua):
    python tap2_video.py <thư mục render MỚI> <giong.mp3> <ra.mp4> --final 1080x1920 --mau 32

C13: ghép hai lớp a (lóa gắt) và b (dịu) theo mặt nạ vành kính của từng khung, bên trong kính là chuỗi khung C15.
Âm thanh: tap2_am.py (cần numpy, chạy bằng python trong PYTHON_AM hoặc venv-whisper) rồi loudnorm 2 lượt, -15 LUFS, đỉnh <= -1 dBTP.
"""
import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.abspath(os.path.join(D, "..", "..", "video", "thap-anh-sang"))
FPS = 24
GIOI_HAN = 25 * 1024 * 1024                  # chỉ áp cho bản duyệt
GOC = os.path.abspath(os.path.join(D, "..", ".."))
BLENDER = os.path.join(GOC, "out", "blender-5.0.1-windows-x64", "blender.exe")
PY_AM = os.environ.get("PYTHON_AM") or os.path.abspath(os.path.join(GOC, "..", "kenh-duongroblox2-out", "venv-whisper",
                                                                    "Scripts", "python.exe"))


def render_het(ra, res, mau):
    """Render 26 cảnh, tối đa 2 tiến trình Blender: Hồi 1 một luồng, Hồi 2-4 luồng kia."""
    os.makedirs(ra, exist_ok=True)
    lenh = lambda h: [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.join(D, "tap2_dong.py"),
                      "--", "--hoi", str(h), "--ra", ra, "--res", res, "--mau", str(mau)]

    def luong(ds):
        for h in ds:
            with open(os.path.join(ra, "hoi%d.log" % h), "w", encoding="utf-8") as log:
                subprocess.run(lenh(h), check=True, stdout=log, stderr=subprocess.STDOUT)

    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        for f in [ex.submit(luong, (1,)), ex.submit(luong, (2, 3, 4))]:
            f.result()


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

        ti = a.width / 540.0                                                 # hằng số dưới đây đo ở khung 540x960
        ket = Image.composite(b, a, disc(m["r"]))
        rt = m["r"] * m.get("r_trong", 0.78)
        side = int(2 * rt)
        cx0, cy0, w0 = int(270 * ti), int(400 * ti), int(330 * ti)                                        # vùng thấu kính trong khung C15
        crop = Image.open(c15[n % len(c15)]).convert("RGB")
        crop = crop.crop((cx0 - w0 // 2, cy0 - w0 // 2, cx0 + w0 // 2, cy0 + w0 // 2)).resize((side, side), Image.LANCZOS)
        crop = crop.filter(ImageFilter.GaussianBlur(1.2 * ti))
        crop = ImageChops.multiply(crop, Image.new("RGB", crop.size, (214, 238, 255)))
        crop = Image.blend(crop, Image.new("RGB", crop.size, (184, 216, 232)), 0.22)
        crop = ImageEnhance.Brightness(crop).enhance(0.92)
        lop = ket.copy()
        lop.paste(crop, (int(m["cx"] - rt), int(m["cy"] - rt)))
        ket = Image.composite(lop, ket, disc(rt - 1.5))
        ve = ImageDraw.Draw(ket)
        for p, q in m.get("nut", []):
            ve.line((p[0], p[1], q[0], q[1]), fill=(43, 42, 46), width=max(2, int(round(2 * ti))))
        ket.save(os.path.join(ra, "k", "f%05d.png" % f))


def chay(lenh, **kw):
    return subprocess.run(lenh, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def do_am(duong_dan, loc):
    r = chay(["ffmpeg", "-hide_banner", "-i", duong_dan, "-vn", "-af", loc + ":print_format=json", "-f", "null", "-"])
    return json.loads(re.findall(r"\{[^{}]+\}", r.stderr)[-1])


def main():
    sys.stdout.reconfigure(encoding="utf-8")                     # console Windows mặc định cp1252
    sys.stderr.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("render")
    p.add_argument("giong")
    p.add_argument("dich")
    p.add_argument("--final", default="", help="ví dụ 1080x1920: render đủ 26 cảnh ở cỡ này trước khi ghép")
    p.add_argument("--mau", type=int, default=32)
    a = p.parse_args()
    ra, giong, dich = (os.path.abspath(x) for x in (a.render, a.giong, a.dich))
    if a.final:
        render_het(ra, a.final, a.mau)
    with open(os.path.join(VIDEO, "canh.json"), encoding="utf-8") as f:
        canh = json.load(f)
    ghep_c13(ra, canh)
    tong = canh[-1]["ket_thuc"]
    so_khung = round(tong * FPS)
    thieu = [f for f in range(so_khung) if not os.path.exists(os.path.join(ra, "k", "f%05d.png" % f))]
    if thieu:
        sys.exit("thiếu %d khung, ví dụ %s" % (len(thieu), thieu[:8]))
    with tempfile.TemporaryDirectory() as tam:
        tron = os.path.join(tam, "tron.wav")
        print(chay([PY_AM, os.path.join(D, "tap2_am.py"), giong, tron], env=dict(os.environ, PYTHONIOENCODING="utf-8")).stdout)
        goc = "loudnorm=I=-15:TP=-1.5:LRA=11"
        d = do_am(tron, goc)
        loc = goc + (":measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
                     % (d["input_i"], d["input_tp"], d["input_lra"], d["input_thresh"], d["target_offset"]))
        for crf in ((18,) if a.final else (21, 23, 25, 27, 29)):
            chay(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(ra, "k", "f%05d.png"), "-i", tron,
                  "-vf", "ass=phu_de.ass,format=yuv420p", "-af", loc + ",aresample=48000", "-c:v", "libx264", "-preset", "slow",
                  "-crf", str(crf), "-c:a", "aac", "-b:a", "192k" if a.final else "128k", "-t", "%.3f" % tong,
                  "-movflags", "+faststart", "-map_metadata", "-1", dich], cwd=VIDEO)
            if a.final or os.path.getsize(dich) <= GIOI_HAN:
                break
    info = chay(["ffprobe", "-v", "error", "-show_entries", "format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,sample_rate",
                 "-of", "json", dich]).stdout
    am = do_am(dich, "loudnorm=I=-15:TP=-1")
    print(info)
    print("crf=%d, %.2f MB, I=%s LUFS, TP=%s dBTP" % (crf, os.path.getsize(dich) / 1048576, am["input_i"], am["input_tp"]))


if __name__ == "__main__":
    main()
