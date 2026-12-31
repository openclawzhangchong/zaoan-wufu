#!/usr/bin/env python3
"""红金爆款版合成：复刻视频号「衡水发布」早安祝福大字版式
（单张红色花卉底图 + 竖排问候 + 12 吉祥 31 + 农历星期 + 三行超大红字白描边 + TTS）
"""
import argparse
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw

import compose as C

W, H, FPS, DUR = 1080, 1920, 30, 10.0
NF = int(DUR * FPS)
GOLD_Y = (255, 214, 40)
RED = (226, 24, 30)
WHITE = (255, 255, 255)
DARK = (40, 20, 10)


def skew(img, factor=-0.14):
    """轻微斜体"""
    w, h = img.size
    pad = int(abs(factor) * h) + 4
    out = Image.new("RGBA", (w + pad * 2, h), (0, 0, 0, 0))
    out.paste(img, (pad, 0), img)
    return out.transform(out.size, Image.Transform.AFFINE,
                         (1, factor, -factor * h if factor < 0 else 0, 0, 1, 0),
                         resample=Image.Resampling.BICUBIC)


def seal():
    """红色菱形『吉祥』印章"""
    s = 168
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(s / 2, 4), (s - 4, s / 2), (s / 2, s - 4), (4, s / 2)], fill=(196, 24, 28, 255))
    d.polygon([(s / 2, 14), (s - 14, s / 2), (s / 2, s - 14), (14, s / 2)], outline=(255, 224, 160, 220), width=3)
    for j, ch in enumerate("吉祥"):
        t = C.render_text(ch, 52, WHITE, shadow=((1, 1), (0, 0, 0, 80)))
        im.alpha_composite(t, (s // 2 - t.width // 2, 24 + j * 58))
    return im


def build_layers(cfg, typo):
    txt = cfg["text"]
    f = cfg["facts"]
    L = {}

    # 左上角竖排问候（黄色手写感大字 + 深色描边）
    greeting = txt["greeting"]
    chars = []
    for ch in greeting:
        chars.append(C.render_text(ch, 128, GOLD_Y, [(9, DARK), (3, (255, 240, 150))],
                                   shadow=((5, 6), (0, 0, 0, 140))))
    gw = max(c.width for c in chars)
    gh = sum(c.height for c in chars) + 14 * (len(chars) - 1)
    vert = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    y = 0
    for c in chars:
        vert.alpha_composite(c, ((gw - c.width) // 2, y))
        y += c.height + 14
    L["greeting"] = vert

    # 顶部大号白色斜体日期：12 [吉祥] 31
    m, d = int(f["date"].split("-")[1]), int(f["date"].split("-")[2])
    n1, n2 = C.render_text(f"{m:02d}", 224, WHITE, [(8, DARK)], shadow=((6, 8), (0, 0, 0, 140))), \
             C.render_text(f"{d:02d}", 224, WHITE, [(8, DARK)], shadow=((6, 8), (0, 0, 0, 140)))
    n1, n2 = skew(n1), skew(n2)
    sp = seal()
    row_w = n1.width + sp.width + n2.width + 36
    row = Image.new("RGBA", (row_w, max(n1.height, sp.height, n2.height)), (0, 0, 0, 0))
    row.alpha_composite(n1, (0, 18))
    row.alpha_composite(sp, (n1.width + 18, 18))
    row.alpha_composite(n2, (n1.width + sp.width + 36, 18))
    L["date_num"] = row

    # 农历 + 星期
    date_line = f"农历{f['lunar_month']}{f['lunar_day']} {f['weekday']}"
    L["date_line"] = C.render_text(date_line, C.fit_size(date_line, 66, 980, C.FONT_SANS), WHITE,
                                   [(6, DARK), (2, (255, 255, 255))], font_path=C.FONT_SANS)

    # 三行超大红字白描边主祝福
    lines = cfg.get("redgold", {}).get("lines") or ["愿您", "健康平安", "更加幸福"]
    L["lines"] = []
    for s in lines:
        sz = C.fit_size(s, 184, 980)
        L["lines"].append(C.render_text(s, sz, RED, [(20, WHITE), (5, (255, 228, 160))]))

    # 廉政一句（小字，不抢主视觉）
    if txt.get("integrity_line"):
        s = txt["integrity_line"]
        t = C.render_text(s, C.fit_size(s, 30, 540, C.FONT_SANS), (255, 250, 240, 240),
                          [(5, (150, 24, 24, 210))], font_path=C.FONT_SANS)
        pill = Image.new("RGBA", (t.width + 36, t.height + 16), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1),
                                               radius=pill.height // 2, fill=(122, 16, 20, 135))
        pill.alpha_composite(t, (18, 8))
        L["line"] = pill

    # 左右下角标注
    L["mark"] = C.render_text(txt["mark"], 28, (255, 255, 255, 225),
                              shadow=((2, 2), (0, 0, 0, 110)), font_path=C.FONT_SANS)
    if txt.get("brand"):
        L["brand"] = C.render_text(txt["brand"], 28, (255, 255, 255, 225),
                                   shadow=((2, 2), (0, 0, 0, 110)), font_path=C.FONT_SANS)
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--image", help="单张 9:16 红金底图；省略则直接用 config.assets.redgold_bg 本地素材")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    if not args.image:
        rel = cfg.get("assets", {}).get("redgold_bg") or "assets/cover_bg.jpg"
        args.image = rel if os.path.isabs(rel) else os.path.join(C.BASE, rel)
    typo = {
        "greeting": (70, 150), "date_num": (690, 300), "date_line": (580, 500),
        "lines": [(540, 790), (540, 1050), (540, 1310)],
        "integrity_line": (540, 1650), "mark": (40, 1846), "brand": (40, 1846),
    }
    L = build_layers(cfg, typo)
    src = Image.open(args.image).convert("RGB")
    SW, SH = int(W * 1.14), int(H * 1.14)
    src = src.resize((SW, SH), Image.Resampling.LANCZOS)

    rng = np.random.default_rng(int(cfg["date"].replace("-", "")))
    parts = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), r=rng.uniform(1.5, 4.2),
                  vy=rng.uniform(-26, -8), vx=rng.uniform(-6, 6), ph=rng.uniform(0, 6.28),
                  al=rng.uniform(0.25, 0.60)) for _ in range(34)]

    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", args.audio,
        "-c:v", "libopenh264", "-b:v", "6M", "-maxrate", "8M", "-g", "60",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k",
        "-shortest", args.out,
    ], stdin=subprocess.PIPE)

    for f in range(NF):
        t = f / FPS
        e = C.smooth(t / DUR)
        z = 1.02 + 0.08 * e
        ww, wh = W / z, H / z
        x0, y0 = (SW - ww) / 2, (SH - wh) / 2 + 30 * (1 - e)
        fr = src.crop(tuple(int(round(v)) for v in (x0, y0, x0 + ww, y0 + wh))).resize((W, H), Image.Resampling.BICUBIC)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for p in parts:
            y = (p["y"] + p["vy"] * t) % (H + 60) - 30
            x = p["x"] + p["vx"] * t + 10 * math.sin(t * 1.3 + p["ph"])
            a = int(255 * p["al"] * (0.6 + 0.4 * math.sin(t * 2.0 + p["ph"])))
            rr = p["r"]
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 226, 150, max(0, min(255, a))))
        fr.paste(ov, (0, 0), ov)

        C.paste_layer(fr, L["greeting"], 40 + L["greeting"].width / 2, 150 + L["greeting"].height / 2,
                      alpha=min(1, (t - 0.05) / 0.35), scale=0.9 + 0.1 * C.ease_out((t - 0.05) / 0.5))
        C.paste_layer(fr, L["date_num"], typo["date_num"][0], typo["date_num"][1],
                      alpha=min(1, (t - 0.10) / 0.35), scale=0.90 + 0.10 * C.ease_out((t - 0.10) / 0.5))
        C.paste_layer(fr, L["date_line"], typo["date_line"][0], typo["date_line"][1],
                      alpha=min(1, (t - 0.20) / 0.35))
        for i, lay in enumerate(L["lines"]):
            u = C.ease_out((t - 0.30 - i * 0.14) / 0.5)
            C.paste_layer(fr, lay, typo["lines"][i][0], typo["lines"][i][1],
                          alpha=min(1, (t - 0.30 - i * 0.14) / 0.35), scale=0.86 + 0.14 * u)
        if "line" in L:
            C.paste_layer(fr, L["line"], typo["integrity_line"][0], typo["integrity_line"][1],
                          alpha=min(1, (t - 1.0) / 0.4))
        C.paste_layer(fr, L["mark"], typo["mark"][0] + L["mark"].width / 2, typo["mark"][1] + L["mark"].height / 2,
                      alpha=min(1, (t - 1.1) / 0.4))
        if "brand" in L:
            C.paste_layer(fr, L["brand"], W - typo["brand"][0] - L["brand"].width / 2,
                          typo["brand"][1] + L["brand"].height / 2, alpha=min(1, (t - 1.1) / 0.4))
        proc.stdin.write(fr.tobytes())

    proc.stdin.close()
    proc.wait()
    print("DONE", proc.returncode, args.out)


if __name__ == "__main__":
    main()
