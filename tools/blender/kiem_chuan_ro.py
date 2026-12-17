"""Cổng tự kiểm định lượng chuẩn Rô (Python hệ thống: Pillow + numpy). Exit 1 nếu có chỉ số FAIL, 0 nếu PASS hết.

python kiem_chuan_ro.py --anh <ảnh.jpg|png> [--anh ...]     đo ảnh (lưới ảnh Cổng 2B, khung Cổng 3), thang 0-255:
    Lum trung bình trong [125, 175] · Contrast (độ lệch chuẩn độ sáng) >= 48 · Saturation trung bình (HSV) >= 65
python kiem_chuan_ro.py --cutlist <cutlist.json>            đo nhịp cutlist (Cổng 2A):
    35-42 shot/phút · trung vị độ dài shot 1,4-1,8 s · >= 90% shot <= 3,0 s · 0 shot > 4,5 s
    >= 65% shot cỡ cận / trung cận / OTS / prop-insert · < 2% khung tĩnh
Cutlist cần trường "co" ở mỗi shot: can | trung_can | ots | prop_insert | trung | rong | toan. Khung tĩnh = shot không có chuyển động máy
(danh sách "may" rỗng hoặc mọi bước m = 0 / kieu "tinh"). Thiếu "co" thì tiêu chí cỡ cảnh báo FAIL.
Chưa PASS thì tự sửa, CẤM gửi chủ sở hữu.
"""
import argparse
import json
import sys

import numpy as np
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

LUM = (125.0, 175.0)
CONTRAST_MIN = 48.0
SAT_MIN = 65.0
CO_GAN = {"can", "trung_can", "ots", "prop_insert"}


def do_anh(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im.convert("L"), dtype=np.float64)
    s = np.asarray(im.convert("HSV"), dtype=np.float64)[..., 1]
    return a.mean(), a.std(), s.mean()


def kiem_anh(path):
    lum, ct, sat = do_anh(path)
    kq = [("Lum", lum, "%g-%g" % LUM, LUM[0] <= lum <= LUM[1]),
          ("Contrast", ct, ">= %g" % CONTRAST_MIN, ct >= CONTRAST_MIN),
          ("Saturation", sat, ">= %g" % SAT_MIN, sat >= SAT_MIN)]
    print("ANH %s" % path)
    for ten, v, yc, ok in kq:
        print("  %-11s %7.1f   yêu cầu %-8s %s" % (ten, v, yc, "PASS" if ok else "FAIL"))
    return all(k[3] for k in kq)


def kiem_cutlist(path):
    cl = json.load(open(path, encoding="utf-8"))
    sh = cl["shots"]
    dai = [s["cuoi"] - s["dau"] for s in sh]
    tong = max(s["cuoi"] for s in sh) - min(s["dau"] for s in sh)
    nhip = len(sh) / tong * 60.0
    tv = float(np.median(dai))
    ty3 = 100.0 * sum(1 for d in dai if d <= 3.0 + 1e-9) / len(dai)
    dai_nhat = max(dai)
    co = [s.get("co") for s in sh]
    thieu = sum(1 for c in co if c is None)
    gan = 100.0 * sum(1 for c in co if c in CO_GAN) / len(sh)

    def tinh(s):
        return all(abs(b.get("m", 0)) < 1e-9 or b.get("kieu") == "tinh" for b in s.get("may", []))
    ptinh = 100.0 * sum(1 for s in sh if tinh(s)) / len(sh)
    kq = [("Nhịp shot/phút", nhip, "35-42", 35 <= nhip <= 42),
          ("Trung vị độ dài (s)", tv, "1.4-1.8", 1.4 <= tv <= 1.8),
          ("% shot <= 3.0s", ty3, ">= 90", ty3 >= 90),
          ("Shot dài nhất (s)", dai_nhat, "<= 4.5", dai_nhat <= 4.5),
          ("% cận/trung cận/OTS/prop", gan, ">= 65 (thiếu 'co': %d)" % thieu, thieu == 0 and gan >= 65),
          ("% khung tĩnh", ptinh, "< 2", ptinh < 2)]
    print("CUTLIST %s (%d shot, %.1f s)" % (path, len(sh), tong))
    for ten, v, yc, ok in kq:
        print("  %-26s %7.1f   yêu cầu %-26s %s" % (ten, v, yc, "PASS" if ok else "FAIL"))
    return all(k[3] for k in kq)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--anh", action="append", default=[])
    p.add_argument("--cutlist", action="append", default=[])
    a = p.parse_args()
    if not a.anh and not a.cutlist:
        p.error("cần --anh hoặc --cutlist")
    ok = True
    for f in a.anh:
        ok &= kiem_anh(f)
    for f in a.cutlist:
        ok &= kiem_cutlist(f)
    print("TỔNG:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
