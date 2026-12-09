"""Chia khung ra N tiến trình Blender (tối đa 2 theo luật máy 16 GB) rồi chờ xong.
python quay.py --ra <thư mục khung> [--fps 15 --res 360x640 --mau 8 --tong 54.93 --procs 2 --buoc 1]
Tiến trình i quay các khung 1+i, 1+i+N*buoc, ... (xen kẽ nên tải đều). --buoc 4 = quay thưa đường máy (THU=4).
"""
import argparse
import os
import subprocess
import sys
import time

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
DUNG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dung.py")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ra", required=True)
    p.add_argument("--fps", type=int, default=15)
    p.add_argument("--res", default="360x640")
    p.add_argument("--mau", type=int, default=8)
    p.add_argument("--tong", type=float, default=54.93)
    p.add_argument("--procs", type=int, default=2)
    p.add_argument("--buoc", type=int, default=1)
    a = p.parse_args()
    os.makedirs(a.ra, exist_ok=True)
    n = min(a.procs, 2)
    cuoi = int(round(a.tong * a.fps)) + 1
    ps = []
    t0 = time.time()
    for i in range(n):
        log = open(os.path.join(a.ra, "log_%d.txt" % i), "w", encoding="utf-8")
        cmd = [BLENDER, "-b", "-noaudio", "--factory-startup", "-P", DUNG, "--", "--ra", a.ra, "--fps", str(a.fps), "--res", a.res,
               "--mau", str(a.mau), "--tong", str(a.tong), "--f0", str(1 + i * a.buoc), "--f1", str(cuoi), "--buoc", str(a.buoc * n)]
        ps.append((subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT), log))
    for pr, log in ps:
        pr.wait()
        log.close()
    print("XONG %d tiến trình, %.1f s, mã thoát %s" % (n, time.time() - t0, [pr.returncode for pr, _ in ps]))


if __name__ == "__main__":
    main()
