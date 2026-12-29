#!/usr/bin/env bash
# 新建一篇文章
# 用法: tools/new-post.sh "文章标题" [英文slug]
#   例: tools/new-post.sh "周末拍了几张日落" weekend-sunset
set -euo pipefail
cd "$(dirname "$0")/.."

if [ $# -lt 1 ]; then
  echo "用法: tools/new-post.sh \"文章标题\" [英文slug]"
  echo "  例: tools/new-post.sh \"周末拍了几张日落\" weekend-sunset"
  exit 1
fi

title="$1"
slug="${2:-}"

if [ -n "$slug" ]; then
  npx hexo new post "$title" --slug "$slug"
else
  npx hexo new post "$title"
fi

echo ""
echo "已创建，到 source/_posts/ 编辑 md 文件，然后运行 tools/publish.sh 发布"
