"""Tính đủ 9 chỉ số nhịp/camera cho một hay nhiều video, đo trên chính tệp video (không lấy dữ liệu camera Blender).

python chin_chi_so.py <video.mp4 | thư mục> [...] [--tu <thu_muc_tu>] [--ra <bang.csv>]
--tu : thư mục chứa mốc từ "<tên video không đuôi>.json" (danh sách {"w","s","e"} hoặc {"words": [...]}) để tính từ mỗi phút.
       Tạo mốc từ bằng faster-whisper large-v3 (vad_filter=True, min_silence_duration_ms=200), lưu JSON cùng tên video.
Cần: pip install opencv-python numpy (phần đo nằm trong do_nhip.py cùng thư mục).
--ra : ghi thêm ra CSV.

Định nghĩa (xem chuan-nhip-camera.md):
- cắt cảnh: điểm chênh màu HSV trung bình giữa hai khung > 24 và > 2,2 lần trung vị 8 khung lân cận, cảnh >= 0,2 s.
- chuyển động máy: luồng quang học (Lucas-Kanade) + phép biến đổi đồng dạng (RANSAC) giữa hai khung liên tiếp ở 270x480,
  bỏ dải 60-80% chiều cao (phụ đề). Mỗi khung cho: tỉ lệ phóng s, độ dịch tâm khung (dx, dy), góc xoay.
- mỗi cảnh: đẩy/kéo = |tích(s) - 1| / độ dài (%/s); dịch = tổng độ dài đường đi tâm khung / bề ngang / độ dài (%/s);
  nghiêng = |tổng góc xoay| / độ dài (độ/s). Độ dài dùng để chia không nhỏ hơn 0,2 s. s kẹp 0,9-1,1; dx,dy kẹp ±25 px.
- cảnh mạnh: dịch > 20 %/s HOẶC đẩy kéo > 25 %/s HOẶC nghiêng > 6 độ/s.
- cảnh gần đứng yên: dịch < 5 %/s VÀ đẩy kéo < 8 %/s VÀ nghiêng < 2 độ/s.
Giới hạn: nhân vật cử động lớn che nền cũng bị tính một phần vào chuyển động máy.
"""
import csv, glob, io, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from do_nhip import canh_va_chuyen_dong, chuoi

COT = ["video", "dai_s", "so_canh", "cat_moi_phut", "canh_trung_vi_s", "gan_dung_yen_pct", "chuyen_dong_manh_pct", "manh_lien_tiep",
       "day_keo_pct_s", "nghieng_do_s", "dich_khung_pct_s", "tu_moi_phut"]


def tinh(path, tu_dir=None):
    dur, shots = canh_va_chuyen_dong(path)
    name = os.path.splitext(os.path.basename(path))[0]
    wpm = ""
    if tu_dir:
        f = os.path.join(tu_dir, name + ".json")
        if os.path.exists(f):
            w = json.load(io.open(f, encoding="utf-8"))
            w = w["words"] if isinstance(w, dict) else w
            wpm = round(len(w) / (w[-1]["e"] - w[0]["s"]) * 60)
    med = lambda k: float(np.median([s[k] for s in shots]))
    return {"video": name, "dai_s": round(dur, 1), "so_canh": len(shots), "cat_moi_phut": round(len(shots) / dur * 60, 1),
            "canh_trung_vi_s": round(float(np.median([s["len"] for s in shots])), 2),
            "gan_dung_yen_pct": round(100 * float(np.mean([s["tinh"] for s in shots]))),
            "chuyen_dong_manh_pct": round(100 * float(np.mean([s["manh"] for s in shots]))),
            "manh_lien_tiep": chuoi([s["manh"] for s in shots]), "day_keo_pct_s": round(med("zoom"), 1),
            "nghieng_do_s": round(med("roll"), 1), "dich_khung_pct_s": round(med("pan"), 1), "tu_moi_phut": wpm}


def main():
    args, tu_dir, out = [], None, None
    it = iter(sys.argv[1:])
    for a in it:
        if a == "--tu":
            tu_dir = next(it)
        elif a == "--ra":
            out = next(it)
        else:
            args += sorted(glob.glob(os.path.join(a, "*.mp4"))) if os.path.isdir(a) else [a]
    rows = []
    for p in args:
        rows.append(tinh(p, tu_dir))
        print(" | ".join(str(rows[-1][k]) for k in COT), flush=True)
    if out:
        with io.open(out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, COT)
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
