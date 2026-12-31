#!/usr/bin/env python3
"""本地合成 10 秒喜庆国风 BGM + 转场音效，并混入 TTS 祝福朗读（人声段自动压低 BGM）"""
import argparse
import json
import subprocess
import wave

import numpy as np

SR = 44100
DUR = 10.0
N = int(SR * DUR)
BEAT = DUR / 16.0


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(freq, dur, amp):
    t = np.arange(int(dur * SR)) / SR
    attack = np.minimum(1.0, t / 0.006)
    env = attack * np.exp(-t * (2.4 / max(dur, 0.3) + 1.0))
    ph = 2 * np.pi * freq * t * (1 + 0.0025 * np.sin(2 * np.pi * 4.8 * t))
    w = (np.sin(ph) + 0.40 * np.sin(2 * ph) * np.exp(-t * 5)
         + 0.18 * np.sin(3 * ph) * np.exp(-t * 7)
         + 0.08 * np.sin(4 * ph) * np.exp(-t * 9))
    return amp * env * w


def bell(freq, dur=1.5, amp=0.14):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 3.4)
    return amp * env * (np.sin(2 * np.pi * freq * t)
                        + 0.5 * np.sin(2 * np.pi * 2.76 * freq * t) * np.exp(-t * 6)
                        + 0.3 * np.sin(2 * np.pi * 5.40 * freq * t) * np.exp(-t * 9))


def thump(freq=64, dur=0.22, amp=0.16):
    t = np.arange(int(dur * SR)) / SR
    f = freq * (1 + 0.8 * np.exp(-t * 30))
    return amp * np.exp(-t * 18) * np.sin(2 * np.pi * np.cumsum(f) / SR)


def click(amp=0.045):
    t = np.arange(int(0.09 * SR)) / SR
    noise = np.convolve(np.random.default_rng(7).normal(0, 1, len(t)), np.ones(12) / 12, mode="same")
    return amp * np.exp(-t * 70) * (noise * 0.5 + np.sin(2 * np.pi * 1250 * t) * 0.6)


def swoosh(dur=0.5, amp=0.075):
    t = np.arange(int(dur * SR)) / SR
    noise = np.convolve(np.random.default_rng(11).normal(0, 1, len(t)), np.ones(8) / 8, mode="same")
    return amp * (np.sin(np.pi * t / dur) ** 2) * noise


def build_bgm(transitions):
    bgm = np.zeros((N, 2), dtype=np.float64)

    def add(sig, t0, pan=0.0):
        i0 = int(t0 * SR)
        if i0 >= N:
            return
        n = min(len(sig), N - i0)
        bgm[i0:i0 + n, 0] += sig[:n] * (1 - max(0.0, pan))
        bgm[i0:i0 + n, 1] += sig[:n] * (1 + min(0.0, pan))

    melody = [
        (76, 0.0, 0.80), (79, 0.5, 0.80), (81, 1.0, 1.30), (79, 2.0, 0.80), (76, 2.5, 0.80), (74, 3.0, 1.30),
        (76, 4.0, 0.80), (79, 4.5, 0.80), (81, 5.0, 1.30), (79, 6.0, 0.80), (76, 6.5, 0.80), (74, 7.0, 1.30),
        (81, 8.0, 0.80), (79, 8.5, 0.80), (76, 9.0, 1.30), (74, 10.0, 0.80), (76, 10.5, 0.80), (79, 11.0, 1.30),
        (76, 12.0, 0.80), (74, 12.5, 0.80), (72, 13.0, 1.70), (74, 14.3, 0.55), (72, 15.0, 1.65),
    ]
    for m, b, d in melody:
        add(pluck(midi(m), d * BEAT, 0.22), b * BEAT, pan=0.12)
    for k in range(16):
        add(pluck(midi(48 if k % 4 in (0, 1) else 55), 0.9, 0.085), k * BEAT, pan=-0.15)
    t = np.arange(N) / SR
    pad = (0.5 * np.sin(2 * np.pi * midi(48) * t) + 0.3 * np.sin(2 * np.pi * midi(55) * t)
           + 0.25 * np.sin(2 * np.pi * midi(64) * t))
    pad_env = np.minimum(1, t / 0.8) * np.minimum(1, (DUR - t) / 1.0)
    add(0.05 * pad * pad_env, 0.0)
    for k in range(16):
        add(click(0.045 if k % 2 == 0 else 0.03), k * BEAT, pan=0.22)
        if k in (0, 4, 8, 12, 15):
            add(thump(0.16 if k != 15 else 0.12), k * BEAT)
    add(bell(1568, 1.5, 0.10), 0.15, pan=-0.2)
    for i, tp in enumerate(transitions):
        add(bell([1760, 2093, 1568, 2093][i % 4], 1.5, 0.11), tp, pan=0.22)
        add(swoosh(0.55, 0.055), tp - 0.25)
    bgm[:int(0.08 * SR)] *= np.linspace(0, 1, int(0.08 * SR))[:, None]
    fade = int(0.7 * SR)
    bgm[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.2
    return bgm


def read_tts(path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"
    ])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--tts", help="TTS 音频文件（mp3/wav），提供则混入并做 ducking")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cfg = json.load(open(args.config, encoding="utf-8"))
    dur = float(cfg.get("layout_duration", DUR))
    bgm = build_bgm(cfg["transitions"])
    mix = bgm.copy()

    if args.tts and cfg["audio"]["tts"]:
        voice = read_tts(args.tts)
        peak = np.max(np.abs(voice)) or 1.0
        voice = voice / peak * 0.72
        start = float(cfg["audio"]["tts_start"])
        i0 = int(start * SR)
        n = min(len(voice), N - i0)
        if n > 0:
            # 人声段平滑压低 BGM
            ramp = int(0.25 * SR)
            duck = np.ones(N)
            a, b = max(0, i0 - ramp), min(N, i0 + n + ramp)
            for k in range(a, b):
                if k < i0:
                    w = (k - a) / max(1, i0 - a)
                elif k > i0 + n:
                    w = (b - k) / max(1, b - (i0 + n))
                else:
                    w = 1.0
                duck[k] = 1 - (1 - cfg["audio"]["bgm_duck"]) * w
            mix *= duck[:, None]
            mix[i0:i0 + n, 0] += voice[:n]
            mix[i0:i0 + n, 1] += voice[:n]

    peak = np.max(np.abs(mix)) or 1.0
    mix = mix / peak * 0.88
    with wave.open(args.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    print("audio written", args.out)


if __name__ == "__main__":
    main()
