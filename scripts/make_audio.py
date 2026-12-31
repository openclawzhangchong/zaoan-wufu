#!/usr/bin/env python3
"""音频合成：默认只放 TTS 祝福朗读（不配任何合成音乐/音效）；
可选 --bgm 指定自备音乐文件或内置免费授权预设，自动裁到 10 秒、淡入淡出并在人声段压低。

内置预设（assets/audio，Mixkit Free License / CC0，免费商用免署名）：
  morning       清晨鸟叫点题 + 轻快春日笛声（日常早安首选）
  morning_dizi  清晨鸟叫 + 中国竹笛真声采样（最贴「笛声」）
  gentle        清晨鸟鸣铺底 + 柔和笛声（舒缓版）
  festive       清晨鸟叫 + 喜庆中国风（元旦/春节）
  birds_only    仅清晨鸟叫（不配乐）
预设中鸟叫只在开头约 2.6 秒轻点一下、不参与人声 ducking，
主音乐在人声段自动压低，保证云扬男声朗读清楚。
"""
import argparse
import json
import os
import subprocess
import wave

import numpy as np

SR = 44100
DUR = 10.0
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(BASE, "assets", "audio")

# name -> (主音乐文件, 鸟叫文件, 主音乐增益, 鸟叫增益, 鸟叫窗口秒)
PRESETS = {
    "morning":      ("happy_spring_mixkit.mp3", "birds_trees_mixkit.mp3",  0.20, 0.16, 2.6),
    "morning_dizi": ("dizi_sample_cc0.ogg",     "birds_trees_mixkit.mp3",  0.18, 0.16, 2.6),
    "gentle":       ("special_days_mixkit.mp3", "birds_singing_mixkit.mp3",0.20, 0.14, 2.6),
    "festive":      ("happy_cny_mixkit.mp3",    "birds_trees_mixkit.mp3",  0.20, 0.15, 2.6),
    "birds_only":   (None,                      "birds_trees_mixkit.mp3",  0.00, 0.22, 8.0),
}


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
    a = min(a, len(audio) // 2)
    b = min(b, len(audio) - a)
    audio[:a] *= np.linspace(0, 1, a)[:, None]
    audio[len(audio) - b:] *= np.linspace(1, 0, b)[:, None]
    return audio


def norm_gain(audio, gain):
    return audio / (np.max(np.abs(audio)) or 1.0) * gain


def load_preset(name, dur):
    """返回 (music_track, birds_track, 描述)"""
    if name not in PRESETS:
        raise ValueError(f"未知 BGM 预设 {name!r}，可选：{', '.join(PRESETS)}")
    music_file, bird_file, mgain, bgain, bwin = PRESETS[name]
    music = np.zeros((int(dur * SR), 2), dtype=np.float64)
    birds = np.zeros((int(dur * SR), 2), dtype=np.float64)
    used = []
    if music_file:
        p = os.path.join(AUDIO_DIR, music_file)
        music = fade_edges(fit_stereo(read_audio(p, mono=False), dur), 0.2, 0.8)
        music = norm_gain(music, mgain)
        used.append(music_file)
    if bird_file:
        p = os.path.join(AUDIO_DIR, bird_file)
        b = fit_stereo(read_audio(p, mono=False), min(bwin, dur))
        b = fade_edges(b, 0.05, min(0.5, bwin / 4))
        b = norm_gain(b, bgain)
        birds[:len(b)] += b
        used.append(f"{bird_file}(前{bwin:.1f}s)")
    return music, birds, name + " [" + " + ".join(used) + "]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--tts", help="TTS 音频文件（mp3/wav）")
    ap.add_argument("--bgm", help="可选：内置预设名（morning/morning_dizi/gentle/festive/birds_only）、"
                                  "自备音乐文件路径，或用逗号分隔多个文件路径")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    dur = float(cfg.get("layout_duration", DUR))
    n = int(dur * SR)
    acfg = cfg.get("audio", {})
    bgm_spec = args.bgm or acfg.get("bgm_path") or ""

    music = np.zeros((n, 2), dtype=np.float64)
    birds = np.zeros((n, 2), dtype=np.float64)
    has_bgm = False
    bgm_desc = "无（仅 TTS）"

    if bgm_spec:
        if bgm_spec in PRESETS:
            music, birds, bgm_desc = load_preset(bgm_spec, dur)
            has_bgm = True
        else:
            # 自备单文件，或逗号分隔的多轨（全部按铺底音乐处理）
            tracks = [s.strip() for s in bgm_spec.split(",") if s.strip()]
            for i, p in enumerate(tracks):
                tr = fade_edges(fit_stereo(read_audio(p, mono=False), dur), 0.15, 0.8)
                music += norm_gain(tr, 0.30 / max(1, len(tracks)))
            bgm_desc = " + ".join(tracks)
            has_bgm = True

    # TTS 祝福朗读（默认开启）
    if args.tts and acfg.get("tts", True):
        voice = read_audio(args.tts, mono=True)
        voice = norm_gain(voice, 0.82)
        start = float(acfg.get("tts_start", 1.0))
        i0 = min(int(start * SR), n)
        k = min(len(voice), n - i0)
        if k < min(len(voice), n - i0):
            print("⚠ TTS 超出成片时长，末尾会被截断，建议提高 --rate 或提前 --tts-start")
        if k > 0:
            if has_bgm:
                # 人声段平滑压低主音乐（鸟叫点题不参与 duck，保留清晨氛围）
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
                music *= duck[:, None]
            music[i0:i0 + k, 0] += voice[:k]
            music[i0:i0 + k, 1] += voice[:k]

    mix = music + birds
    peak = np.max(np.abs(mix)) or 1.0
    if peak > 0.92:
        mix = mix / peak * 0.90
    with wave.open(args.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    print("audio written", args.out, "| bgm:", bgm_desc)


if __name__ == "__main__":
    main()
