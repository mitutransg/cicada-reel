"""Fill index.tpl.html with the voice timing -> index.html.

Reads ../voice/timing.json (from voice/make_vo.py), copies the takes into assets/audio, lays the
six lines out as scenes (lead-in + narration + tail), and builds karaoke captions whose phrase
times come from Whisper's word timestamps (mapped by relative character position, since the
spoken text spells numbers out and the captions show digits).

Usage: python build.py
"""
from __future__ import annotations

import json
import re
import shutil
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOICE = HERE.parent / "voice"
LEAD, TAIL, OUTRO_TAIL = 0.3, 0.5, 1.6
MAX_CHUNK_WORDS = 6
SPLIT = re.compile(r"[,.:](?=\s|$)")

# What the captions show; same punctuation as the spoken line in voice/make_vo.py.
DISPLAY = {
    "l1": "Một cuộc họp, người nói tiếng Anh, người nói tiếng Việt. Thay vì thuê phiên dịch, "
          "mình tự build một phiên dịch viên từ mã nguồn mở, gói gọn trong một file 90 MB.",
    "l2": "Cài đặt .NET 10, chạy bộ test: 223 bài, qua hết. Đóng gói thành một file cho Windows, "
          "thêm một bản cho Android. Còn iPhone thì chịu, phải có máy Mac.",
    "l3": None,
    "l4": "Dựng một cuộc họp giả: hai giọng tiếng Anh, một giọng tiếng Việt. Kết quả: 10/10 câu đúng, "
          "tự tách được hai người nói, và cuối buổi tự viết biên bản tiếng Việt.",
    "l5": None,
    "l6": None,
}


def phrases(text: str) -> list[str]:
    return [p.strip() for p in SPLIT.split(text) if p.strip()]


def time_at(frac: float, words: list[dict]) -> float:
    """Start time of the word sitting at relative character position `frac` of the heard text."""
    total = sum(len(w["w"]) + 1 for w in words)
    acc = 0
    for w in words:
        if acc / total >= frac - 1e-6:
            return w["start"]
        acc += len(w["w"]) + 1
    return words[-1]["start"]


def line_captions(entry: dict, display: str, offset: float) -> list[dict]:
    spoken = entry["text"]
    sp, dp = phrases(spoken), phrases(display)
    if len(sp) != len(dp):
        raise ValueError(f"{entry['id']}: {len(sp)} spoken phrases vs {len(dp)} display phrases")
    words = entry["words"]
    end_of_line = words[-1]["end"] + 0.15
    starts, pos = [], 0
    for p in sp:
        idx = spoken.index(p, pos)
        starts.append(time_at(idx / len(spoken), words))
        pos = idx + len(p)
    caps = []
    for i, p in enumerate(dp):
        t0 = starts[i]
        t1 = starts[i + 1] if i + 1 < len(dp) else end_of_line
        toks = p.split()
        chunks = [toks[k:k + MAX_CHUNK_WORDS] for k in range(0, len(toks), MAX_CHUNK_WORDS)]
        if len(chunks) > 1 and len(chunks[-1]) < 3:  # balance a short tail chunk
            merged = chunks[-2] + chunks[-1]
            half = (len(merged) + 1) // 2
            chunks[-2:] = [merged[:half], merged[half:]]
        n = len(toks)
        k0 = 0
        for ch in chunks:
            c0 = t0 + (t1 - t0) * k0 / n
            c1 = t0 + (t1 - t0) * (k0 + len(ch)) / n
            ws = [{"w": w, "s": round(offset + c0 + (c1 - c0) * j / len(ch), 3)} for j, w in enumerate(ch)]
            caps.append({"start": round(offset + c0, 3), "end": round(offset + c1, 3), "words": ws})
            k0 += len(ch)
    return caps


def main() -> None:
    timing = json.loads((VOICE / "timing.json").read_text(encoding="utf-8"))
    audio_dir = HERE / "assets" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    sections, captions, audio = [], [], []
    cursor = 0.0
    for n, lid in enumerate(["l1", "l2", "l3", "l4", "l5", "l6"], start=1):
        e = timing[lid]
        tail = OUTRO_TAIL if lid == "l6" else TAIL
        dur = round(LEAD + e["dur"] + tail, 3)
        vo_start = round(cursor + LEAD, 3)
        sections.append({"id": f"s{n}", "start": round(cursor, 3), "dur": dur})
        shutil.copyfile(VOICE / "takes" / f"{lid}.wav", audio_dir / f"{lid}.wav")
        audio.append(f'<audio id="vo{n}" src="assets/audio/{lid}.wav" data-start="{vo_start}" '
                     f'data-duration="{e["dur"]}" data-track-index="3"></audio>')
        captions += line_captions(e, DISPLAY[lid] or e["text"], vo_start)
        cursor += dur
    total = round(cursor, 3)

    caps_html = "".join(
        f'<div class="cap" id="cap{i}"><div class="cap-in">'
        + " ".join(f'<span class="cw" id="cap{i}w{j}">{escape(w["w"])}</span>' for j, w in enumerate(c["words"]))
        + "</div></div>"
        for i, c in enumerate(captions)
    )
    html = (HERE.parent / "index.tpl.html").read_text(encoding="utf-8")
    html = html.replace("{{TOTAL}}", str(total)).replace("{{CAPS}}", caps_html)
    html = html.replace("{{AUDIO}}", "\n      ".join(audio))
    data = {"total": total, "sections": sections, "captions": captions}
    html = html.replace("{{DATA}}", json.dumps(data, ensure_ascii=False))
    for s in sections:
        html = html.replace(f"{{{{{s['id']}.start}}}}", str(s["start"])).replace(f"{{{{{s['id']}.dur}}}}", str(s["dur"]))
    if "{{" in html:
        raise ValueError("unfilled placeholder left in index.html")
    (HERE / "index.html").write_text(html, encoding="utf-8")
    print(f"index.html: {total}s, {len(sections)} scenes, {len(captions)} captions")


if __name__ == "__main__":
    main()
