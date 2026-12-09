"""Phiên âm giọng đọc, lấy mốc từng từ bằng faster-whisper large-v3.
python phien_am.py <giong.wav|mp4> <ra.json>
Ra: danh sách {"w": từ, "s": giây bắt đầu, "e": giây kết thúc}; in thêm số từ, độ dài, từ/phút.
Theo luật kênh: vad_filter=True, min_silence_duration_ms=200. Cần: pip install faster-whisper numpy, và ffmpeg trong PATH
"""
import io, json, subprocess, sys

import numpy as np

from faster_whisper import WhisperModel


def doc_tieng(path):
    """Đọc âm thanh bằng ffmpeg thành mảng float32 16 kHz mono (tránh phụ thuộc bản PyAV của faster-whisper)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def chay(path, dev, kieu):
    m = WhisperModel("large-v3", device=dev, compute_type=kieu)
    segs, info = m.transcribe(doc_tieng(path), language="vi", word_timestamps=True, vad_filter=True,
                              vad_parameters={"min_silence_duration_ms": 200})
    words = []
    for sg in segs:
        for w in sg.words:
            words.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)})
    return words


def main():
    src, out = sys.argv[1], sys.argv[2]
    try:
        words = chay(src, "cuda", "float16")
    except Exception as ex:  # không có GPU/thư viện CUDA thì chạy CPU
        print("GPU không dùng được (%s), chuyển CPU" % type(ex).__name__, flush=True)
        words = chay(src, "cpu", "int8")
    with io.open(out, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=0)
    dur = words[-1]["e"] - words[0]["s"]
    print("%d từ, %.1f s, %.0f từ/phút" % (len(words), dur, len(words) / dur * 60))


if __name__ == "__main__":
    main()
