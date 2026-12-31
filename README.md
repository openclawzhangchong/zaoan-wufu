# 早安五福 · 每日吉祥祝福短视频技能

复刻新华社《12月31日，农历冬月廿三，2026年最后一天，接住这五福，迎接2027！》同款版式的 **10 秒竖屏祝福短视频**生成技能。

面向中老年受众：大字、喜庆、好转发。每天一条，画面不重样。

## 成品长什么样

- **画幅**：1080×1920 竖屏，10 秒
- **结构**：5 张 AI 吉祥图（每镜约 2 秒缓慢推拉）＋ 4 处暖金柔光转场 ＋ 金粉粒子
- **文字层（本地叠加，绝不由 AI 生成）**
  - 顶部两行大字：日期主题 ＋ 祝福主句（红字＋白描边＋金边）
  - 右上角：小太阳 / 弯月 ＋ 问候语（早安 / 中午好 / 下午好 / 晚上好）＋ 竖排「快乐」
  - 底部两行：祝福语 ＋ 廉政一句（小字）
  - 左下角：合规标注「AI辅助生成画面」；右下角：小字「智策Ai廉政系」
- **声音**：默认**只放 TTS 朗读（顶部日期主题＋底部祝福语，成熟男声云扬），不配背景音乐、不加合成音效**；仓库已内置免费授权的清晨鸟叫与轻快笛声，发早安时用 `--bgm morning` 即可一键加分，也支持自备音乐 `--bgm <文件路径>`
- **发布文案**：每天同时输出 `发布文案.txt`（衡水体：「今天是XX好运日！＋短祝福排比＋约15个话题＋落款」，直接可粘贴视频号/抖音），面向 50–60 岁男性转发；廉洁只留 2 个话题在末尾、画面小字
- **模式**：默认「廉政模式」（青莲、翠竹、苍松、明月清风等清正意象），可用 `--mode general` 切通用吉祥模式

## 本地备用素材库（默认 0 积分）

仓库已内置 **40 张备用底图**，每天由 `generate.py` 按日期＋季节＋节日自动挑图写入 `config.assets`，**无需再调 AI 出图，日常出片 0 生成积分**：

| 类别 | 数量 | 目录 | 用途 |
|---|---|---|---|
| 红金底图 | 20 张 | `assets/redgold/bg_01..20.jpg` | 红金大字版成片＋当日封面共用，上方暖金留白下方花卉，覆盖四季与元旦/春节/中秋/国庆 |
| 青绿五镜套图 | 4 套 × 5 张 | `assets/qinglv/set_01..04/` | 青绿五镜版，每套同风格锚、色调一致，含生肖萌宠收尾 |

索引见 `assets/library.json`。只有想换新画风时才按 `config` 里的提示词调 ImageGen，并把新图传给 `--image` / `--images-dir`。要扩充素材：把 1080×1920 JPEG 放入对应目录，在 `library.json` 追加一条记录即可。

## 免费背景音乐（可选，已打包）

`assets/audio/` 内置 **7 段真实录制的免费授权音频**（3 段清晨鸟叫＋3 首轻快笛声/中国风音乐＋1 段中国竹笛真声采样），来自 Mixkit Free License 与 Wikimedia Commons CC0，**免费商用、免署名**，用于视频号/抖音完全合规；逐条来源与许可见 `assets/audio/LICENSE.txt`。

| 预设 | 组合 | 适用 |
|---|---|---|
| `morning` | 林间小鸟清脆鸣叫（前 2.6 秒）＋ Happy Spring 春日轻快笛声 | **日常早安首选** |
| `morning_dizi` | 鸟叫点题 ＋ 中国竹笛真声独奏采样 | 想要更明显的「笛声」 |
| `gentle` | 清晨鸟鸣 ＋ Special Days 柔和笛声 | 舒缓版、中午好 |
| `festive` | 鸟叫点题 ＋ 喜庆中国风 | 元旦 / 春节 |
| `birds_only` | 仅清晨鸟叫，不配乐 | 只想点缀鸟叫 |

```bash
# 默认仍仅 TTS；需要配乐时给 --bgm 预设名
python3.11 $SK/scripts/make_audio.py --config $RUN/config.json --tts $RUN/tts.mp3 \
  --bgm morning --out $RUN/audio.wav
```

鸟叫只在片头轻点、不参与人声压低；主音乐在云扬男声朗读段自动 ducking 至 30%，保证祝福语清楚。也支持 `--bgm <自备文件路径>` 或逗号分隔多轨，不使用任何代码合成音效。

## 每日封面（自动生成）

分享到朋友圈/聊天时别人先看到封面，所以每天自动出封面、不用手动选帧。`scripts/make_cover.py` 从本地备用库按当日季节挑底图（**0 积分**，兜底 `assets/cover_bg.jpg`）叠当日文字，输出：

| 文件 | 尺寸 | 用途 |
|---|---|---|
| `封面_9x16_<date>.jpg` | 1080×1920 | 抖音 / 视频号主封面 |
| `封面_6x7_<date>.jpg` | 1080×1260 | 视频号后台上传封面推荐比例 |
| `封面_1x1_<date>.jpg` | 1080×1080 | 部分分享卡片 |

版式与红金大字版一致（竖排问候＋「12 吉祥 31」＋农历星期＋三行超大红字＋底部廉洁小字），文字收在安全区，缩到 190px 缩略图仍清晰。

## 两套版式皮肤

- **青绿五镜版（默认）**：复刻新华社《早安·接住五福》，5 张 AI 图＋推拉转场，画面丰富。
- **红金大字版**：复刻视频号「衡水发布」10 万+转发爆款，1 张红色花卉底图＋「12 吉祥 31」＋三行超大红字白描边祝福，**只需 1 张图，更省且更易转发**（`scripts/compose_redgold.py`）。

两套共用同一份 `config.json`、TTS 朗读与发布文案，可交替发布测数据。

## 成本

| 路线 | 生成成本 | 说明 |
|---|---|---|
| 5 条 AI 视频 | 约 250–500 积分 | 有真实物理运动，但贵、镜头色调易漂移 |
| **5 张 AI 图 ＋ 本地合成（默认）** | **约 25–50 积分** | 动效 / 转场 / 文字 / 配音全本地做，0 生成积分 |

## 安装

```bash
# 依赖
python3.11 -m pip install --break-system-packages cnlunar edge-tts numpy pillow
# 系统需有 ffmpeg（带 libopenh264）；中文字体已随仓库打包在 assets/fonts/，无需另装
#   字体为 Noto Serif/Sans CJK SC Bold 简体中文子集，SIL OFL 1.1 免费商用，见 assets/fonts/OFL.txt

# 放入技能目录
cp -r zaoan-wufu ~/.codebuddy/skills/
```

## 使用（Agent 按此执行）

**每次固定出三版**：画面、文案、封面共用，仅音轨不同——

| 版本 | 音轨 | 文件后缀 |
|---|---|---|
| 1 | 仅 TTS 配音（无背景音乐） | `_1_仅TTS.mp4` |
| 2 | TTS ＋ 清晨鸟叫 | `_2_TTS加鸟叫.mp4` |
| 3 | TTS ＋ 清晨鸟叫 ＋ 轻快晨曲（默认 `morning`：鸟叫＋春日笛声） | `_3_TTS鸟叫加晨曲.mp4` |

一键命令（默认红金大字版，0 积分、0 出图）：

```bash
SK=/root/.codebuddy/skills/zaoan-wufu
RUN=/workspace/zaoan_wufu_run

python3.11 $SK/scripts/render_all.py --date 2026-12-31 --greeting 中午好 --out-dir $RUN
# 可选：--skin qinglv|both、--bgm morning_dizi|gentle|festive、--also-1x1、--mode general、--offset 1
```

`render_all.py` 内部按顺序跑 `generate.py` → `edge-tts` → 三次 `make_audio.py` → 三次合成 → `make_cover.py`，同时生成 `config.json`、`提示词包.md`、`发布文案.txt` 与三张封面。仅当用户要求换新画面时才按 `提示词包.md` 调 ImageGen 出图。

### 常用参数

| 脚本 | 参数 | 说明 |
|---|---|---|
| `render_all.py` | `--date` `--greeting` `--mode` `--skin` `--bgm` `--also-1x1` `--out-dir` | **一键出三版视频＋封面＋发布文案（日常首选）**，其余参数透传 `generate.py` |
| `generate.py` | `--date` / `--offset` | 指定日期或相对今天的天数 |
| | `--mode integrity\|general` | 廉政模式（默认）/ 通用模式 |
| | `--greeting auto\|早安\|中午好\|下午好\|晚上好` | 问候语，默认按时间自动选 |
| | `--integrity-line "…"` | 自定义廉政一句 |
| | `--no-tts` / `--voice` / `--rate` / `--tts-start` | 语音朗读开关、音色、语速、起始时间 |
| | `--signature "…"` | 可选单位落款（需已获授权） |
| | `--bgm <预设名或路径>` | 可选：`morning/morning_dizi/gentle/festive/birds_only` 或自备音乐路径，默认不配 |
| | `--brand "…"` | 右下角小字，默认「智策Ai廉政系」，传空串关闭 |
| `make_audio.py` | `--tts` `--bgm` `--out` | 默认仅 TTS；给 `--bgm` 才混音并 ducking |

## 目录结构

```
zaoan-wufu/
├── SKILL.md                # 技能说明（Agent 读取）
├── data/
│   ├── imagery.json        # 风格锚、负面词、通用/廉政意象库、十二生肖萌宠
│   ├── layout.json         # 画幅、镜头节奏、转场点、字号坐标
│   └── copywriting.json    # 发布文案模板库（标题/开场/正文/转发引导/话题）
├── scripts/
│   ├── render_all.py       # 一键出三版视频（仅TTS / +鸟叫 / +鸟叫晨曲）＋封面＋发布文案
│   ├── generate.py         # 日期 → config.json + 提示词包.md + 发布文案.txt
│   ├── make_audio.py       # 默认仅 TTS；可选混入自备 BGM 并 ducking
│   ├── compose.py          # 青绿五镜版：本地套图 ＋ 动效 ＋ 文字层 → MP4
│   ├── compose_redgold.py  # 红金大字版：本地底图 ＋ 大字版式 → MP4
│   ├── make_cover.py       # 当日封面：9:16 / 6:7 / 1:1
│   └── push_github.sh      # 一键同步推送到 GitHub
└── assets/
    ├── library.json        # 备用素材库索引（40 张）
    ├── redgold/            # 20 张红金底图 bg_01..20.jpg
    ├── qinglv/             # 4 套青绿五镜套图 set_01..04
    ├── cover_bg.jpg        # 封面兜底底图
    ├── fonts/              # 打包字体（思源宋体/黑体 SC 粗体子集，SIL OFL 1.1）
    │   ├── NotoSerifCJKsc-Bold.otf
    │   ├── NotoSansCJKsc-Bold.otf
    │   └── OFL.txt
    ├── audio/              # 免费授权鸟叫与笛声/国风音乐（Mixkit / CC0），许可见 LICENSE.txt
    └── sample_preview.jpg  # 成片预览
```

## 字体（已打包，免费商用）

`assets/fonts/` 随仓库一起分发，换电脑安装后**无需再装系统字体**即可直接合成：

| 文件 | 字体 | 用途 | 授权 |
|---|---|---|---|
| `NotoSerifCJKsc-Bold.otf` | 思源宋体 SC 粗体 | 顶部日期、大字主标题、祝福语 | SIL OFL 1.1 |
| `NotoSansCJKsc-Bold.otf` | 思源黑体 SC 粗体 | 廉洁小字、署名等 | SIL OFL 1.1 |

从 Noto CJK Bold 提取简体中文子集（GB2312 全部 6763 汉字＋仓库文案用字＋常用标点，约 7554 字符），两款合计 8.1 MB，避免整套 47 MB 字体导致仓库过大、推送失败。可免费商用并嵌入视频/图片，许可全文见 `assets/fonts/OFL.txt`。若字体文件缺失，脚本会自动回退到系统 Noto CJK。

## 定制

- 改画风：`data/imagery.json` 的 `style_anchor`
- 改版式 / 字号 / 转场点 / 镜头节奏：`data/layout.json`
- 改廉政一句候选池、节日文案：`scripts/generate.py` 顶部 `INTEGRITY_LINES` / `FESTIVAL_INTEGRITY` / `FESTIVAL_LINE2`
- 改配乐：`scripts/make_audio.py` 的 `melody` 与合成参数

## 发布

本仓库对应 GitHub 账号 `openclawzhangchong`。改完技能后一键同步：

```bash
bash scripts/push_github.sh "<GitHub 令牌>" "chore: 更新说明"
```

令牌只用于本次命令，不会写入仓库或 git remote。

## 注意

- **文字绝不由 AI 生成**，一律本地叠加，保证每天版式稳定、不出错字。
- 农历 / 节气 / 生肖由 `cnlunar` 计算，不靠模型心算。
- 左下角「AI辅助生成画面」为合规标注，建议保留。
- 单位落款仅在获得授权后添加，不主动以官方机构名义落款。
