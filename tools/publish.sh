#!/usr/bin/env bash
# 一键发布：构建 -> 本地检查 -> 提交 -> 推送 GitHub（走 GitHub API）
# 推送后阿里云 ESA Pages 会自动拉取仓库、构建并上线
# 用法: tools/publish.sh ["提交说明"]
set -euo pipefail
cd "$(dirname "$0")/.."

MESSAGE="${1:-更新博客 $(date '+%Y-%m-%d %H:%M')}"

echo "[1/4] 构建站点"
npx hexo clean >/dev/null
npx hexo generate

# ESA Pages 限制：每个项目最多 2000 个静态文件
FILES=$(find public -type f | wc -l | tr -d ' ')
echo "    生成 ${FILES} 个文件（ESA Pages 上限 2000）"
if [ "$FILES" -gt 2000 ]; then
  echo "超过 2000 文件上限，已中止发布。"
  echo "建议：图片不要放仓库里/不要放进 source/img，改用图床。"
  exit 1
fi

echo "[2/4] 提交到本地 git"
git add -A
if git diff --cached --quiet; then
  echo "    没有改动，跳过推送。"
  exit 0
fi
git commit -m "$MESSAGE"

echo "[3/4] 推送到 GitHub (huxinga1/blog)"
# github.com 的 git 端口在 NAS 上不通，走 api.github.com 推送（见 github_push.py）
python3 tools/github_push.py "$MESSAGE"

echo "[4/4] 完成，ESA Pages 会自动构建并发布（约 1-3 分钟）"
