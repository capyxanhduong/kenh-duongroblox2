"""Tập 2: tổng hợp nhạc nền + tiếng động (tự sinh bằng numpy, không dùng mẫu âm thanh ngoài) và trộn với giọng đọc.

python tap2_am.py <giong.mp3> <ra.wav> [--rieng]     (cần numpy; chạy bằng python của venv-whisper)

--rieng: ghi thêm <ra>_nhac.wav và <ra>_sfx.wav để soi.
Nhạc nền để khoảng -26 dB so với giọng đọc (tự hạ còn -28 khi có lời, -24 ở chỗ nghỉ); im hẳn 129,0-132,2 s.
Mốc giây theo hình và mốc từng từ của giọng đọc tập này.
"""
import subprocess
import sys
import wave

import numpy as np

SR = 48000
TONG = 169.456
IM = (129.0, 132.2)                                   # "3 giây im phăng phắc": nhạc và tiếng động tắt hẳn
N = int(round(TONG * SR))
rng = np.random.default_rng(2)


def hz(midi):
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def t_(d):
    return np.arange(int(round(d * SR))) / SR


def bao(n, vao, ra):
    """Bao biên độ: vào/ra êm theo cos."""
    e = np.ones(n)
    a, b = min(int(vao * SR), n), min(int(ra * SR), n)
    if a:
        e[:a] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))
    if b:
        e[-b:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))
    return e


def loc(x, thap=None, cao=None):
    """Lọc dải bằng FFT, sườn mềm (không rè, không chói)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    g = np.ones_like(f)
    if thap:
        g *= 1.0 / (1.0 + (f / thap) ** 4)
    if cao:
        g *= (f / cao) ** 4 / (1.0 + (f / cao) ** 4)
    return np.fft.irfft(X * g, len(x))


def on(d, thap=None, cao=None):
    x = loc(rng.standard_normal(int(round(d * SR))), thap, cao)
    return x / (np.abs(x).max() + 1e-9)


def dat(buf, t, x, g=1.0, lech=0.0):
    """Cộng tiếng x (mono) vào buf stereo tại giây t; lech -1..1."""
    i = int(t * SR)
    n = min(len(x), N - i)
    if n <= 0:
        return
    buf[i:i + n, 0] += x[:n] * g * (1 - max(lech, 0.0))
    buf[i:i + n, 1] += x[:n] * g * (1 + min(lech, 0.0))


# ------------------------------------------------------------ nhạc cụ
def nen_hop_am(notes, d, vao=2.0, ra=2.5, sang=0.25):
    """Tấm nền (pad): mỗi nốt là vài sin lệch nhẹ + hoạ âm nhỏ."""
    t = t_(d)
    x = np.zeros_like(t)
    for m in notes:
        f = hz(m)
        for lech in (-0.18, 0.0, 0.21):
            p = rng.uniform(0, 6.28)
            x += np.sin(2 * np.pi * (f + lech) * t + p) + sang * np.sin(4 * np.pi * (f + lech) * t + p) \
                + 0.35 * sang * np.sin(6 * np.pi * (f + lech) * t + p)
    x *= 1.0 + 0.10 * np.sin(2 * np.pi * 0.11 * t)
    return x * bao(len(t), vao, ra) / (len(notes) * 3)


def chuong(m, d=2.8):
    t = t_(d)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.30 * np.sin(2 * np.pi * 2.01 * f * t) * np.exp(-3 * t) \
        + 0.12 * np.sin(2 * np.pi * 3.98 * f * t) * np.exp(-6 * t)
    return x * np.exp(-2.0 * t) * bao(len(t), 0.008, 0.4)


def gay(m, d=0.34):
    """Tiếng gảy trầm cho ostinato căng thẳng."""
    t = t_(d)
    f = hz(m)
    x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in range(1, 6))
    return x * np.exp(-9 * t) * bao(len(t), 0.006, 0.06)


def trong_tram(d=0.45):
    t = t_(d)
    f = 45 + 55 * np.exp(-22 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-9 * t) * bao(len(t), 0.004, 0.1)


# ------------------------------------------------------------ nhạc nền 3 cung bậc
def nhac():
    buf = np.zeros((N, 2))

    # 1) bí ẩn trầm 0-89,5 s: Rê thứ, đổi hợp âm mỗi 8 s, chuông thưa
    hop = [(38, 50, 53, 57), (34, 46, 53, 58), (31, 43, 50, 58), (33, 45, 52, 57)]
    t, k = 0.0, 0
    while t < 89.0:
        d = min(9.5, 90.5 - t)
        dat(buf, t, nen_hop_am(hop[k % 4], d, 2.2, 2.4, 0.18), 1.0)
        for j, m in enumerate(((74, 77, 81), (77, 74, 82), (74, 79, 70), (76, 73, 69))[k % 4]):
            dat(buf, t + 1.4 + j * 2.3, chuong(m), 0.14, (-0.5, 0.45, 0.1)[j])
        t += 8.0
        k += 1

    # 2) căng thẳng dồn dập 90-124,2 s: nền trầm dâng dần, gảy nốt móc đơn nhanh dần, trống trầm
    dat(buf, 89.2, nen_hop_am((38, 45, 50), 36.0, 2.0, 1.2, 0.30), 0.85)
    dat(buf, 104.0, nen_hop_am((39, 51, 58), 21.0, 6.0, 1.0, 0.35), 0.55)
    dat(buf, 114.0, nen_hop_am((62, 63, 69), 11.0, 5.0, 0.6, 0.15), 0.28)
    mau = (50, 50, 57, 50, 53, 50, 56, 55)
    t, i = 90.0, 0
    while t < 123.9:
        muc = (t - 90.0) / 34.0
        buoc = 0.30 - 0.10 * muc                        # nhanh dần
        dat(buf, t, gay(mau[i % 8] + (1 if t > 113 else 0)), 0.30 + 0.30 * muc, 0.25 if i % 2 else -0.25)
        if i % 4 == 0:
            dat(buf, t, trong_tram(), 0.55 + 0.35 * muc)
        t += buoc
        i += 1
    buf[int(124.15 * SR):int(124.7 * SR)] *= np.linspace(1, 0.15, int(124.7 * SR) - int(124.15 * SR))[:, None]
    buf[int(124.7 * SR):int(132.2 * SR)] = 0.0
    dat(buf, 124.6, nen_hop_am((38, 45), IM[0] - 124.6, 0.6, 1.6, 0.10), 0.5)          # dư âm sau cú sập

    # 3) bình minh ấm, mở rộng dần 132,2 s đến hết: Rê trưởng
    sang = [(50, 57, 62, 66), (43, 55, 59, 62), (47, 54, 59, 62), (45, 57, 61, 64)]
    t, k = IM[1], 0
    while t < TONG - 1.0:
        d = min(7.6, TONG - t)
        muc = min(1.0, 0.45 + (t - IM[1]) / 25.0)
        dat(buf, t, nen_hop_am(sang[k % 4], d, 1.8 if k else 3.0, 1.8, 0.30), 1.0 * muc)
        dat(buf, t, nen_hop_am([m + 12 for m in sang[k % 4][1:]], d, 2.5, 2.0, 0.12), 0.45 * muc)
        notes = [m + 12 for m in sang[k % 4]] + [sang[k % 4][2] + 24, sang[k % 4][1] + 24]
        for j in range(10):
            dat(buf, t + 0.3 + j * 0.62, chuong(notes[(j * 5 + k) % len(notes)], 2.0), 0.10 * muc, 0.5 * np.sin(j * 1.9))
        t += 6.4
        k += 1
    n = int(2.2 * SR)
    buf[-n:] *= bao(n, 0, 2.2)[:, None]
    return buf


# ------------------------------------------------------------ tiếng động
def sfx():
    buf = np.zeros((N, 2))

    def cua_dong(t):                                    # cửa đá đóng sầm
        a = t_(1.6)
        than = np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-14 * a)) / SR) * np.exp(-4.5 * a)
        vo = on(1.6, thap=700) * np.exp(-11 * a)
        rung = on(1.6, thap=180) * np.exp(-3 * a)
        dat(buf, t, (than + 0.55 * vo + 0.45 * rung) * bao(len(a), 0.004, 0.3), 0.85)

    def bung_sang(t):                                   # chớp sáng: tiếng "vút" sáng + chuông
        a = t_(2.2)
        vut = on(2.2, thap=3200, cao=500) * np.minimum(a / 0.6, 1.0) ** 2 * np.exp(-np.maximum(a - 0.6, 0) * 3)
        dat(buf, t, vut * bao(len(a), 0.05, 0.4), 0.22)
        for j, m in enumerate((74, 81, 86)):
            dat(buf, t + 0.45 + j * 0.07, chuong(m, 2.2), 0.16, (-0.4, 0.0, 0.4)[j])

    def chap_chon(t, d):                                # đèn chập chờn: lách tách điện
        x = t
        while x < t + d:
            a = t_(rng.uniform(0.03, 0.10))
            tach = (np.sin(2 * np.pi * 120 * a) * 0.6 + on(len(a) / SR, thap=2400, cao=300) * 0.7) * bao(len(a), 0.004, 0.02)
            dat(buf, x, tach, rng.uniform(0.12, 0.26), rng.uniform(-0.6, 0.6))
            x += rng.uniform(0.09, 0.28)

    def may_no(a0, a1):                                 # máy phát rè nhẹ phía sau
        a = t_(a1 - a0)
        u = sum(np.sin(2 * np.pi * f * a) * g for f, g in ((55, 1.0), (110.4, 0.45), (165.2, 0.18)))
        u = u * (1.0 + 0.30 * np.sin(2 * np.pi * 7.0 * a)) + 1.3 * on(a1 - a0, thap=260)
        dat(buf, a0, u * bao(len(a), 3.0, 2.0), 0.045)

    def cau_dao(t):                                     # RẦM
        a = t_(2.6)
        no = np.sin(2 * np.pi * np.cumsum(32 + 90 * np.exp(-18 * a)) / SR) * np.exp(-2.6 * a)
        kim = sum(np.sin(2 * np.pi * f * a) for f in (187, 293, 431)) / 3 * np.exp(-6 * a)
        vo = on(2.6, thap=1500) * np.exp(-14 * a)
        dat(buf, t, (no + 0.35 * kim + 0.6 * vo) * bao(len(a), 0.003, 0.5), 1.0)
        b = t_(1.6)
        dat(buf, t + 0.95, np.sin(2 * np.pi * np.cumsum(420 * np.exp(-2.4 * b) + 30) / SR) * bao(len(b), 0.05, 0.5), 0.16)  # điện tụt

    def cua_mo(t, d):                                   # cửa đá nặng kéo mở
        a = t_(d)
        ma = on(d, thap=420, cao=60) * (0.65 + 0.35 * np.sin(2 * np.pi * 6.5 * a) * np.sin(2 * np.pi * 1.3 * a))
        tram = np.sin(2 * np.pi * 41 * a) * 0.6
        dat(buf, t, (ma + tram) * bao(len(a), 0.35, 0.7), 0.50)
        c = t_(0.7)
        dat(buf, t + d - 0.15, (np.sin(2 * np.pi * 52 * c) + on(0.7, thap=300)) * np.exp(-8 * c) * bao(len(c), 0.004, 0.1), 0.45)

    cua_dong(36.32)                                     # khớp hình: cánh cửa sập kín ở chữ "sầm"
    bung_sang(39.55)
    chap_chon(44.0, 3.3)
    may_no(74.0, 117.5)
    cau_dao(124.18)
    cua_mo(151.45, 2.0)
    buf[int(IM[0] * SR):int(IM[1] * SR)] = 0.0
    return buf


# ------------------------------------------------------------ trộn
def doc(duong_dan):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", duong_dan, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                       check=True, capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]


def ghi(duong_dan, x):
    y = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(duong_dan, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(y.tobytes())


def muc_khi_co(x, nguong):
    """RMS của các đoạn 100 ms vượt ngưỡng; trả (rms, mặt nạ theo đoạn)."""
    b = SR // 10
    r = np.array([np.sqrt(np.mean(x[i:i + b] ** 2)) for i in range(0, N, b)])
    co = r > nguong
    return float(np.sqrt(np.mean(r[co] ** 2))), co, r


def main():
    giong, ra = sys.argv[1], sys.argv[2]
    v = doc(giong)
    muc_v, co_loi, _ = muc_khi_co(v.mean(axis=1), 10 ** (-42 / 20))
    b = SR // 10
    # ducking: -28 dB khi có lời, -24 dB khi nghỉ (so với giọng), chuyển êm 0,25 s
    db = np.where(co_loi, -28.0, -24.0)
    g = np.repeat(10 ** (db / 20), b)[:N]
    k = int(0.25 * SR)
    c = np.cumsum(np.pad(g, (k // 2, k - k // 2), mode="edge"))
    g = (c[k:] - c[:-k]) / k
    m = nhac()
    muc_m, _, _ = muc_khi_co(m.mean(axis=1), 1e-4)
    m = m / muc_m * muc_v * g[:, None]
    m[int(IM[0] * SR):int(IM[1] * SR)] = 0.0
    n = int(0.08 * SR)
    m[int(IM[0] * SR) - n:int(IM[0] * SR)] *= np.linspace(1, 0, n)[:, None]
    s = sfx()
    s *= muc_v * 2.6                                    # đỉnh RẦM xấp xỉ đỉnh giọng đọc; các tiếng khác nhỏ hơn nhiều
    tron = v + m + s
    dinh = np.abs(tron).max()
    if dinh > 0.98:
        tron *= 0.98 / dinh                             # chống vỡ tiếng; chuẩn hoá -15 LUFS làm ở tap2_video.py
    ghi(ra, tron)
    if "--rieng" in sys.argv:
        ghi(ra[:-4] + "_nhac.wav", m)
        ghi(ra[:-4] + "_sfx.wav", s)

    def db_(x):
        return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    co_m = np.abs(m).sum(axis=1) > 0
    print("giong khi co loi %.1f dB; nhac TB %.1f dB (thap hon %.1f dB); khoang im nhac+sfx dinh %.6f; dinh tron %.3f"
          % (20 * np.log10(muc_v), db_(m[co_m]), 20 * np.log10(muc_v) - db_(m[co_m]),
             np.abs((m + s)[int(IM[0] * SR):int(IM[1] * SR)]).max(), np.abs(tron).max()))


if __name__ == "__main__":
    main()
