"""Ghép khung PNG + giọng thành mp4 xem thử, có mã cảnh và giờ ở góc trên.
python ghep_blockout.py <thư mục khung> <giong.wav> <ra.mp4> <fps> [giới_hạn_giây]
Mã cảnh/giây lấy từ video/con-duong-lang/bang-canh.csv. Dừng nếu thiếu khung."""
import csv, io, os, subprocess, sys

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CSV = os.path.join(GOC, "video", "con-duong-lang", "bang-canh.csv")


def main():
    kd, giong, ra, fps = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    rows = list(csv.DictReader(io.open(CSV, encoding="utf-8-sig")))
    tong = float(rows[-1]["bat_dau_s"]) + float(rows[-1]["dai_s"])
    bd = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0      # đoạn thử: [bắt đầu, giới hạn) giây, cần đủ khung của đoạn đó
    if len(sys.argv) > 5:
        tong = min(tong, float(sys.argv[5]))
    n = int(round(tong * fps)) + 1
    f0 = int(round(bd * fps)) + 1
    thieu = [f for f in range(f0, n + 1) if not os.path.exists(os.path.join(kd, "%05d.png" % f))]
    if thieu:
        sys.exit("Thiếu %d khung, ví dụ %s" % (len(thieu), thieu[:8]))
    ft = []
    for r in rows:
        a = float(r["bat_dau_s"])
        b = a + float(r["dai_s"])
        if b < bd or a > tong:
            continue
        ft.append(r"drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='%s  %%{pts\:hms\:%.3f}':x=8:y=8:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.55:"
                  "enable='between(t+%.3f,%.3f,%.3f)'" % (r["ma_canh"], bd, bd, a, b + 0.0001))
    vf = ",".join(ft) + ",format=yuv420p"
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-start_number", str(f0), "-i", os.path.join(kd, "%05d.png"),
           "-ss", "%.3f" % bd, "-i", giong,
           "-vf", vf, "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-af", "apad", "-c:a", "aac", "-b:a", "128k", "-t", "%.3f" % (tong - bd), ra]
    import time
    for lan in range(4):          # Windows đôi khi từ chối chạy ffmpeg ngay sau khi quay xong: thử lại
        try:
            subprocess.run(cmd, check=True)
            break
        except PermissionError:
            if lan == 3:
                raise
            time.sleep(3)
    print("ghép xong", ra, round(os.path.getsize(ra) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
