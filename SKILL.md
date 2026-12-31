---
name: zaoan-wufu
display_name: 早安五福 · 每日祝福视频（出图＋本地合成）
version: 2.7.0
description: "每天生成一条 10 秒竖屏「吉祥祝福」短视频，复刻新华社『早安·接住五福』同款版式：5 张 AI 吉祥图（每镜约 2 秒推拉动效＋柔光转场）＋本地叠加红字金白描边大字＋顶部日期主题与底部祝福语 TTS 朗读（默认成熟男声云扬，不配背景音乐，用户可自备 BGM）＋右下角「智策Ai廉政系」署名。默认『廉政模式』适配纪委廉政系统（青莲、翠竹、苍松、明月清风等清正意象＋可自定义廉政一句），也支持 --mode general 通用吉祥模式。问候语按时间自动选早安/中午好/下午好/晚上好，可强制指定。自动计算农历、干支、节气、节日、生肖。同时输出可直接复制的抖音发布文案（标题＋正文＋话题，面向 50–60 岁男性转发向）与当日封面图（9:16 / 6:7 / 1:1，分享到朋友圈聊天时展示）。内置 40 张备用本地素材（20 张红金底图 + 4 套青绿五镜套图），默认每日复用、0 生成积分，仅在用户要求换新画面时才调用 ImageGen。当用户说『生成今天的早安五福』『出一期祝福视频』『做明天的中午好视频』『廉政早安文案』或需要每日吉祥祝福短视频时使用。"
---

# 早安五福 · 每日祝福视频（出图＋本地合成）

面向中老年受众的 10 秒竖屏祝福短视频，复刻新华社《12月31日，农历冬月廿三，2026年最后一天，接住这五福，迎接2027！》同款结构。

## 路线选择：为什么是「5 张图 ＋ 本地合成」

| 路线 | 生成成本 | 说明 |
|---|---|---|
| 5 条 AI 视频 | 约 250–500 积分 | 有真实物理运动，但贵、镜头色调易漂移 |
| **本地备用套图 ＋ 本地动效（默认）** | **0 积分** | 仓库自带 4 套青绿五镜套图，推拉/转场/粒子/文字/TTS 全部本地合成；默认不配 BGM |

新华社成片真正值钱的是**固定大字版式＋青绿暖金吉祥氛围＋5 个意象依次出场＋生肖萌宠收尾**，复杂物理运动不是刚需。中老年受众要的是字大、清楚、喜庆、好转发，因此本路线性价比最高、质量最稳。

## 两套版式皮肤

| 皮肤 | 参考对象 | 出图量 | 合成脚本 | 适用场景 |
|---|---|---|---|---|
| `qinglv`（默认） | 新华社《早安·接住五福》青绿暖金 3D 五镜版 | 本地 4 套 × 5 张（0 积分） | `scripts/compose.py` | 画面丰富、有生肖萌宠收尾 |
| `redgold` | 视频号「衡水发布」红金花卉大字版（10 万+转发） | **本地 20 张底图轮换（0 积分）** | `scripts/compose_redgold.py` | 极简大字、转发率最高，长辈审美最大公约数 |

红金版版式：左上竖排黄字问候＋顶部「12 [吉祥] 31」＋「农历XX 星期X」＋三行超大红字白粗描边主句（取自当日“好运日”定调，如「今天是 / 圆满收官 / 好运日」，与衡水体文案一致）＋底部廉政一句＋左下「AI辅助生成画面」＋右下「智策Ai廉政系」。出图提示词读 `config.redgold.image_prompt`，仅 1 张无字底图，配缓慢推近＋金粉粒子＋TTS 朗读。

## 本地备用素材库（默认 0 积分，优先用）

`assets/library.json` 是素材索引，`generate.py` 会**按日期 + 季节 + 节日 + 模式**自动挑图并写入 `config.assets`：

| 类别 | 数量 | 目录 | 说明 |
|---|---|---|---|
| 红金底图 | 20 张 | `assets/redgold/bg_01..20.jpg` | 上方暖金留白＋下方花卉/吉祥物，红金视频与封面共用 |
| 青绿五镜套图 | 4 套 × 5 张 | `assets/qinglv/set_01..04/shot_1..5.jpg` | 每套同风格锚、色调一致，含生肖萌宠收尾 |

- 默认**直接复用本地素材，0 生成积分**；只有用户明确要换新画面时，才读 `config.redgold.image_prompt` 或 `config.shots[i].prompt` 调 ImageGen，并用 `--image` / `--images-dir` 指定新图。
- 选图口径：元旦/春节优先冬景、中秋用金桂金菊、国庆用秋景、春夏用对应花卉；同档按日期轮换，不会连日重复；封面底图与当日视频底图同季不同图。
- 扩充素材：把新图缩到 1080×1920 JPEG 放进对应目录，在 `assets/library.json` 追加一条 `{id, name, file, tags}`（红金）或 `{id, name, tags, shots}`（青绿）即可，脚本自动纳入轮换。
- `config.assets` 中的路径均相对技能根目录，换电脑安装后仍可用。

## 封面（必出，和成片一起交付）

分享到朋友圈、聊天、视频号主页时，别人先看到的是**封面**，所以每天必须单独出一张，不能让用户手动选帧。`scripts/make_cover.py` 从 `assets/redgold/` 备用库按当日季节挑一张底图（上方大面积暖金留白＋下方花卉，**0 积分**，兜底 `assets/cover_bg.jpg`）叠加当日文字：

- 版式：左竖排红字白描边问候＋顶部「12 [吉祥] 31」＋「农历XX 星期X」＋三行超大红字主句（与当日「好运日」定调一致）＋底部半透明红底托的廉洁小字＋左下「AI辅助生成画面」＋右下「智策Ai廉政系」。
- 输出三张：`封面_9x16_<date>.jpg`（1080×1920，抖音/视频号主封面）、`封面_6x7_<date>.jpg`（1080×1260，视频号后台上传封面推荐比例）、`封面_1x1_<date>.jpg`（1080×1080，部分分享卡片用）。
- 文字全部收在安全区，缩到 190px 宽的聊天缩略图时主句依然读得清；不要用红字压红花的成片帧当封面（对比度不够）。
- 发布时：视频号上传 `6:7`；抖音用 `9:16`（或在发布页选「上传封面」选它）。

## 核心原则（不要违反）

1. **AI 只出无字画面，文字一律本地叠加**。AI 出图极易生成错字，文字层由脚本按固定坐标渲染。
2. **日期、农历、节气、生肖由 `generate.py` 算，不让模型心算**。
3. **默认廉政模式**：用户为纪委廉政系统，默认青莲/翠竹/苍松/明月清风等清正意象＋庄重祝福语＋「廉政一句」，不用金元宝、财广进。纯通用祝福传 `--mode general`。
4. **问候语**：默认 `auto`（5–10 点早安、11–14 点中午好、15–17 点下午好、其余晚上好），可用 `--greeting 中午好` 强制；晚上好时右上角图标自动换成弯月。
5. **音频：默认只有 TTS 朗读，不配任何合成音乐或音效**。用 `edge-tts`，**默认成熟稳重男声 `zh-CN-YunyangNeural`（云扬，新闻播报风）**，语速 +16%，0.4 秒起读；不要用年轻女声 `XiaoxiaoNeural`，用户明确嫌年龄感太小。朗读内容＝**顶部日期主题＋主句＋底部两句祝福**（如「今天是2026年的最后一天。清风正气，迎接2027。祝您身正心安，清风常伴。家和安宁，岁岁平安。」），约 9.2 秒完整读完。不要用代码合成假 BGM；仓库 `assets/audio/` 已内置真实录制的免费授权鸟叫与笛声/国风音乐（许可见 `assets/audio/LICENSE.txt`，Mixkit Free License / CC0，商用免署名），需要时 `--bgm morning`（清晨鸟叫＋春日轻快笛声，早安首选）、`morning_dizi`（鸟叫＋中国竹笛真声）、`gentle`（鸟鸣＋柔和笛声）、`festive`（鸟叫＋喜庆中国风）、`birds_only`（仅鸟叫）；鸟叫只在开头约 2.6 秒轻点、主音乐在人声段自动 ducking。也支持 `--bgm <自备文件路径>` 或逗号分隔多轨。不需要朗读传 `--no-tts`。
6. **每天画面不同**：意象库按日期轮换＋节日/节气优先＋季节过滤（盛夏不出雪、深秋不出荷）。
7. **合规与署名**：左下角固定「AI辅助生成画面」；**右下角固定小字「智策Ai廉政系」**（用户指定，可用 `--brand` 改，`--brand ""` 关闭）；其他单位落款仅在用户明确给出且经单位审核时添加，不主动以官方机构名义落款。
8. **发布文案（必出，衡水体）**：`generate.py` 每天生成 `发布文案.txt`（可直接复制），结构固定为「今天是XX好运日！＋两句短祝福（祝您…！愿您…！）＋ 15 个左右话题 ＋ 落款（制作/智策Ai廉政系，含AI生成内容）」，复刻视频号 10 万+转发爆款的写法；模板库 `data/copywriting.json`（`day_lines` / `bless` / `tags`），按日轮换不重样。`config.publish` 有 `title / copy / full / tags`。输出时务必把「标题」和「正文（含话题）」原文贴给用户。
9. **廉洁元素要“小”**：用户主线是 50–60 岁人群的转发量，廉洁主题只是底色，不能抢主视觉——画面里“廉政一句”只做底部小字（青绿版 36px、红金版 34px 半透明），评论区话题只保留 `#清风正气 #廉洁文化` 两个并放在最后；正文与画面大字用“好运日＋健康平安＋家和顺遂”这类全民祝福语。
10. **每次固定出三版视频**（用户 2026-12-31 明确要求）：画面、文案、封面共用，仅音轨不同——
    - `*_1_仅TTS.mp4`：只有云扬男声 TTS，无任何背景音乐；
    - `*_2_TTS加鸟叫.mp4`：TTS ＋ 清晨鸟叫（`birds_only` 预设）；
    - `*_3_TTS鸟叫加晨曲.mp4`：TTS ＋ 清晨鸟叫 ＋ 轻快晨曲（默认 `morning` 预设，鸟叫＋春日笛声）。
    直接跑 `scripts/render_all.py` 一键生成三版，**不要只交一版**。
11. **封面必出**：每次出片都要跑 `make_cover.py`，把 9:16 和 6:7 两张封面和三版成片一起交付；封面底图从本地备用库自动取，0 积分。

## 依赖

```bash
python3.11 -m pip install --break-system-packages cnlunar edge-tts numpy pillow
# ffmpeg 需带 libopenh264 编码器（本环境已具备）
```

## 一键出片流程（Agent 按此执行）

```bash
SK=/root/.codebuddy/skills/zaoan-wufu
RUN=/workspace/zaoan_wufu_run

# 一键出当日三版（仅TTS / TTS+鸟叫 / TTS+鸟叫+晨曲）＋ 封面 ＋ 发布文案，0 积分
python3.11 $SK/scripts/render_all.py --date 2026-12-31 --greeting 中午好 --out-dir $RUN
# 常用可选参数：--skin qinglv|both（默认 redgold 红金大字版）、--bgm morning_dizi|gentle|festive、
#               --also-1x1、--mode general、--no-tts、--offset 1（明天）
```

`render_all.py` 内部依次跑 `generate.py` → `edge-tts` → 三次 `make_audio.py` → 三次 `compose_redgold.py`（或 `compose.py`）→ `make_cover.py`，全部复用 `config.assets` 本地素材与 `assets/audio` 免费授权音频，默认 0 积分、0 出图。仅当用户要求换新画面时才按 `提示词包.md` 调 ImageGen。

最后用 `present_files` 交付 **三版 MP4 ＋ 封面（至少 `封面_9x16` 与 `封面_6x7`）**，并**把 `$RUN/发布文案.txt` 里的标题与正文（含话题）原文贴在回复里**，用户可直接复制。

## 参数速查

| 脚本 | 参数 | 说明 |
|---|---|---|
| `render_all.py` | `--date` `--greeting` `--mode` `--skin` `--bgm` `--also-1x1` `--out-dir` | **一键出三版视频＋封面＋发布文案（日常首选）**，其余参数透传 `generate.py` |
| `generate.py` | `--date` / `--offset` | 指定日期或相对今天天数 |
| | `--mode integrity\|general` | 廉政模式（默认）/ 通用模式 |
| | `--greeting auto\|早安\|中午好\|下午好\|晚上好` | 问候语 |
| | `--integrity-line "…"` | 自定义廉政一句 |
| | `--no-tts` / `--voice` / `--rate` / `--tts-start` | 语音朗读开关与音色语速 |
| | `--signature "…"` | 可选单位落款（需已获授权） |
| | `--bgm <预设名或路径>` | 可选：内置 `morning/morning_dizi/gentle/festive/birds_only` 或自备音乐文件路径，默认不配 |
| | `--brand "…"` | 右下角小字，默认「智策Ai廉政系」，传空串关闭 |
| `make_audio.py` | `--tts` `--bgm` `--out` | 默认仅 TTS；给 `--bgm` 才混音（鸟叫开头点题＋主音乐 ducking） |
| `compose.py` | `--config` `--images-dir` `--audio` `--out` | 青绿五镜版合成，`--images-dir` 省略则用本地套图 |
| `compose_redgold.py` | `--config` `--image` `--audio` `--out` | 红金大字版合成，`--image` 省略则用本地底图 |
| `make_cover.py` | `--config` `--out-dir` `--also-1x1` `--image` | 生成 9:16 / 6:7（可选 1:1）封面，`--image` 省略则用本地底图 |

## 目录结构

```
zaoan-wufu/
├── SKILL.md                # 本说明
├── data/
│   ├── imagery.json        # 风格锚、负面词、通用/廉政意象库、十二生肖萌宠
│   └── layout.json         # 画幅、镜头节奏、转场点、字号坐标
├── scripts/
│   ├── render_all.py       # 一键出三版视频（仅TTS / +鸟叫 / +鸟叫晨曲）＋封面＋发布文案
│   ├── generate.py         # 日期 → config.json + 提示词包.md
│   ├── make_audio.py       # 默认仅 TTS；可选混入用户自备 BGM 并 ducking
│   ├── compose.py          # 青绿五镜版：5 图＋动效＋文字层 → MP4
│   ├── compose_redgold.py  # 红金大字版：1 图＋大字版式 → MP4
│   ├── make_cover.py       # 当日封面：9:16 / 6:7 / 1:1
│   └── push_github.sh      # 一键同步推送到 GitHub（账号 openclawzhangchong）
├── data/copywriting.json   # 爆款发布文案模板库（标题/开场/正文/转发引导/话题）
├── assets/
│   ├── redgold/            # 20 张红金底图 bg_01..20.jpg
│   ├── qinglv/             # 4 套青绿五镜套图 set_01..04
│   ├── cover_bg.jpg        # 封面兜底底图（暖金留白＋红山茶）
│   ├── fonts/              # 随仓库打包的思源宋体/黑体 SC 粗体子集（SIL OFL 1.1 免费商用）
│   │   ├── NotoSerifCJKsc-Bold.otf
│   │   ├── NotoSansCJKsc-Bold.otf
│   │   └── OFL.txt
│   ├── audio/              # 免费授权鸟叫与笛声/国风音乐（Mixkit / CC0），许可见 LICENSE.txt
│   └── sample_preview.jpg  # 成片预览
```

## 发布与账号（重要）

- **GitHub 账号固定为 `openclawzhangchong`**，本技能仓库 https://github.com/openclawzhangchong/zaoan-wufu 。
- 用户会**直接发 GitHub 令牌**过来（`gho_…` / `ghp_…`）。**不要再反问账号或授权方式**，拿到令牌直接用该账号操作。
- 推送用脚本，令牌**只在命令里用，不写入任何文件、不留在 git remote**：

```bash
bash scripts/push_github.sh "<TOKEN>" "chore: 更新说明"   # 自动校验账号 → 同步技能 → 提交 → 推送
```

- 用完提醒用户撤销该令牌。用户长期档案另见 `/root/.codebuddy/USER_PROFILE.md`。

## 定制

- 改画风：编辑 `data/imagery.json` 的 `style_anchor`。
- 改版式/字号/转场点/镜头节奏：编辑 `data/layout.json`。
- 改廉政一句候选池或节日文案：编辑 `scripts/generate.py` 顶部 `INTEGRITY_LINES` / `FESTIVAL_INTEGRITY` / `FESTIVAL_LINE2`。
- 背景音乐：默认不配；用户自备音乐后用 `--bgm` 指定，或写入 `config.json` 的 `audio.bgm_path`。
