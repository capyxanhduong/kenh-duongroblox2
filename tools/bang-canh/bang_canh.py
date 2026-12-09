"""Sinh bảng cảnh CSV từ danh sách cảnh (canh.json) và mốc từ (giong.json), rồi tính ngân sách camera.
python bang_canh.py <canh.json> <giong.json> <ra.csv> <tổng độ dài video giây>
canh.json: danh sách cảnh theo thứ tự; mỗi cảnh có "tu" (chỉ số từ bắt đầu trong giong.json) hoặc "bd" (giây bắt đầu, ghi đè),
  và set, nv, co, may, cd (tĩnh|nhẹ|vừa|mạnh), as, dc, gc.
Câu thoại lấy từ giong.json, có sửa các chỗ nghe sai đã chốt (xem SUA); ngân sách theo chuan-nhip-camera.md.
"""
import csv, io, json, sys

# sửa lỗi nghe sai theo chỉ số từ (khớp kich-ban.md)
SUA = {10: "chừng nào", 22: "Hễ", 26: "cùng", 99: "cụt,", 167: "rà", 168: "soát", 230: "vẽ", 237: "4 mét"}
COT = ["ma_canh", "bat_dau_s", "dai_s", "cau_thoai", "nhan_vat", "boi_canh", "co_canh", "goc_may_tieu_cu",
       "muc_chuyen_dong", "anh_sang", "dao_cu", "ghi_chu"]


def main():
    canh = json.load(io.open(sys.argv[1], encoding="utf-8"))
    w = json.load(io.open(sys.argv[2], encoding="utf-8"))
    tong = float(sys.argv[4])
    bd = [c["bd"] if "bd" in c else w[c["tu"]]["s"] for c in canh]
    rows, durs = [], []
    for i, c in enumerate(canh):
        end = bd[i + 1] if i + 1 < len(canh) else tong
        durs.append(end - bd[i])
        lo = c.get("tu")
        hi = canh[i + 1]["tu"] if i + 1 < len(canh) and "tu" in canh[i + 1] else len(w)
        words = ""
        if lo is not None:
            words = " ".join(SUA.get(k, w[k]["w"]) for k in range(lo, hi))
        rows.append({"ma_canh": "C%02d" % (i + 1), "bat_dau_s": "%.2f" % bd[i], "dai_s": "%.2f" % durs[-1], "cau_thoai": words,
                     "nhan_vat": c["nv"], "boi_canh": c["set"], "co_canh": c["co"], "goc_may_tieu_cu": c["may"],
                     "muc_chuyen_dong": c["cd"], "anh_sang": c["as"], "dao_cu": c["dc"], "ghi_chu": c["gc"]})
    with io.open(sys.argv[3], "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.DictWriter(f, COT)
        wr.writeheader()
        wr.writerows(rows)

    n = len(canh)
    cd = [c["cd"] for c in canh]
    run = best = 0
    for x in cd:
        run = run + 1 if x == "mạnh" else 0
        best = max(best, run)
    s = sorted(durs)
    med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    print("số cảnh %d | dài %.2f s | cắt/phút %.1f | cảnh trung vị %.2f s | ngắn nhất %.2f s, dài nhất %.2f s"
          % (n, tong, n / tong * 60, med, s[0], s[-1]))
    print("tĩnh %.0f%% | mạnh %.0f%% | mạnh liên tiếp nhiều nhất %d | từ/phút %.0f"
          % (100 * cd.count("tĩnh") / n, 100 * cd.count("mạnh") / n, best, len(w) / (w[-1]["e"] - w[0]["s"]) * 60))
    cu = [r for r in rows if r["cau_thoai"]]
    print("số từ trong bảng:", sum(len(r["cau_thoai"].split()) for r in cu))


if __name__ == "__main__":
    main()
