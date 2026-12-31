#!/usr/bin/env python3
"""生成当日封面图（分享到朋友圈/聊天/视频号主页时展示的那一帧）

输出两张：
  封面_9x16.jpg  1080×1920  主封面（抖音/视频号通用 9:16）
  封面_6x7.jpg   1080×1260  视频号后台上传封面推荐比例 6:7
版式与红金大字版一致：竖排问候 + 12 吉祥 31 + 农历星期 + 三行超大红字 + 底部廉洁小字，
文字全部收在画面中部安全区，裁成 1:1 / 4:5 / 6:7 时主信息都不丢。
"""
import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw

import compose as C
from compose_redgold import seal, skew, GOLD_Y, RED, WHITE, DARK

W = 1080


def cover_fit(img, tw, th, bias=0.5):
    """等比缩放并裁剪到目标尺寸；bias=0 保留顶部，bias=1 保留底部，0.5 居中"""
    sw, sh = img.size
    s = max(tw / sw, th / sh)
    nw, nh = int(sw * s + 0.5), int(sh * s + 0.5)
    img = img.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = int((nh - th) * bias)
    return img.crop((x0, y0, x0 + tw, y0 + th))


def build_layers(cfg, k):
    """按缩放系数 k 生成所有文字层，返回 (layers, total_height)"""
    txt, f = cfg["text"], cfg["facts"]

    def sz(v):
        return max(16, int(round(v * k)))

    # 顶部日期数字 12 [吉祥] 31
    m, d = int(f["date"].split("-")[1]), int(f["date"].split("-")[2])
    n1 = skew(C.render_text(f"{m:02d}", sz(196), WHITE, [(sz(8), DARK)], shadow=((6, 8), (0, 0, 0, 140))))
    n2 = skew(C.render_text(f"{d:02d}", sz(196), WHITE, [(sz(8), DARK)], shadow=((6, 8), (0, 0, 0, 140))))
    sp = seal()
    sp = sp.resize((sz(sp.width), int(sp.height * sz(sp.width) / sp.width)), Image.Resampling.LANCZOS)
    gap = sz(16)
    row_w = n1.width + sp.width + n2.width + gap * 2
    row = Image.new("RGBA", (row_w, max(n1.height, sp.height, n2.height)), (0, 0, 0, 0))
    row.alpha_composite(n1, (0, 6))
    row.alpha_composite(sp, (n1.width + gap, 10))
    row.alpha_composite(n2, (n1.width + sp.width + gap * 2, 6))

    # 农历 + 星期
    date_line = f"农历{f['lunar_month']}{f['lunar_day']} {f['weekday']}"
    date_layer = C.render_text(date_line, C.fit_size(date_line, sz(64), 960, C.FONT_SANS), WHITE,
                               [(sz(6), DARK), (2, (255, 255, 255))], font_path=C.FONT_SANS)

    # 三行超大红字主句
    lines = cfg.get("redgold", {}).get("lines") or ["愿您", "健康平安", "更加幸福"]
    line_layers = []
    for s in lines:
        line_layers.append(C.render_text(s, C.fit_size(s, sz(174), 1000), RED,
                                         [(sz(20), WHITE), (sz(5), (255, 228, 160))]))

    # 底部廉洁小字（弱化，只做底色；独立放在底栏，不占主文字区）
    integ = None
    if txt.get("integrity_line"):
        s = txt["integrity_line"]
        integ = C.render_text(s, C.fit_size(s, 32, 520, C.FONT_SANS), (255, 250, 240, 240),
                              [(5, (150, 24, 24, 210))], font_path=C.FONT_SANS)

    # 组装竖向堆叠
    g1, g2, g3 = sz(16), sz(46), sz(22)
    total = row.height + g1 + date_layer.height + g2
    for i, lay in enumerate(line_layers):
        total += lay.height + (g3 if i < len(line_layers) - 1 else 0)

    stack = [("date_num", row, 0), ("date_line", date_layer, g1)]
    for i, lay in enumerate(line_layers):
        stack.append((f"line{i}", lay, g2 if i == 0 else g3))
    return stack, total, integ


def render(cfg, bg, tw, th, out_path, band=(0.04, 0.94), bias=0.5):
    """band = 文字可用的竖向区间（占画面高度比例），bias = 背景裁剪倾向"""
    avail = (band[1] - band[0]) * th
    k = 1.0
    stack, total, integ = build_layers(cfg, k)
    # 描边/阴影不随字号线性缩放，迭代几轮确保内容严格落在安全区内
    for _ in range(4):
        if total <= avail * 0.995:
            break
        k *= avail * 0.98 / total
        stack, total, integ = build_layers(cfg, k)

    fr = cover_fit(bg, tw, th, bias).convert("RGBA")
    txt = cfg["text"]

    # 暖金漂浮粒子（静态、克制）
    rng = np.random.default_rng(int(cfg["date"].replace("-", "")))
    ov = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dd = ImageDraw.Draw(ov)
    for _ in range(26):
        x, y = rng.uniform(0, tw), rng.uniform(0, th)
        r = rng.uniform(1.6, 4.2)
        a = int(255 * rng.uniform(0.22, 0.5))
        dd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 226, 150, a))
    fr = Image.alpha_composite(fr, ov)

    # 左竖排问候（红字白描边，浅金底上也清晰）
    gchars = [C.render_text(ch, max(16, int(102 * k)), RED, [(int(11 * k), WHITE), (3, (255, 228, 160))],
                            shadow=((5, 6), (0, 0, 0, 110))) for ch in txt["greeting"]]
    gw = max(c.width for c in gchars)
    gh = sum(c.height for c in gchars) + int(14 * k) * (len(gchars) - 1)
    vert = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    yy = 0
    for c in gchars:
        vert.alpha_composite(c, ((gw - c.width) // 2, yy))
        yy += c.height + int(14 * k)

    top = band[0] * th + (avail - total) / 2
    gy = max(int(0.03 * th), min(top - int(20 * k), th - gh - 100))
    C.paste_layer(fr, vert, 36 + vert.width / 2, gy + vert.height / 2)

    cur = top
    for name, lay, gap in stack:
        cur += gap
        C.paste_layer(fr, lay, tw / 2, cur + lay.height / 2)
        cur += lay.height

    # 底部：廉政小字居中一行，其下左下合规标注 / 右下品牌署名（与视频一致）
    if integ is not None:
        # 半透明深红圆角底托，压在红花上也清晰
        pad_x, pad_y = 18, 8
        pill = Image.new("RGBA", (integ.width + pad_x * 2, integ.height + pad_y * 2), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1),
                                               radius=pill.height // 2, fill=(122, 16, 20, 135))
        pill.alpha_composite(integ, (pad_x, pad_y))
        C.paste_layer(fr, pill, tw / 2, th - 108)
    mark = C.render_text(txt["mark"], 28, (255, 255, 255, 230), shadow=((2, 2), (0, 0, 0, 120)),
                         font_path=C.FONT_SANS)
    C.paste_layer(fr, mark, 40 + mark.width / 2, th - 55)
    if txt.get("brand"):
        brand = C.render_text(txt["brand"], 28, (255, 255, 255, 230), shadow=((2, 2), (0, 0, 0, 120)),
                              font_path=C.FONT_SANS)
        C.paste_layer(fr, brand, tw - 40 - brand.width / 2, th - 55)

    fr.convert("RGB").save(out_path, quality=95, subsampling=0)
    print("COVER", out_path, f"{tw}x{th}", f"k={k:.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--image", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                    "assets", "cover_bg.jpg"),
                    help="封面底图，默认复用技能自带 assets/cover_bg.jpg（暖金留白+红山茶，不额外耗积分）")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--also-1x1", action="store_true", help="额外输出 1080×1080 方形图（部分分享卡片用）")
    args = ap.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    bg = Image.open(args.image).convert("RGB")
    os.makedirs(args.out_dir, exist_ok=True)
    base = cfg["date"]
    # 9:16：底图上方 2/3 为干净背景，文字收在 0.04–0.62H，避开下方花朵
    render(cfg, bg, 1080, 1920, os.path.join(args.out_dir, f"封面_9x16_{base}.jpg"),
           band=(0.035, 0.645), bias=0.5)
    # 6:7：顶部对齐裁掉下方花朵，文字放到 0.04–0.86H
    render(cfg, bg, 1080, 1260, os.path.join(args.out_dir, f"封面_6x7_{base}.jpg"),
           band=(0.035, 0.88), bias=0.0)
    if args.also_1x1:
        render(cfg, bg, 1080, 1080, os.path.join(args.out_dir, f"封面_1x1_{base}.jpg"),
               band=(0.035, 0.88), bias=0.0)


if __name__ == "__main__":
    main()
