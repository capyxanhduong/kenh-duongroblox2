"""Ghép khung + giọng thành video thành phẩm, phụ đề kiểu Rô: 1-3 chữ, trắng viền đen, từ nhấn màu đỏ, đặt ở 68% chiều cao.
python ghep_ro.py <thư mục khung> <giong.wav> <giong.json mốc từng từ> <ra.mp4> [fps]
Chữ lấy từ kich-ban.md cạnh giong.json (đã sửa chính tả), thời điểm lấy từ giong.json."""
import difflib
import io
import json
import os
import subprocess
import sys

# cụm từ được tô đỏ (từ khoá của câu chuyện)
NHAN = ["một người nhớ", "quên mất", "biến mất", "chưa từng", "lương cao nhất", "ghi nhớ đường", "quý hơn vàng", "tủ kính",
        "nhớ lại", "Dương", "2 tháng", "hồ chứa nước", "1995", "khựng lại", "4 mét", "đường dẫn hồ", "bãi cỏ", "viên gạch"]


def sach(w):
    return w.strip().strip(".,!?;:\"“”").lower()


def cum(tu):
    """Gom từ thành cụm tối đa 3 từ / 13 ký tự, ngắt ở dấu câu và chỗ nghỉ."""
    ra, c = [], []
    for i, w in enumerate(tu):
        c.append(w)
        dai = len(" ".join(x["w"].strip() for x in c))
        ke = tu[i + 1] if i + 1 < len(tu) else None
        if (ke is None or w["w"].strip()[-1] in ".,!?;:" or len(c) >= 3 or ke["s"] - w["e"] > 0.18
                or dai + 1 + len(ke["w"].strip()) > 13):
            ra.append(c)
            c = []
    return ra


def chuan_chu(tu, kich_ban):
    """Thay chữ máy nghe bằng chữ đúng trong bảng kịch bản, giữ mốc thời gian của giọng."""
    chu = []
    for d in io.open(kich_ban, encoding="utf-8"):
        o = [x.strip() for x in d.split("|")]
        if len(o) >= 6 and o[1].startswith("C") and o[1][1:].isdigit():
            chu += o[-2].split()
    a, b = [sach(w["w"]) for w in tu], [sach(w) for w in chu]
    ra = []
    for loai, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if loai == "delete":
            continue
        if loai == "equal":
            ra += [dict(w=chu[j], s=tu[i]["s"], e=tu[i]["e"]) for i, j in zip(range(i0, i1), range(j0, j1))]
            continue
        s = tu[i0]["s"] if i0 < len(tu) else tu[-1]["e"]
        e = tu[i1 - 1]["e"] if i1 > i0 else (tu[i0]["s"] if i0 < len(tu) else s + 0.2)
        if e - s < 0.08 * (j1 - j0) and ra:                 # chèn thêm từ: lấy bớt thời gian của từ đứng trước
            s = max(ra[-1]["s"] + 0.08, e - 0.12 * (j1 - j0))
            ra[-1]["e"] = s
        tong = sum(len(chu[j]) for j in range(j0, j1))
        t0 = s
        for j in range(j0, j1):
            t1 = t0 + (e - s) * len(chu[j]) / max(tong, 1)
            ra.append(dict(w=chu[j], s=t0, e=t1))
            t0 = t1
    return ra


def to_do(tu):
    """Chỉ số các từ thuộc cụm nhấn."""
    s = [sach(w["w"]) for w in tu]
    out = set()
    for cn in NHAN:
        p = cn.lower().split()
        for i in range(len(s) - len(p) + 1):
            if s[i:i + len(p)] == p:
                out.update(range(i, i + len(p)))
    return out


def gio(t):
    return "%d:%02d:%05.2f" % (t // 3600, (t % 3600) // 60, t % 60)


def ass(tu, f):
    do = to_do(tu)
    dau = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 540\nPlayResY: 960\nWrapStyle: 2\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,"
           "ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           "Style: Ro,Segoe UI Black,50,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,5,30,30,0,1\n\n"
           "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n")
    dong = []
    cs = cum(tu)
    i = 0
    for k, c in enumerate(cs):
        a = c[0]["s"]
        b = cs[k + 1][0]["s"] if k + 1 < len(cs) and cs[k + 1][0]["s"] - c[-1]["e"] < 0.35 else c[-1]["e"] + 0.12
        chu = []
        for w in c:
            t = w["w"].strip().rstrip(".,;:")
            chu.append("{\\c&H2A1FE8&}%s{\\c&HFFFFFF&}" % t if i in do else t)
            i += 1
        dong.append("Dialogue: 0,%s,%s,Ro,,0,0,0,,{\\pos(270,655)\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)}%s" % (gio(a), gio(b), " ".join(chu)))
    io.open(f, "w", encoding="utf-8").write(dau + "\n".join(dong) + "\n")
    return len(dong)


def main():
    kd, giong, moc, ra = sys.argv[1:5]
    fps = int(sys.argv[5]) if len(sys.argv) > 5 else 24
    tong = 54.93
    n = int(round(tong * fps)) + 1
    thieu = [f for f in range(1, n + 1) if not os.path.exists(os.path.join(kd, "%05d.png" % f))]
    if thieu:
        sys.exit("Thiếu %d khung, ví dụ %s" % (len(thieu), thieu[:8]))
    thu = os.path.dirname(os.path.abspath(ra))
    tu = json.load(io.open(moc, encoding="utf-8"))
    kb = os.path.join(os.path.dirname(os.path.abspath(moc)), "kich-ban.md")
    if os.path.exists(kb):
        tu = chuan_chu(tu, kb)
    so = ass(tu, os.path.join(thu, "phu_de.ass"))
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.abspath(os.path.join(kd, "%05d.png")), "-i", os.path.abspath(giong),
           "-vf", "ass=phu_de.ass,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-af", "apad",
           "-c:a", "aac", "-b:a", "160k", "-t", "%.3f" % tong, "-map_metadata", "-1", "-movflags", "+faststart", os.path.abspath(ra)]
    subprocess.run(cmd, check=True, cwd=thu)
    print("ghép xong", ra, round(os.path.getsize(ra) / 1e6, 2), "MB,", so, "cụm phụ đề")


if __name__ == "__main__":
    main()
