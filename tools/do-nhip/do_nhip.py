"""Đo cắt cảnh và chuyển động máy trực tiếp trên tệp video (OpenCV + numpy). Được chin_chi_so.py gọi.
Định nghĩa các ngưỡng nằm trong docstring của chin_chi_so.py. Cần: pip install opencv-python numpy
"""
import cv2
import numpy as np

W, H = 270, 480           # kích thước đo chuyển động
DIEM_CAT = 24.0           # điểm chênh màu HSV tối thiểu để là điểm cắt
TI_LE_CAT = 2.2           # và phải lớn hơn bấy nhiêu lần trung vị 8 khung lân cận
CANH_MIN_S = 0.2          # cảnh ngắn hơn thì không cắt
DAI_PHU_DE = (0.60, 0.80)  # dải chiều cao (phụ đề) bỏ qua khi đo chuyển động
S_KEP = (0.9, 1.1)
D_KEP = 25.0              # px


def chuoi(flags):
    """Độ dài dãy True liên tiếp dài nhất."""
    best = cur = 0
    for f in flags:
        cur = cur + 1 if f else 0
        best = max(best, cur)
    return best


def _mo(path):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise IOError("Không mở được video: %s" % path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        cap.release()
        raise IOError("Không đọc được fps: %s" % path)
    return cap, fps


def _nho(frame):
    return cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA)


def _diem_chenh(path):
    """Lượt 1: điểm chênh màu HSV trung bình giữa mỗi khung và khung trước (khung đầu = 0)."""
    cap, fps = _mo(path)
    scores, prev = [], None
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        hsv = cv2.cvtColor(_nho(fr), cv2.COLOR_BGR2HSV)
        scores.append(0.0 if prev is None else float(np.mean(cv2.absdiff(hsv, prev))))
        prev = hsv
    cap.release()
    if not scores:
        raise IOError("Video không có khung hình: %s" % path)
    return scores, fps


def _tim_cat(scores, fps):
    """Chỉ số khung bắt đầu mỗi cảnh."""
    min_f = max(1, int(round(CANH_MIN_S * fps)))
    cuts = [0]
    for i in range(1, len(scores)):
        nb = [scores[j] for j in range(max(0, i - 4), min(len(scores), i + 5)) if j != i]
        med = float(np.median(nb)) if nb else 0.0
        if scores[i] > DIEM_CAT and scores[i] > TI_LE_CAT * med and i - cuts[-1] >= min_f:
            cuts.append(i)
    return cuts


def _bien_doi(prev, cur, mask):
    """(tỉ lệ phóng s, dx, dy, góc xoay độ) của tâm khung giữa hai khung xám liên tiếp."""
    ident = (1.0, 0.0, 0.0, 0.0)
    pts = cv2.goodFeaturesToTrack(prev, maxCorners=200, qualityLevel=0.01, minDistance=7, mask=mask)
    if pts is None or len(pts) < 8:
        return ident
    nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, pts, None)
    if nxt is None:
        return ident
    ok = st.ravel() == 1
    if ok.sum() < 6:
        return ident
    m, _ = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if m is None:
        return ident
    a, b = float(m[0, 0]), float(m[1, 0])
    s = float(np.hypot(a, b))
    ang = float(np.degrees(np.arctan2(b, a)))
    cx, cy = W / 2.0, H / 2.0
    dx = float(m[0, 0] * cx + m[0, 1] * cy + m[0, 2] - cx)
    dy = float(m[1, 0] * cx + m[1, 1] * cy + m[1, 2] - cy)
    s = min(max(s, S_KEP[0]), S_KEP[1])
    dx = min(max(dx, -D_KEP), D_KEP)
    dy = min(max(dy, -D_KEP), D_KEP)
    return (s, dx, dy, ang)


def canh_va_chuyen_dong(path):
    """Trả (độ dài video giây, danh sách cảnh). Mỗi cảnh: len (s), zoom (%/s), pan (%/s), roll (độ/s), manh, tinh."""
    scores, fps = _diem_chenh(path)
    cuts = _tim_cat(scores, fps)
    n = len(scores)
    ends = cuts[1:] + [n]
    cut_set = set(cuts)

    mask = np.full((H, W), 255, np.uint8)
    mask[int(H * DAI_PHU_DE[0]):int(H * DAI_PHU_DE[1]), :] = 0

    cap, _ = _mo(path)
    trans = [None] * n
    prev = None
    for i in range(n):
        ok, fr = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(_nho(fr), cv2.COLOR_BGR2GRAY)
        if prev is not None and i not in cut_set:
            trans[i] = _bien_doi(prev, gray, mask)
        prev = gray
    cap.release()

    shots = []
    for a, b in zip(cuts, ends):
        L = (b - a) / fps
        Ld = max(L, 0.2)
        ts = [t for t in trans[a:b] if t is not None]
        zoom = abs(float(np.prod([t[0] for t in ts])) - 1.0) / Ld * 100 if ts else 0.0
        pan = sum(np.hypot(t[1], t[2]) for t in ts) / W / Ld * 100 if ts else 0.0
        roll = abs(sum(t[3] for t in ts)) / Ld if ts else 0.0
        shots.append({"len": L, "zoom": float(zoom), "pan": float(pan), "roll": float(roll),
                      "manh": bool(pan > 20 or zoom > 25 or roll > 6),
                      "tinh": bool(pan < 5 and zoom < 8 and roll < 2)})
    return n / fps, shots
