"""Tập 2: từ mốc từng từ (faster-whisper) sinh video/thap-anh-sang/canh.json (mốc 26 cảnh) và phu_de.ass.

python tap2_moc.py <tu.json> <tổng giây của file giọng>

Cảnh cắt theo CHỈ SỐ TỪ mở đầu cảnh. Đổi file giọng thì phải soát lại BAT_DAU, SUA và các chỉ số sự kiện.
"""
import io
import json
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
RA = os.path.abspath(os.path.join(D, "..", "..", "video", "thap-anh-sang"))

# chỉ số từ đầu tiên của C01..C26
BAT_DAU = [0, 44, 70, 103, 129, 149, 182, 227, 243, 270, 309, 340, 364, 393, 401, 421, 465, 499, 520, 546, 562, 581, 622, 656, 686, 721]

# sửa lỗi nghe của máy (chỉ chính tả theo nghĩa câu, không đổi lời): chỉ số từ -> chữ đúng; "" = gộp vào từ trước
SUA = {95: "1.000", 96: "", 132: "tai", 169: "1.000,", 170: "", 176: "chói", 177: "lòa", 197: "chập", 198: "chờn.",
       545: "Rầm!", 555: "1.000", 556: ""}
SUA_CHU = {"rúi": "dúi", "sao,": "xao,", "xiết": "siết", "chày": "trầy", "giao": "dao", "giao.": "dao.",
           "trói": "chói", "loà": "lòa", "hòa": "òa"}
SUA_SAU_TU = {"sao,": "xôn"}                       # chỉ sửa khi từ đứng trước đúng như vậy

# cụm từ tô đỏ #FF3B1F
NHAN = ["70 tuổi", "tháp ánh sáng", "bất tử", "999", "1.000", "ông nội", "kính lúp", "vết nứt", "đừng bao giờ tin", "quá xa",
        "đóng sầm", "chập chờn", "khe thông gió", "khuy áo", "vệt trầy", "lóa trắng", "không hề", "cỗ máy", "giam cầm",
        "cầu dao", "điên rồi", "vĩnh viễn", "rầm", "tắt phụt", "số 0", "im phăng phắc", "giả tạo", "mở tung", "sáng nhất"]


def sach(s):
    return s.strip(".,!?…\"'").lower()


def tg_ass(t):
    cs = int(round(t * 100))
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)


def main():
    with io.open(sys.argv[1], encoding="utf-8") as f:
        w = json.load(f)
    tong = float(sys.argv[2])
    assert len(w) == 735, "file phiên âm khác bản đã soát (%d từ)" % len(w)
    os.makedirs(RA, exist_ok=True)

    tu = []                                                    # [chữ, bắt đầu, kết thúc, chỉ số gốc]
    for i, x in enumerate(w):
        chu = SUA.get(i, x["w"])
        if i not in SUA and chu in SUA_CHU and (chu not in SUA_SAU_TU or sach(w[i - 1]["w"]) == SUA_SAU_TU[chu]):
            chu = SUA_CHU[chu]
        if chu == "":
            tu[-1][2] = x["e"]
            continue
        tu.append([chu, x["s"], x["e"], i])

    def s(i):
        return w[i]["s"]

    moc = [0.0] + [round(max(s(i) - 0.08, w[i - 1]["e"] - 0.02), 3) for i in BAT_DAU[1:]] + [tong]
    canh = []
    for k in range(26):
        a, b = moc[k], moc[k + 1]
        canh.append(dict(ma="C%02d" % (k + 1), bat_dau=a, ket_thuc=b, tg=round(b - a, 3),
                         loi=" ".join(t[0] for t in tu if a - 0.05 <= t[1] < b - 0.05)))
    c = {x["ma"]: x for x in canh}
    c["C05"]["noi"] = [[s(136), w[148]["e"], "cu"]]                       # ông nội thì thầm
    c["C06"]["su_kien"] = {"cua_dong": s(159), "so_1000": s(168)}          # "sầm" / "thành 1.000"
    c["C18"]["noi"] = [[s(502), w[519]["e"], "thitruong"]]                 # "Ông điên rồi!... vĩnh viễn!"
    c["C19"]["su_kien"] = {"cau_dao": s(542)}                              # "kéo sập"
    c["C20"]["su_kien"] = {"tat_den": s(548), "so_0": w[561]["e"]}         # "tắt phụt" / "về số 0"
    c["C26"]["noi"] = [[s(721), w[734]["e"], "ong"]]                       # câu kết của ông nội
    with io.open(os.path.join(RA, "canh.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(canh, f, ensure_ascii=False, indent=1)
        f.write("\n")

    cum, hien = [], []                                          # phụ đề 1-3 từ, ngắt ở dấu câu và chỗ nghỉ
    for j, t in enumerate(tu):
        hien.append(j)
        sau = tu[j + 1] if j + 1 < len(tu) else None
        if (sau is None or t[0][-1] in ".,!?" or sau[1] - t[2] > 0.3 or len(hien) == 3 or sau[3] in BAT_DAU
                or (len(hien) == 2 and len(" ".join(tu[i][0] for i in hien) + " " + sau[0]) > 15)):
            cum.append(hien)
            hien = []
    do = set()
    for cau in NHAN:
        tk = cau.split()
        for j in range(len(tu) - len(tk) + 1):
            if [sach(tu[j + i][0]) for i in range(len(tk))] == tk:
                do.update(range(j, j + len(tk)))
    dong = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 540", "PlayResY: 960", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
            "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: Pd,Segoe UI Black,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,4.5,1,5,20,20,0,1", "",
            "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for n, ds in enumerate(cum):
        a = tu[ds[0]][1]
        b = tu[ds[-1]][2] + 0.12
        if n + 1 < len(cum):
            sau = tu[cum[n + 1][0]][1]
            b = sau if sau - b < 0.25 else b
        chu = " ".join(("{\\c&H1F3BFF&}%s{\\c&HFFFFFF&}" % tu[i][0]) if i in do else tu[i][0] for i in ds)
        dong.append("Dialogue: 0,%s,%s,Pd,,0,0,0,,{\\pos(270,658)}%s" % (tg_ass(a), tg_ass(b), chu))
    with io.open(os.path.join(RA, "phu_de.ass"), "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("\n".join(dong) + "\n")
    print("%d cảnh, %d cụm phụ đề, tổng %.3f s" % (len(canh), len(cum), tong))
    for x in canh:
        print(x["ma"], "%7.2f %7.2f %5.2f" % (x["bat_dau"], x["ket_thuc"], x["tg"]), x["loi"])


if __name__ == "__main__":
    main()
