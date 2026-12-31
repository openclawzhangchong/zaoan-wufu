#!/usr/bin/env python3
"""早安五福 · 每日配置与出图提示词生成器（出图 + 本地合成路线）"""
import argparse
import datetime as dt
import json
import os
import sys

import cnlunar

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(BASE, "data", "imagery.json"), encoding="utf-8") as f:
    DATA = json.load(f)
with open(os.path.join(BASE, "data", "layout.json"), encoding="utf-8") as f:
    LAYOUT = json.load(f)
with open(os.path.join(BASE, "data", "copywriting.json"), encoding="utf-8") as f:
    COPY = json.load(f)

SOLAR_FESTIVALS = {
    (1, 1): "元旦", (2, 14): "情人节", (3, 8): "妇女节", (3, 12): "植树节",
    (4, 1): "愚人节", (5, 1): "劳动节", (5, 4): "青年节", (6, 1): "儿童节",
    (7, 1): "建党节", (8, 1): "建军节", (9, 10): "教师节", (10, 1): "国庆节",
    (11, 9): "消防宣传日", (12, 4): "国家宪法日", (12, 25): "圣诞节",
}
LUNAR_FESTIVALS = {
    (1, 1): "春节", (1, 15): "元宵节", (2, 2): "龙抬头",
    (5, 5): "端午节", (7, 7): "七夕", (7, 15): "中元节",
    (8, 15): "中秋节", (9, 9): "重阳节", (12, 8): "腊八节",
}
INTEGRITY_LINES = [
    "心有清风 岁岁安康", "崇廉尚洁 福满家门", "清风正气 平安顺遂",
    "一身正气 两袖清风", "守正笃行 廉安一整年", "清白做人 干净做事",
    "风清气正 家和第宁",
]
FESTIVAL_INTEGRITY = {
    "春节": "清风正气 廉洁过年", "元旦": "风清气正 廉安迎新",
    "中秋节": "月明风清 家国安康", "国庆节": "风清气正 家国长安",
    "端午节": "清风伴端午 安康守初心", "冬至": "心有清风 岁岁安康",
}
FESTIVAL_LINE2 = {
    "春节": "清风正气 恭贺新春", "除夕": "清风正气 辞旧迎新",
    "元宵节": "清风正气 喜乐团圆", "端午节": "清风正气 端午安康",
    "中秋节": "清风正气 团圆安康", "国庆节": "清风正气 家国长安",
    "重阳节": "清风正气 福寿安康",
}
REDGOLD_LINES = [
    ["愿您", "健康平安", "更加幸福"],
    ["愿您", "身康体健", "家和万事兴"],
    ["愿您", "清风常伴", "岁岁平安"],
    ["愿您", "平安顺遂", "福气满门"],
    ["愿您", "心宽体健", "天天顺心"],
    ["愿您", "正气常存", "福寿绵长"],
]
REDGOLD_BG = [
    "一朵盛开的正红色山茶花特写，花瓣饱满带露珠，深绿光泽叶片，暖金色阳光虚化光斑，喜庆温暖明亮通透",
    "一朵盛开的红色牡丹花特写，花瓣层叠雍容，绿叶衬托，暖金色逆光虚化，传统喜庆吉祥",
    "一枝盛放的红色月季花特写，花瓣带晨露，深绿叶片，暖金阳光虚化光斑，喜庆祥和",
    "一束红梅在暖金晨光中绽放，枝干苍劲，花朵正红，背景柔和虚化，传统吉祥喜庆",
]
ZODIAC_BY_SOLAR = {2024: "龙", 2025: "蛇", 2026: "马", 2027: "羊", 2028: "猴", 2029: "鸡"}


def lunar_month_cn(m):
    return ["正", "二", "三", "四", "五", "六", "七", "八", "九", "十", "冬", "腊"][m - 1] + "月"


def greeting_auto(hour=None):
    h = dt.datetime.now().hour if hour is None else hour
    if 5 <= h < 11:
        return "早安"
    if 11 <= h < 15:
        return "中午好"
    if 15 <= h < 18:
        return "下午好"
    return "晚上好"


def get_day_facts(d):
    lunar = cnlunar.Lunar(dt.datetime(d.year, d.month, d.day, 8, 0), godType="8char")
    lm, ld = lunar.lunarMonth, lunar.lunarDay
    month_cn = ("闰" if lunar.isLunarLeapMonth else "") + lunar_month_cn(abs(lm))
    day_cn = lunar.lunarDayCn
    term = lunar.todaySolarTerms
    if term == "无":
        term = None
    festivals = []
    if (d.month, d.day) in SOLAR_FESTIVALS:
        festivals.append(SOLAR_FESTIVALS[(d.month, d.day)])
    if (lm, ld) in LUNAR_FESTIVALS:
        festivals.append(LUNAR_FESTIVALS[(lm, ld)])
    tomorrow = cnlunar.Lunar(dt.datetime.combine(d + dt.timedelta(days=1), dt.time(8, 0)), godType="8char")
    if tomorrow.lunarMonth == 1 and tomorrow.lunarDay == 1:
        festivals.insert(0, "除夕")
    is_year_end = (d.month == 12 and d.day == 31)
    is_new_year = (d.month == 1 and d.day == 1)
    target_year = d.year + 1 if d.month == 12 else d.year
    target_zodiac = ZODIAC_BY_SOLAR.get(target_year, lunar.chineseYearZodiac) if d.month in (1, 12) else lunar.chineseYearZodiac
    return {
        "date": d.isoformat(), "lunar_month": month_cn, "lunar_day": day_cn,
        "weekday": lunar.weekDayCn, "ganzhi": lunar.year8Char,
        "lunar_zodiac": lunar.chineseYearZodiac, "target_year": target_year,
        "target_zodiac": target_zodiac, "term": term, "festivals": festivals,
        "is_year_end": is_year_end, "is_new_year": is_new_year,
        "next_term": lunar.nextSolarTerm, "next_term_date": list(lunar.nextSolarTermDate),
    }


def tag_hit(tags, item_tags):
    n = 0
    for t in tags:
        for it in item_tags:
            if it == "所有节日" and t not in ("日常", "廉政", "转场"):
                n += 1
            elif len(t) >= 2 and len(it) >= 2 and (t in it or it in t):
                n += 1
    return n


def season_ok(it, month):
    text = it["name"] + it["prompt"]
    if any(w in text for w in ["雪", "青梅", "白梅", "瑞雪"]) and month not in (11, 12, 1, 2, 3):
        return False
    if any(w in text for w in ["荷花", "清荷", "莲蓬", "青莲"]) and month not in (5, 6, 7, 8, 9):
        return False
    if any(w in text for w in ["柳枝", "归燕", "新竹"]) and month not in (2, 3, 4, 5):
        return False
    if "桂花" in text and month not in (8, 9, 10):
        return False
    return True


def pick_items(facts, mode, count=4):
    pool = DATA["integrity"] if mode == "integrity" else DATA["common"]
    keys = list(pool.keys())
    tags = facts["festivals"] + ([facts["term"]] if facts["term"] else [])
    if facts["is_year_end"] or facts["is_new_year"]:
        tags += ["元旦"]
    offset = dt.date.fromisoformat(facts["date"]).toordinal()
    month = int(facts["date"].split("-")[1])
    chosen, used = [], set()
    order = ["lian", "jie", "shou", "ji"] if mode == "integrity" else ["cai", "fu", "shou", "ji"]
    for key in order:
        if len(chosen) >= count:
            break
        cands = [it for it in pool[key] if it["id"] not in used and "转场" not in it["tags"] and season_ok(it, month)]
        if not cands:
            continue
        hit = lambda it: tag_hit(tags, it["tags"])
        ranked = sorted(enumerate(cands), key=lambda p: (-hit(p[1]), 0 if hit(p[1]) > 0 else 1, (p[0] + offset) % len(cands)))
        prev = "".join(it["name"] for it in chosen)
        picked = next((it for _, it in ranked if it["name"][0] not in prev), ranked[0][1])
        chosen.append(picked)
        used.add(picked["id"])
    all_items = [it for k in keys for it in pool[k] if it["id"] not in used and "转场" not in it["tags"] and season_ok(it, month)]
    while len(chosen) < count and all_items:
        it = all_items[(offset + len(chosen)) % len(all_items)]
        chosen.append(it)
        used.add(it["id"])
        all_items = [x for x in all_items if x["id"] not in used]
    return chosen[:count]


def build_text(facts, mode, integrity_line, greeting, signature, brand):
    d = dt.date.fromisoformat(facts["date"])
    if facts["is_year_end"]:
        line1 = f"{d.year}年最后一天"
    elif facts["is_new_year"]:
        line1 = f"{d.year}年第一天"
    elif "春节" in facts["festivals"]:
        line1 = "大年初一 新春吉祥"
    elif "除夕" in facts["festivals"]:
        line1 = "除夕安康 辞旧迎新"
    elif facts["festivals"]:
        line1 = facts["festivals"][0]
    elif facts["term"]:
        line1 = f"{facts['term']} · {d.month}月{d.day}日"
    else:
        line1 = f"{d.month}月{d.day}日 {facts['lunar_month']}{facts['lunar_day']}"

    fest_line2 = next((v for k, v in FESTIVAL_LINE2.items() if k in facts["festivals"]), None)
    if mode == "integrity":
        line2 = fest_line2 or (f"清风正气 迎接{facts['target_year']}" if facts["is_year_end"] or facts["is_new_year"]
                 else "清风正气 早安吉祥")
        foot1, foot2 = "祝您身正心安 清风常伴", "家和安宁 岁岁平安"
    else:
        line2 = fest_line2 or (f"接住这五福 迎接{facts['target_year']}" if facts["is_year_end"]
                 else "接住这五福 好运一整年" if facts["is_new_year"] else "接住这五福 早安吉祥")
        foot1, foot2 = "祝您福星来 吉星照", "寿康宁 喜盈门 财广进"

    title = (f"{d.month}月{d.day}日，农历{facts['lunar_month']}{facts['lunar_day']}，"
             + (f"{d.year}年最后一天，" if facts["is_year_end"] else "")
             + (f"{facts['festivals'][0]}，" if facts["festivals"] else "")
             + (f"{facts['target_year']}年第一天，" if facts["is_new_year"] else "")
             + ("清风正气迎新年！" if mode == "integrity" else f"接住这五福，迎接{facts['target_year']}！"))
    tags = ["#" + greeting, "#清风正气", "#廉洁文化", "#平安顺遂"] if mode == "integrity" else ["#" + greeting, "#每日祝福", "#吉祥如意"]
    if facts["festivals"]:
        tags.insert(1, "#" + facts["festivals"][0])
    if facts["term"]:
        tags.insert(1, "#" + facts["term"])
    return {"top1": line1, "top2": line2, "foot1": foot1, "foot2": foot2,
            "greeting": greeting, "corner": "快乐", "integrity_line": integrity_line,
            "signature": signature, "brand": brand, "mark": "AI辅助生成画面",
            "title": title, "tags": " ".join(tags)}


def build_tts_text(txt, facts, enabled):
    """朗读顶部日期主题＋主句＋底部祝福语，控制在 10 秒内"""
    if not enabled:
        return ""
    y, m, dd = (int(x) for x in facts["date"].split("-"))
    if facts["is_year_end"]:
        top1 = f"今天是{y}年的最后一天"
    elif facts["is_new_year"]:
        top1 = f"今天是{y}年的第一天"
    else:
        top1 = "今天是" + txt["top1"].replace(" · ", "，").replace(" ", "，")
    top2 = txt["top2"].replace(" · ", "，").replace(" ", "，")
    foot1 = txt["foot1"].replace(" ", "，")
    foot2 = txt["foot2"].replace(" ", "，")
    return f"{top1}。{top2}。{foot1}。{foot2}。"



def season_of(month):
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    return "autumn"


def build_publish(facts, txt, greeting, mode):
    """生成可直接复制的发布文案：标题 + 正文（含话题），面向 50–60 岁男性转发风格"""
    y, m, dd = (int(x) for x in facts["date"].split("-"))
    seed = dt.date.fromisoformat(facts["date"]).toordinal()
    festival = facts["festivals"][0] if facts["festivals"] else ""
    scene = ("year_end" if facts["is_year_end"] else "new_year" if facts["is_new_year"]
             else "festival" if festival else "term" if facts["term"] else "daily")
    ctx = {"y": y, "m": m, "d": dd, "ty": facts["target_year"], "zodiac": facts["target_zodiac"],
           "greeting": greeting, "lunar": f"{facts['lunar_month']}{facts['lunar_day']}",
           "festival": festival or "好日子", "term": facts["term"] or "",
           "line2": txt["top2"].replace(" ", "").replace("迎接", "")}

    def pick(pool, off=0):
        return pool[(seed + off) % len(pool)].format(**ctx)

    title = pick(COPY["titles"][scene])
    if scene in COPY.get("scene_openers", {}):
        opener = pick(COPY["scene_openers"][scene], 1)
    else:
        opener = pick(COPY["openers"], 1)

    # 正文：2 段祝福（廉政模式必含「正气」段），全文 4 行左右，短而有力
    if mode == "integrity":
        groups = ["upright", ["family", "health"][seed % 2]]
    else:
        groups = [["health", "friends"][seed % 2], ["family", "blessing"][seed % 2]]
    paras = [opener]
    for i, g in enumerate(groups):
        paras.append(pick(COPY["bodies"][g], i * 3 + 2))
    if seed % 3 == 0:
        paras.insert(2, pick(COPY["seasonal"][season_of(m)], 5))
    paras.append(pick(COPY["ctas"], 3))
    copy_text = "\n\n".join(paras)

    # 话题：问候 + 场景 + 廉政/通用基础 + 热门
    scene_tag = COPY["tags"]["greeting"].get(greeting, "#" + greeting)
    tags = [scene_tag]
    if facts["is_year_end"]:
        tags.append(f"#{y}最后一天")
        tags.append("#迎接" + str(facts["target_year"]))
    elif facts["is_new_year"]:
        tags.append(f"#{y}新年")
        tags.append("#迎接" + str(facts["target_year"]))
    if festival:
        tags.append("#" + festival)
    if facts["term"]:
        tags.append("#" + facts["term"])
    base = COPY["tags"]["base"] if mode == "integrity" else ["#正能量", "#每日祝福", "#平安顺遂"]
    tags += base[:3]
    hot = COPY["tags"]["hot"]
    tags.append(hot[seed % len(hot)])
    tags.append(hot[(seed + 3) % len(hot)])
    seen, uniq = set(), []
    for t in tags:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    tag_text = " ".join(uniq[:8])
    return {"title": title, "copy": copy_text, "tags": tag_text,
            "full": f"{copy_text}\n\n{tag_text}", "scene": scene}


def build_config(args):
    d = dt.date.fromisoformat(args.date) if args.date else dt.date.today() + dt.timedelta(days=args.offset)
    facts = get_day_facts(d)
    mode = args.mode
    integ = args.integrity_line
    if mode == "integrity" and not integ:
        integ = next((FESTIVAL_INTEGRITY[f] for f in facts["festivals"] if f in FESTIVAL_INTEGRITY),
                     INTEGRITY_LINES[d.toordinal() % len(INTEGRITY_LINES)])
    greeting = args.greeting if args.greeting != "auto" else greeting_auto()
    txt = build_text(facts, mode, integ, greeting, args.signature, args.brand)
    items = pick_items(facts, mode, count=4)
    pet = DATA["zodiac_pet"].get(facts["target_zodiac"], DATA["zodiac_pet"]["羊"])
    anchor = DATA["style_anchor"]

    shots = []
    for i, it in enumerate(items):
        shots.append({"name": it["name"], "meaning": it["meaning"], "prompt": anchor + " + " + it["prompt"],
                      "file": f"shot_{i + 1}.png", "transition": it["transition"],
                      "start": LAYOUT["shots"][i]["start"], "end": LAYOUT["shots"][i]["end"],
                      "zoom": LAYOUT["shots"][i]["zoom"], "cy": LAYOUT["shots"][i]["cy"],
                      "cx": LAYOUT["shots"][i]["cx"]})
    shots.append({"name": f"{facts['target_zodiac']}年生肖萌宠", "meaning": f"喜迎{facts['target_year']}，萌宠收尾最易转发",
                  "prompt": anchor + " + " + pet.replace("，面向镜头微笑轻轻点头", "") + "，站在阳光草地上，背景柔焦青绿",
                  "file": "shot_5.png", "transition": "定格微笑",
                  **{k: LAYOUT["shots"][4][k] for k in ("start", "end", "zoom", "cy", "cx")}})

    tts_text = build_tts_text(txt, facts, not args.no_tts)
    cfg = {
        "date": d.isoformat(), "mode": mode, "greeting": greeting,
        "icon": "moon" if greeting == "晚上好" else "sun",
        "facts": facts, "text": txt, "shots": shots,
        "transitions": LAYOUT["transitions"],
        "audio": {"tts": not args.no_tts, "tts_text": tts_text,
                  "voice": args.voice, "rate": args.rate,
                  "tts_start": args.tts_start, "bgm_duck": LAYOUT["bgm_duck"],
                  "bgm_path": args.bgm or ""},
        "redgold": {"lines": REDGOLD_LINES[d.toordinal() % len(REDGOLD_LINES)],
                    "image_prompt": REDGOLD_BG[d.toordinal() % len(REDGOLD_BG)]},
        "publish": build_publish(facts, txt, greeting, mode),
        "output": {"filename": f"{greeting}_{d.isoformat()}_{txt['top2'].replace(' ', '')}.mp4"},
    }
    return cfg


def to_markdown(cfg):
    t, f = cfg["text"], cfg["facts"]
    L = [f"# 早安五福 · 当日提示词包 · {cfg['date']}（{cfg['mode'] == 'integrity' and '廉政模式' or '通用模式'} / {cfg['greeting']}）\n",
         "## ① 当日事实（程序计算）\n",
         f"- 公历：{cfg['date']} {f['weekday']} ｜ 农历：{f['ganzhi']}年 {f['lunar_month']}{f['lunar_day']}",
         f"- 节日/节气：{'、'.join(f['festivals']) or '无'} ｜ 当日节气：{f['term'] or '无'} ｜ 下一节气：{f['next_term']}",
         f"- 生肖口径：文案指向 {f['target_year']} 年（{f['target_zodiac']}）；农历年生肖为 {f['lunar_zodiac']}\n",
         "## ② 后期文字层（本地合成，不让 AI 生成文字）\n",
         f"- 顶部：{t['top1']} / {t['top2']}",
         f"- 右上角：{'弯月' if cfg['icon'] == 'moon' else '金色小太阳'} + 白色「{t['greeting']}」+ 竖排红字「{t['corner']}」",
         f"- 底部：{t['foot1']} / {t['foot2']}",
         f"- 廉政一句：{t['integrity_line']}" if t["integrity_line"] else "- 廉政一句：无",
         f"- 左下角：{t['mark']}" + (f" ｜ 右下角：{t['brand']}" if t.get("brand") else ""),
         f"- TTS 朗读：{cfg['audio']['tts_text'] or '关闭'}",
         f"- 背景音乐：{cfg['audio'].get('bgm_path') or '不配（仅 TTS，BGM 由用户自备）'}\n",
         "## ③ 5 条出图提示词（9:16，上下留白，无文字）\n"]
    for i, s in enumerate(cfg["shots"], 1):
        L.append(f"**镜头 {i}｜{s['start']}–{s['end']}s｜{s['name']}（{s['meaning']}）**\n")
        L.append(f"```\n{s['prompt']}\n```\n")
    pub = cfg["publish"]
    L.append("## ④ 发布文案（可直接复制）\n")
    L.append("**标题**\n")
    L.append(f"```\n{pub['title']}\n```\n")
    L.append("**正文（含话题，整段复制粘贴到抖音）**\n")
    L.append(f"```\n{pub['full']}\n```\n")
    if cfg["mode"] == "integrity":
        L.append("> 合规提醒：单位落款仅在官方账号且经单位审核后添加；左下角「AI辅助生成画面」必须保留。\n")
    return "\n".join(L)


def main():
    p = argparse.ArgumentParser(description="生成每日早安祝福视频的当日配置与出图提示词")
    p.add_argument("--date", help="指定日期 YYYY-MM-DD，默认今天")
    p.add_argument("--offset", type=int, default=0, help="相对今天偏移天数")
    p.add_argument("--mode", choices=["integrity", "general"], default="integrity")
    p.add_argument("--greeting", default="auto", help="auto|早安|中午好|下午好|晚上好")
    p.add_argument("--integrity-line", help="自定义廉政一句")
    p.add_argument("--signature", help="可选单位落款（需已获授权）")
    p.add_argument("--no-tts", action="store_true", help="关闭底部祝福语 TTS 朗读")
    p.add_argument("--voice", default="zh-CN-YunyangNeural", help="edge-tts 中文音色（默认云扬：成熟稳重男声）")
    p.add_argument("--rate", default="+16%", help="TTS 语速（默认 +16%，确保顶部+底部全文在 10 秒内读完）")
    p.add_argument("--tts-start", type=float, default=0.4, help="TTS 起始秒数")
    p.add_argument("--bgm", help="可选：用户自备背景音乐文件路径，默认不配背景音乐")
    p.add_argument("--brand", default="智策Ai廉政系", help="右下角小字署名，传空字符串可关闭")
    p.add_argument("--out-dir", default="/workspace/zaoan_wufu_run", help="运行目录")
    args = p.parse_args()
    cfg = build_config(args)
    os.makedirs(args.out_dir, exist_ok=True)
    cfg_path = os.path.join(args.out_dir, "config.json")
    md_path = os.path.join(args.out_dir, "提示词包.md")
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(to_markdown(cfg))
    copy_path = os.path.join(args.out_dir, "发布文案.txt")
    with open(copy_path, "w", encoding="utf-8") as f:
        f.write(f"【标题】\n{cfg['publish']['title']}\n\n【正文（含话题）】\n{cfg['publish']['full']}\n")
    print(to_markdown(cfg))
    print(f"\n[配置] {cfg_path}\n[提示词] {md_path}\n[文案] {copy_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
