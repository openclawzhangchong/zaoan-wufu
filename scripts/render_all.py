#!/usr/bin/env python3
"""一键出当日三版 10 秒竖屏祝福视频（画面/文案/封面共用，仅音轨不同）：

  1. 仅 TTS 配音（无背景音乐）
  2. TTS 配音 ＋ 清晨鸟叫（片头点题）
  3. TTS 配音 ＋ 清晨鸟叫 ＋ 轻快晨曲（默认 morning 预设，鸟叫＋春日笛声）

同时输出当日封面 9:16 / 6:7（可选 1:1）与发布文案.txt，默认全部复用本地素材库，0 积分。
"""
import argparse
import asyncio
import json
import os
import subprocess
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
SK = os.path.dirname(SCRIPTS)
PY = sys.executable


def run(cmd):
    print("→", " ".join(os.path.basename(c) if c.startswith(SCRIPTS) else c for c in cmd))
    subprocess.check_call(cmd, cwd=SCRIPTS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="指定日期 YYYY-MM-DD")
    ap.add_argument("--offset", type=int, help="相对今天的天数")
    ap.add_argument("--greeting", default="auto", help="auto|早安|中午好|下午好|晚上好")
    ap.add_argument("--mode", choices=["integrity", "general"], default="integrity")
    ap.add_argument("--integrity-line")
    ap.add_argument("--signature")
    ap.add_argument("--brand", default="智策Ai廉政系")
    ap.add_argument("--voice", default="zh-CN-YunyangNeural")
    ap.add_argument("--rate", default="+16%")
    ap.add_argument("--tts-start", type=float, default=0.4)
    ap.add_argument("--no-tts", action="store_true")
    ap.add_argument("--bgm", default="morning",
                    help="第 3 版的音乐预设（morning / morning_dizi / gentle / festive），默认 morning；"
                         "也可传自备音乐文件路径（此时第 3 版为自备音乐＋鸟叫）")
    ap.add_argument("--skin", choices=["redgold", "qinglv", "both"], default="redgold",
                    help="版式皮肤，默认红金大字版；可用 qinglv 或 both")
    ap.add_argument("--out-dir", default="/workspace/zaoan_wufu_run")
    ap.add_argument("--also-1x1", action="store_true")
    args = ap.parse_args()

    out = os.path.abspath(args.out_dir)
    os.makedirs(out, exist_ok=True)

    # 1. 生成当日配置、提示词包、发布文案
    gcmd = [PY, os.path.join(SCRIPTS, "generate.py"), "--greeting", args.greeting,
            "--mode", args.mode, "--brand", args.brand, "--voice", args.voice,
            "--rate", args.rate, "--tts-start", str(args.tts_start), "--out-dir", out]
    for k, v in (("--date", args.date), ("--offset", args.offset),
                 ("--integrity-line", args.integrity_line), ("--signature", args.signature)):
        if v is not None:
            gcmd += [k, str(v)]
    if args.no_tts:
        gcmd.append("--no-tts")
    run(gcmd)

    cfg = json.load(open(os.path.join(out, "config.json"), encoding="utf-8"))
    acfg = cfg["audio"]
    greeting, date = cfg["greeting"], cfg["date"]

    # 2. 生成 TTS 朗读
    tts_path = os.path.join(out, "tts.mp3")
    if acfg.get("tts", True):
        async def make_tts():
            import edge_tts
            await edge_tts.Communicate(acfg["tts_text"], acfg["voice"], rate=acfg["rate"]).save(tts_path)
        asyncio.run(make_tts())
        print("✓ TTS:", acfg["tts_text"])

    # 3. 三版音轨
    audio_specs = [
        ("1_仅TTS", ""),
        ("2_TTS加鸟叫", "birds_only"),
        ("3_TTS鸟叫加晨曲", args.bgm),
    ]
    if acfg.get("tts", True) and args.bgm not in ("morning", "morning_dizi", "gentle", "festive", "birds_only"):
        # 自备音乐：用逗号分隔让鸟叫与自备音乐同时混入
        audio_specs[2] = ("3_TTS鸟叫加晨曲",
                          os.path.join(SK, "assets", "audio", "birds_trees_mixkit.mp3") + "," + args.bgm)

    for tag, bgm in audio_specs:
        acmd = [PY, os.path.join(SCRIPTS, "make_audio.py"), "--config", os.path.join(out, "config.json"),
                "--out", os.path.join(out, f"audio_{tag}.wav")]
        if acfg.get("tts", True):
            acmd += ["--tts", tts_path]
        if bgm:
            acmd += ["--bgm", bgm]
        run(acmd)

    # 4. 合成三版视频
    skins = ["redgold", "qinglv"] if args.skin == "both" else [args.skin]
    outputs = []
    for skin in skins:
        compose = "compose_redgold.py" if skin == "redgold" else "compose.py"
        prefix = f"{greeting}_{date}" + ("" if args.skin != "both" else f"_{'红金' if skin == 'redgold' else '青绿'}")
        for tag, _ in audio_specs:
            mp4 = os.path.join(out, f"{prefix}_{tag}.mp4")
            run([PY, os.path.join(SCRIPTS, compose), "--config", os.path.join(out, "config.json"),
                 "--audio", os.path.join(out, f"audio_{tag}.wav"), "--out", mp4])
            outputs.append(mp4)

    # 5. 封面（三版共用）
    ccmd = [PY, os.path.join(SCRIPTS, "make_cover.py"), "--config", os.path.join(out, "config.json"),
            "--out-dir", out]
    if args.also_1x1:
        ccmd.append("--also-1x1")
    run(ccmd)

    print("\n✓ 三版成片：")
    for p in outputs:
        print(" ", p)
    print("✓ 发布文案：", os.path.join(out, "发布文案.txt"))


if __name__ == "__main__":
    main()
