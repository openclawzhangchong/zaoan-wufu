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
- **声音**：默认**只放 TTS 朗读（顶部日期主题＋底部祝福语，成熟男声云扬），不配背景音乐、不加合成音效**；如自备音乐，用 `--bgm <文件路径>` 混入，自动淡入淡出并在人声段压低
- **发布文案**：每天同时输出 `发布文案.txt`（衡水体：「今天是XX好运日！＋短祝福排比＋约15个话题＋落款」，直接可粘贴视频号/抖音），面向 50–60 岁男性转发；廉洁只留 2 个话题在末尾、画面小字
- **模式**：默认「廉政模式」（青莲、翠竹、苍松、明月清风等清正意象），可用 `--mode general` 切通用吉祥模式

## 本地备用素材库（默认 0 积分）

仓库已内置 **40 张备用底图**，每天由 `generate.py` 按日期＋季节＋节日自动挑图写入 `config.assets`，**无需再调 AI 出图，日常出片 0 生成积分**：

| 类别 | 数量 | 目录 | 用途 |
|---|---|---|---|
| 红金底图 | 20 张 | `assets/redgold/bg_01..20.jpg` | 红金大字版成片＋当日封面共用，上方暖金留白下方花卉，覆盖四季与元旦/春节/中秋/国庆 |
| 青绿五镜套图 | 4 套 × 5 张 | `assets/qinglv/set_01..04/` | 青绿五镜版，每套同风格锚、色调一致，含生肖萌宠收尾 |

索引见 `assets/library.json`。只有想换新画风时才按 `config` 里的提示词调 ImageGen，并把新图传给 `--image` / `--images-dir`。要扩充素材：把 1080×1920 JPEG 放入对应目录，在 `library.json` 追加一条记录即可。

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

```bash
SK=/root/.codebuddy/skills/zaoan-wufu
RUN=/workspace/zaoan_wufu_run

# 1. 生成当日配置、5 条出图提示词与发布文案（自动算农历 / 干支 / 节气 / 节日 / 生肖 / 问候语）
python3.11 $SK/scripts/generate.py --date 2026-12-31 --greeting 中午好 --out-dir $RUN

# 2. 读 $RUN/config.json 的 shots[i].prompt，按顺序出 5 张 9:16 图 → shot_1.png ... shot_5.png
#    第 1 张不带参考图；第 2–5 张用 shot_1.png 作参考图，保证风格统一

# 3. 合成底部祝福语 TTS（config.audio.tts_text / voice / rate）
# 4. 配乐＋转场音效＋TTS ducking 混音
python3.11 $SK/scripts/make_audio.py --config $RUN/config.json --tts $RUN/tts.mp3 --out $RUN/audio.wav

# 5. 合成 10 秒成片
python3.11 $SK/scripts/compose.py --config $RUN/config.json --images-dir $RUN --audio $RUN/audio.wav --out out.mp4
```

### 常用参数

| 脚本 | 参数 | 说明 |
|---|---|---|
| `generate.py` | `--date` / `--offset` | 指定日期或相对今天的天数 |
| | `--mode integrity\|general` | 廉政模式（默认）/ 通用模式 |
| | `--greeting auto\|早安\|中午好\|下午好\|晚上好` | 问候语，默认按时间自动选 |
| | `--integrity-line "…"` | 自定义廉政一句 |
| | `--no-tts` / `--voice` / `--rate` / `--tts-start` | 语音朗读开关、音色、语速、起始时间 |
| | `--signature "…"` | 可选单位落款（需已获授权） |
| | `--bgm <路径>` | 可选：混入自备背景音乐，默认不配 |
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
