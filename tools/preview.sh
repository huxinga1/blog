#!/usr/bin/env bash
# 本地预览（http://localhost:4000，Ctrl+C 停止）
set -euo pipefail
cd "$(dirname "$0")/.."

echo "预览地址: http://localhost:4000"
exec npx hexo server
