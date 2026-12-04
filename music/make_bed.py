"""Synthesised background bed for the Cicada reel: dark tech pulse, 100 BPM, A minor.

Kick on the beat, soft off-beat hats, a sub-bass that follows the chords, and a slow pad.
Ducked under the narration using voice/timing.json (gaps between lines come up a little).
No samples, so there is nothing to license. Writes music/bed.wav (44.1 kHz stereo).

Usage: python music/make_bed.py <seconds>
"""
from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM = 100.0
BEAT = 60.0 / BPM
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# Am - F - C - G, one chord per bar (4 beats): (bass root Hz, pad triad Hz)
CHORDS = ((110.0, (220.0, 261.63, 329.63)), (87.31, (174.61, 220.0, 261.63)),
          (130.81, (261.63, 329.63, 392.0)), (98.0, (196.0, 246.94, 293.66)))
RNG = np.random.default_rng(7)


def kick(n: int) -> np.ndarray:
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def hat(n: int) -> np.ndarray:
    t = np.arange(n) / SR
    noise = np.diff(RNG.standard_normal(n), prepend=0)  # crude high-pass
    return noise * np.exp(-t * 60) * 0.25


def pad(freqs: tuple[float, ...], n: int) -> np.ndarray:
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        for det in (-0.6, 0.6):
            out += np.sin(2 * np.pi * (f + det) * t + RNG.uniform(0, 6.28))
    env = np.minimum(1, t / 0.8) * np.minimum(1, (t[-1] - t) / 0.8 + 0.05)
    return out / (2 * len(freqs)) * env


def bass(f: float, n: int) -> np.ndarray:
    t = np.arange(n) / SR
    return np.tanh(1.6 * np.sin(2 * np.pi * f / 2 * t)) * np.exp(-t * 3.0)


def duck_curve(total: int) -> np.ndarray:
    """1.0 between lines, 0.55 while the narrator speaks (mirrors film/build.py's layout)."""
    curve = np.ones(total)
    timing_path = ROOT / "voice" / "timing.json"
    if not timing_path.exists():
        return curve
    lead, tail, cursor = 0.3, 0.5, 0.0
    timing = json.loads(timing_path.read_text(encoding="utf-8"))
    for lid in ("l1", "l2", "l3", "l4", "l5", "l6"):
        d = timing[lid]["dur"]
        a, b = int((cursor + lead) * SR), int((cursor + lead + d) * SR)
        curve[a:b] = 0.55
        cursor += lead + d + (1.6 if lid == "l6" else tail)
    k = int(0.25 * SR)
    return np.convolve(curve, np.ones(k) / k, mode="same")


def main() -> None:
    seconds = float(sys.argv[1])
    total = int(seconds * SR)
    mix = np.zeros((total, 2))
    beat_n, bar_n = int(BEAT * SR), int(4 * BEAT * SR)
    k, h = kick(int(0.5 * SR)), hat(int(0.08 * SR))
    for bar_i, start in enumerate(range(0, total, bar_n)):
        root, triad = CHORDS[bar_i % 4]
        p = pad(triad, min(bar_n + int(0.6 * SR), total - start))
        mix[start:start + len(p), 0] += p * 0.30
        mix[start:start + len(p), 1] += np.roll(p, 220) * 0.30
        for b in range(4):
            s = start + b * beat_n
            if s >= total:
                break
            if bar_i > 0:  # bar 1 is pad only; the kick drops in on bar 2
                seg = k[: total - s]
                mix[s:s + len(seg)] += seg[:, None] * 0.55
            hs = s + beat_n // 2
            if hs < total:
                seg = h[: total - hs]
                mix[hs:hs + len(seg), 0] += seg * 0.8
                mix[hs:hs + len(seg), 1] += seg * 0.5
            bn = bass(root, beat_n)[: total - s]
            mix[s:s + len(bn)] += bn[:, None] * 0.22
    t = np.arange(total) / SR
    fade = np.minimum(1, t / 1.0) * np.minimum(1, (seconds - t) / 2.0)
    mix *= (fade * duck_curve(total))[:, None]
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 10 ** (-14 / 20)  # peak about -14 dBFS: a bed under the voice
    pcm = (mix * 32767).astype("<i2")
    out = HERE / "bed.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"{out} {seconds:.2f}s")


if __name__ == "__main__":
    main()
