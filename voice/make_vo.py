"""Voice-over for the Cicada reel: strong male voice from the local VoiceStudio API (voice design
by instruct), heard back by Whisper (medium, vi) and retried on other seeds when words come out wrong.
Writes takes/<id>.wav and timing.json (duration + word start/end per line) for the composition.

Usage: py -3.10 voice/make_vo.py [--force] [--only l1,l2]   (VoiceStudio must be running on :3900)
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
import wave
from pathlib import Path

import requests
import whisper

API = "http://127.0.0.1:3900/generate"
INSTRUCT = "male, middle-aged, low pitch"
SPEED = "1.05"
SEEDS = (7, 21, 42, 99, 123, 256)
MAX_MISSES = 1  # words allowed to differ (Whisper mishears English tech terms)
HERE = Path(__file__).resolve().parent
TAKES = HERE / "takes"

# (id, text sent to TTS) — English terms spelled the way a Vietnamese reader says them.
LINES: tuple[tuple[str, str], ...] = (
    ("l1", "Một cuộc họp, người nói tiếng Anh, người nói tiếng Việt. Thay vì thuê phiên dịch, "
           "mình tự build một phiên dịch viên từ mã nguồn mở, gói gọn trong một file chín mươi mê ga."),
    ("l2", "Cài đặt dot net mười, chạy bộ test: hai trăm hai mươi ba bài, qua hết. Đóng gói thành một file cho Windows, "
           "thêm một bản cho Android. Còn iPhone thì chịu, phải có máy Mac."),
    ("l3", "Bản gốc chưa có tiếng Việt. Mình thêm đúng một dòng vào danh sách ngôn ngữ, mượn giọng đọc của Windows. "
           "Thử thật: Việt sang Anh đúng, Anh sang Việt cũng đúng."),
    ("l4", "Dựng một cuộc họp giả: hai giọng tiếng Anh, một giọng tiếng Việt. Kết quả: mười trên mười câu đúng, "
           "tự tách được hai người nói, và cuối buổi tự viết biên bản tiếng Việt."),
    ("l5", "Nhưng đừng tin chữ miễn phí. Bạn vẫn cần key AI, trả tiền theo lượt dùng. Muốn người bên kia nghe được bản dịch, "
           "phải cài thêm cáp âm thanh ảo. Và với Google Meet, bạn phải tự bấm dừng."),
    ("l6", "Theo dõi để xem thêm những công cụ mã nguồn mở chạy được thật."),
)


def norm(text: str) -> list[str]:
    text = unicodedata.normalize("NFC", text.lower())
    return re.sub(r"[^\w\s]", " ", text).split()


def misses(heard: str, text: str) -> int:
    """Words of the script missing from what Whisper heard, plus half the length gap."""
    a, b = norm(heard), norm(text)
    pool = list(a)
    miss = 0
    for w in b:
        if w in pool:
            pool.remove(w)
        else:
            miss += 1
    return miss + abs(len(a) - len(b)) // 2


def generate(text: str, seed: int) -> bytes:
    resp = requests.post(API, timeout=600, data={
        "text": text, "language": "Vietnamese", "instruct": INSTRUCT, "speed": SPEED, "seed": str(seed),
    })
    resp.raise_for_status()
    return resp.content


def duration(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def words_of(result: dict) -> list[dict]:
    return [
        {"w": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
        for seg in result["segments"] for w in seg.get("words", [])
    ]


def make_line(model, line_id: str, text: str, force: bool) -> dict:
    path = TAKES / f"{line_id}.wav"
    best_path = TAKES / f"{line_id}.best.wav"
    best: dict | None = None
    for seed in SEEDS:
        if force or not path.exists():
            path.write_bytes(generate(text, seed))
        result = model.transcribe(str(path), language="vi", word_timestamps=True)
        heard = result["text"].strip()
        miss = misses(heard, text)
        entry = {"id": line_id, "text": text, "seed": seed, "heard": heard, "misses": miss,
                 "dur": round(duration(path), 3), "words": words_of(result)}
        print(f"{line_id} seed {seed}: misses {miss} | {heard}", flush=True)
        if best is None or miss < best["misses"]:
            best = entry
            best_path.write_bytes(path.read_bytes())
        if miss <= MAX_MISSES:
            break
        force = True
    best_path.replace(path)
    return best


def main() -> None:
    force = "--force" in sys.argv
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    TAKES.mkdir(parents=True, exist_ok=True)
    timing_path = HERE / "timing.json"
    timing = json.loads(timing_path.read_text(encoding="utf-8")) if timing_path.exists() else {}
    model = whisper.load_model("medium")
    for line_id, text in LINES:
        if only and line_id not in only:
            continue
        timing[line_id] = make_line(model, line_id, text, force or bool(only))
        timing_path.write_text(json.dumps(timing, ensure_ascii=False, indent=1), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
