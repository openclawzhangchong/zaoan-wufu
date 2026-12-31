#!/usr/bin/env python3
"""音频合成：默认只放 TTS 祝福朗读（不配任何合成音乐/音效）；
可用 --bgm 指定用户自己挑选的背景音乐文件，自动裁到 10 秒、淡入淡出并在人声段压低。
"""
import argparse
import json
import subprocess
import wave

import numpy as np

SR = 44100
DUR = 10.0
N = int(SR * DUR)


def read_audio(path, mono=True):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", path, "-ar", str(SR),
        "-ac", "1" if mono else "2", "-f", "f32le", "-"
    ])
    arr = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    return arr if mono else arr.reshape(-1, 2)


def fit_stereo(audio, dur=DUR):
    """把任意长度音频裁/补到目标时长，返回 (N, 2)"""
    n = int(dur * SR)
    if audio.ndim == 1:
        stereo = np.stack([audio, audio], axis=1)
    else:
        stereo = audio[:, :2]
    if len(stereo) < n:
        pad = np.zeros((n - len(stereo), 2), dtype=np.float64)
        stereo = np.vstack([stereo, pad])
    return stereo[:n]


def fade_edges(audio, fade_in=0.08, fade_out=0.6):
    a = int(fade_in * SR)
    b = int(fade_out * SR)
    audio[:a] *= np.linspace(0, 1, a)[:, None]
    audio[-b:] *= np.linspace(1, 0, b)[:, None]
    return audio


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--tts", help="TTS 音频文件（mp3/wav）")
    ap.add_argument("--bgm", help="可选：用户自备的背景音乐文件（mp3/wav/m4a）")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    dur = float(cfg.get("layout_duration", DUR))
    n = int(dur * SR)
    acfg = cfg.get("audio", {})
    bgm_path = args.bgm or acfg.get("bgm_path") or ""

    mix = np.zeros((n, 2), dtype=np.float64)

    # 用户自备 BGM（默认没有）
    if bgm_path:
        bgm = fit_stereo(read_audio(bgm_path, mono=False), dur)
        bgm = fade_edges(bgm, 0.15, 0.8)
        bgm = bgm / (np.max(np.abs(bgm)) or 1.0) * 0.30
        mix += bgm

    # TTS 祝福朗读（默认开启）
    if args.tts and acfg.get("tts", True):
        voice = read_audio(args.tts, mono=True)
        voice = voice / (np.max(np.abs(voice)) or 1.0) * 0.82
        start = float(acfg.get("tts_start", 1.0))
        i0 = min(int(start * SR), n)
        k = min(len(voice), n - i0)
        if k < min(len(voice), n - i0):
            print("⚠ TTS 超出成片时长，末尾会被截断，建议提高 --rate 或提前 --tts-start")
        if k > 0:
            if bgm_path:
                # 人声段平滑压低 BGM
                ramp = int(0.25 * SR)
                duck = np.ones(n)
                a, b = max(0, i0 - ramp), min(n, i0 + k + ramp)
                for idx in range(a, b):
                    if idx < i0:
                        w = (idx - a) / max(1, i0 - a)
                    elif idx > i0 + k:
                        w = (b - idx) / max(1, b - (i0 + k))
                    else:
                        w = 1.0
                    duck[idx] = 1 - (1 - float(acfg.get("bgm_duck", 0.3))) * w
                mix *= duck[:, None]
            mix[i0:i0 + k, 0] += voice[:k]
            mix[i0:i0 + k, 1] += voice[:k]

    peak = np.max(np.abs(mix)) or 1.0
    if peak > 0.92:
        mix = mix / peak * 0.90
    with wave.open(args.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    print("audio written", args.out, "| bgm:", bgm_path or "无（仅 TTS）")


if __name__ == "__main__":
    main()
