#!/usr/bin/env python3
"""把 5 张吉祥图 + 文字层 + 推拉动效 + 柔光转场 + 配乐/TTS 合成为 10 秒竖屏成片"""
import argparse
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 字体随仓库打包（assets/fonts，简体中文子集，SIL OFL 1.1），无系统字体也能跑；
# 若字体文件缺失则回退到系统 Noto CJK。
FONT_DIR = os.path.join(BASE, "assets", "fonts")
FONT_B = os.path.join(FONT_DIR, "NotoSerifCJKsc-Bold.otf")
FONT_SANS = os.path.join(FONT_DIR, "NotoSansCJKsc-Bold.otf")
if not os.path.exists(FONT_B):
    FONT_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
if not os.path.exists(FONT_SANS):
    FONT_SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
IDX = 2 if FONT_B.endswith(".ttc") else 0
GOLD = (244, 198, 70)
RED = (201, 40, 44)
WHITE = (255, 255, 255)
GOLD_FLASH = np.array([255.0, 228.0, 168.0], dtype=np.float32)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def render_text(txt, size, fill, strokes=(), font_path=FONT_B, shadow=None):
    font = ImageFont.truetype(font_path, size, index=IDX)
    max_stroke = max([s[0] for s in strokes], default=0)
    pad = max_stroke + 8
    dummy = Image.new("RGBA", (10, 10))
    bbox = ImageDraw.Draw(dummy).textbbox((0, 0), txt, font=font, stroke_width=max_stroke)
    w, h = bbox[2] - bbox[0] + pad * 2, bbox[3] - bbox[1] + pad * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ox, oy = pad - bbox[0], pad - bbox[1]
    if shadow:
        off, col = shadow
        d.text((ox + off[0], oy + off[1]), txt, font=font, fill=col, stroke_width=max_stroke, stroke_fill=col)
    for sw, sc in strokes:
        d.text((ox, oy), txt, font=font, fill=fill, stroke_width=sw, stroke_fill=sc)
    d.text((ox, oy), txt, font=font, fill=fill)
    return img


def fit_size(txt, size, max_width, font_path=FONT_B):
    while size > 28:
        f = ImageFont.truetype(font_path, size, index=IDX)
        bbox = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), txt, font=f, stroke_width=16)
        if bbox[2] - bbox[0] <= max_width:
            break
        size -= 2
    return size


def paste_layer(canvas, img, cx, cy, alpha=1.0, scale=1.0, dy=0):
    if alpha <= 0.01:
        return
    if scale != 1.0:
        img = img.resize((max(2, int(img.width * scale)), max(2, int(img.height * scale))), Image.Resampling.BILINEAR)
    if alpha < 0.995:
        img = img.copy()
        img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2 + dy)), img)


def build_corner(cfg, typo):
    c = typo["corner"]
    rx = Image.new("RGBA", (c["width"], c["height"]), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rx)
    cx, cy, r = 26, 44, 11
    if cfg["icon"] == "moon":
        mask = Image.new("L", (c["width"], c["height"]), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
        md.ellipse((cx - r + 7, cy - r - 4, cx + r + 7, cy + r - 4), fill=0)
        rx.paste(Image.new("RGBA", rx.size, (255, 210, 80, 255)), (0, 0), mask)
    else:
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 210, 80, 255))
        for k in range(8):
            a = k * math.pi / 4
            dr.line((cx + math.cos(a) * (r + 4), cy + math.sin(a) * (r + 4),
                     cx + math.cos(a) * (r + 11), cy + math.sin(a) * (r + 11)),
                    fill=(255, 210, 80, 255), width=3)
    noon = render_text(cfg["text"]["greeting"], c["greeting_size"], WHITE, shadow=((2, 2), (0, 0, 0, 120)))
    rx.alpha_composite(noon, (44, 9))
    hx = max(44 + noon.width + 2, c["width"] - 32)
    for j, ch in enumerate(cfg["text"]["corner"]):
        cc = render_text(ch, c["corner_size"], RED, [(5, WHITE)])
        rx.alpha_composite(cc, (hx - cc.width // 2, 15 + j * 40))
    return rx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--images-dir", help="含 shot_1.png ... shot_5.png 的目录；省略则直接用 config.assets 本地套图")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", help="输出 MP4 路径，默认读取 config.output.filename")
    args = ap.parse_args()
    cfg = json.load(open(args.config, encoding="utf-8"))
    typo = json.load(open(os.path.join(BASE, "data", "layout.json"), encoding="utf-8"))["typography"]
    def resolve(path):
        return path if os.path.isabs(path) else os.path.join(BASE, path)
    if args.images_dir:
        img_paths = [os.path.join(args.images_dir, f"shot_{i}.png") for i in range(1, 6)]
        img_paths = [p if os.path.exists(p) else os.path.join(args.images_dir, f"shot_{i}.jpg")
                     for i, p in enumerate(img_paths, 1)]
    else:
        shots = cfg.get("assets", {}).get("qinglv_shots") or []
        if len(shots) != 5:
            raise SystemExit("未提供 --images-dir 且 config.assets.qinglv_shots 不足 5 张")
        img_paths = [resolve(p) for p in shots]
    W, H = 1080, 1920
    FPS = 30
    DUR = 10.0
    NF = int(DUR * FPS)
    SW, SH = int(W * 1.18), int(H * 1.18)
    shots = cfg["shots"]
    trans_half = 0.18
    out = args.out or os.path.join("/workspace", cfg["output"]["filename"])

    srcs = [Image.open(p).convert("RGB").resize((SW, SH), Image.Resampling.LANCZOS)
            for p in img_paths]

    def shot_frame(i, u):
        s = shots[i]
        e = smooth(u)
        z = s["zoom"][0] + (s["zoom"][1] - s["zoom"][0]) * e
        cx = (s["cx"][0] + (s["cx"][1] - s["cx"][0]) * e) * SW
        cy = (s["cy"][0] + (s["cy"][1] - s["cy"][0]) * e) * SH
        ww, wh = W / z, H / z
        x0 = min(max(cx - ww / 2, 0), SW - ww)
        y0 = min(max(cy - wh / 2, 0), SH - wh)
        return srcs[i].crop(tuple(int(round(v)) for v in (x0, y0, x0 + ww, y0 + wh))).resize((W, H), Image.Resampling.BICUBIC)

    def base_frame(t):
        for i in range(1, len(shots)):
            tp = shots[i]["start"]
            if abs(t - tp) <= trans_half:
                s = (t - (tp - trans_half)) / (2 * trans_half)
                ua = min(1.0, max(0.0, (t - shots[i - 1]["start"]) / (shots[i - 1]["end"] - shots[i - 1]["start"])))
                ub = min(1.0, max(0.0, (t - tp) / (shots[i]["end"] - tp)))
                a = np.asarray(shot_frame(i - 1, ua), dtype=np.float32)
                b = np.asarray(shot_frame(i, ub), dtype=np.float32)
                m = a * (1 - s) + b * s
                flash = (math.sin(math.pi * s) ** 2) * 0.30
                m = m + (GOLD_FLASH - m) * flash
                return Image.fromarray(np.clip(m, 0, 255).astype(np.uint8))
        for i, s in enumerate(shots):
            if s["start"] <= t < s["end"]:
                return shot_frame(i, (t - s["start"]) / (s["end"] - s["start"]))
        return shot_frame(len(shots) - 1, 1.0)

    txt = cfg["text"]
    strokes_big = [(13, GOLD), (8, WHITE)]
    lay = {}
    for key, val in (("top1", txt["top1"]), ("top2", txt["top2"]), ("foot1", txt["foot1"]), ("foot2", txt["foot2"])):
        p = typo[key]
        lay[key] = render_text(val, fit_size(val, p["size"], p["max_width"]), RED, strokes_big)
    if txt["integrity_line"]:
        p = typo["integrity_line"]
        lay["line"] = render_text(txt["integrity_line"], fit_size(txt["integrity_line"], p["size"], p["max_width"]), RED, [(7, WHITE)])
    lay["mark"] = render_text(txt["mark"], typo["mark"]["size"], (255, 255, 255, 220),
                              shadow=((2, 2), (0, 0, 0, 90)), font_path=FONT_SANS)
    if txt.get("brand"):
        lay["brand"] = render_text(txt["brand"], typo["brand"]["size"], (255, 255, 255, 220),
                                   shadow=((2, 2), (0, 0, 0, 90)), font_path=FONT_SANS)
    rx = build_corner(cfg, typo)
    c = typo["corner"]
    rx_pos = (W - 24 - c["width"], c["y"])

    rng = np.random.default_rng(int(cfg["date"].replace("-", "")))
    parts = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), r=rng.uniform(1.4, 4.4),
                  vy=rng.uniform(-30, -10), vx=rng.uniform(-7, 7), ph=rng.uniform(0, 6.28),
                  al=rng.uniform(0.25, 0.62)) for _ in range(36)]

    def draw_particles(canvas, t):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for p in parts:
            y = (p["y"] + p["vy"] * t) % (H + 60) - 30
            x = p["x"] + p["vx"] * t + 12 * math.sin(t * 1.4 + p["ph"])
            a = int(255 * p["al"] * (0.62 + 0.38 * math.sin(t * 2.1 + p["ph"])))
            rr = p["r"]
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 224, 146, max(0, min(255, a))))
        canvas.paste(ov, (0, 0), ov)

    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", args.audio,
        "-c:v", "libopenh264", "-b:v", "6M", "-maxrate", "8M", "-g", "60",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k",
        "-shortest", out,
    ], stdin=subprocess.PIPE)

    for f in range(NF):
        t = f / FPS
        fr = base_frame(t)
        draw_particles(fr, t)
        paste_layer(fr, lay["top1"], W / 2, typo["top1"]["y"],
                    alpha=min(1, (t - 0.02) / 0.3), scale=0.86 + 0.14 * ease_out((t - 0.02) / 0.5))
        paste_layer(fr, lay["top2"], W / 2, typo["top2"]["y"],
                    alpha=min(1, (t - 0.14) / 0.3), scale=0.88 + 0.12 * ease_out((t - 0.14) / 0.5))
        u = ease_out((t - 0.42) / 0.55)
        paste_layer(fr, lay["foot1"], W / 2, typo["foot1"]["y"],
                    alpha=min(1, (t - 0.42) / 0.35), dy=int(26 * (1 - u)))
        u = ease_out((t - 0.55) / 0.55)
        paste_layer(fr, lay["foot2"], W / 2, typo["foot2"]["y"],
                    alpha=min(1, (t - 0.55) / 0.35), dy=int(26 * (1 - u)))
        if "line" in lay:
            paste_layer(fr, lay["line"], W / 2, typo["integrity_line"]["y"], alpha=min(1, (t - 1.05) / 0.45))
        paste_layer(fr, rx, rx_pos[0] + c["width"] / 2, rx_pos[1] + c["height"] / 2, alpha=min(1, (t - 0.10) / 0.4))
        paste_layer(fr, lay["mark"], typo["mark"]["x"] + lay["mark"].width / 2,
                    typo["mark"]["y"] + lay["mark"].height / 2, alpha=min(1, (t - 1.2) / 0.4))
        if "brand" in lay:
            paste_layer(fr, lay["brand"], W - typo["brand"]["x"] - lay["brand"].width / 2,
                        typo["brand"]["y"] + lay["brand"].height / 2, alpha=min(1, (t - 1.2) / 0.4))
        proc.stdin.write(fr.tobytes())

    proc.stdin.close()
    proc.wait()
    print("DONE", proc.returncode, out)


if __name__ == "__main__":
    main()
