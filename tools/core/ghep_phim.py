"""Ghép khung %05d.jpg với giọng. python ghep_phim.py <thư mục khung> <ra.mp4> <fps> [tệp tiếng]
Dừng nếu thiếu khung. Đồng thời xuất bảng mỗi 2 giây để soi (<ra>_bang.jpg)."""
import sys, os, json, subprocess
from PIL import Image, ImageDraw, ImageStat

src, ra, fps = sys.argv[1], sys.argv[2], int(sys.argv[3])
tieng = sys.argv[4] if len(sys.argv) > 4 else "C:/Users/ADMIN/Downloads/Tap03 – caibalotimchu.mp3"
J = json.load(open("C:/Projects/kenh-botocdo-out/V08/canh.json", encoding="utf-8"))
dai = J["dai"]
n = -int(-(dai * fps - 1e-6) // 1)
thieu = [f for f in range(n) if not os.path.exists("%s/%05d.jpg" % (src, f))]
if thieu:
    raise SystemExit("thiếu %d khung, đầu tiên %s" % (len(thieu), thieu[:10]))
trong = []
for f in range(n):
    st = ImageStat.Stat(Image.open("%s/%05d.jpg" % (src, f)).convert("L").resize((90, 160)))
    if st.stddev[0] < 14 or st.mean[0] < 18:
        trong.append(round(f / fps, 2))
print("khung nghi trống/tối:", len(trong), trong[:30])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", src + "/%05d.jpg", "-i", tieng,
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-15:TP=-1.8:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
                "-t", "%.3f" % dai, "-map_metadata", "-1", "-movflags", "+faststart", ra], check=True)
buoc = int(fps * 2)
ds = list(range(0, n, buoc))
w, h = 135, 240
tam = Image.new("RGB", (w * 10, h * ((len(ds) + 9) // 10)), "black")
for i, f in enumerate(ds):
    o = Image.open("%s/%05d.jpg" % (src, f)).resize((w, h))
    d = ImageDraw.Draw(o)
    d.rectangle((0, 0, 34, 16), fill="black")
    d.text((2, 1), "%ds" % (f // fps), fill=(255, 220, 60), font_size=13)
    tam.paste(o, ((i % 10) * w, (i // 10) * h))
tam.save(os.path.splitext(ra)[0] + "_bang.jpg", quality=88)
print("XONG", ra, n, "khung", round(os.path.getsize(ra) / 1e6, 1), "MB")
