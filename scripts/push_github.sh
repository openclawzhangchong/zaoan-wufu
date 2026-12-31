#!/usr/bin/env bash
# 把 zaoan-wufu 技能同步并推送到 GitHub。
# 用法: bash push_github.sh <TOKEN> ["commit message"]
# 账号固定 openclawzhangchong，仓库 zaoan-wufu；令牌只在本次命令里用，不落盘。
set -uo pipefail

TOKEN="${1:-}"
MSG="${2:-chore: 同步技能更新}"
ACCOUNT="${GH_ACCOUNT:-openclawzhangchong}"
REPO_NAME="${GH_REPO:-zaoan-wufu}"
SK="${SK_DIR:-/root/.codebuddy/skills/zaoan-wufu}"
WORK="${WORK_DIR:-/workspace/zaoan-wufu-repo}"
API="https://api.github.com"

if [ -z "$TOKEN" ]; then
  echo "用法: bash push_github.sh <GitHub 令牌> [commit message]"; exit 1
fi

# 1. 校验令牌与账号
LOGIN=$(curl -s -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" "$API/user" \
  | python3.11 -c "import sys,json;print(json.load(sys.stdin).get('login',''))")
if [ -z "$LOGIN" ]; then
  echo "✗ 令牌无效或已过期"; exit 1
fi
echo "✓ 令牌账号: $LOGIN"
if [ "$LOGIN" != "$ACCOUNT" ]; then
  echo "⚠ 令牌账号与约定账号 $ACCOUNT 不一致，将按实际账号 $LOGIN 推送"
  ACCOUNT="$LOGIN"
fi

# 2. 同步技能文件到仓库目录（保留仓库自己的 README / .git / assets）
mkdir -p "$WORK"
if [ -d "$SK/data" ]; then
  mkdir -p "$WORK/data" "$WORK/scripts"
  cp -f "$SK"/SKILL.md "$WORK"/
  cp -f "$SK"/data/*.json "$WORK"/data/
  cp -f "$SK"/scripts/*.py "$WORK"/scripts/
  cp -f "$SK"/scripts/*.sh "$WORK"/scripts/ 2>/dev/null || true
  [ -d "$SK/assets" ] && mkdir -p "$WORK/assets" && cp -n "$SK"/assets/* "$WORK"/assets/ 2>/dev/null || true
fi
printf '__pycache__/\n*.pyc\n.venv/\n' > "$WORK/.gitignore"

# 3. 确保仓库存在
if ! curl -sf -H "Authorization: Bearer $TOKEN" "$API/repos/$ACCOUNT/$REPO_NAME" > /dev/null; then
  echo "→ 创建仓库 $ACCOUNT/$REPO_NAME"
  curl -s -X POST -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \
    "$API/user/repos" -d "{\"name\":\"$REPO_NAME\",\"description\":\"早安五福：每日10秒吉祥祝福短视频技能\",\"private\":false}" > /dev/null
fi

# 4. 提交并推送
cd "$WORK"
[ -d .git ] || { git init -q; git config user.name "$ACCOUNT"; git config user.email "$ACCOUNT@users.noreply.github.com"; }
git branch -M main
git add -A
if git diff --cached --quiet; then
  echo "→ 无内容变更，跳过提交"
else
  git commit -q -m "$MSG"
  echo "✓ 提交: $MSG"
fi
git remote remove origin 2>/dev/null || true
git remote add origin "https://${TOKEN}@github.com/${ACCOUNT}/${REPO_NAME}.git"
git push -u origin main 2>&1 | tail -3
git remote set-url origin "https://github.com/${ACCOUNT}/${REPO_NAME}.git"   # 清掉带令牌的地址
echo "✓ 已推送: https://github.com/${ACCOUNT}/${REPO_NAME}"
