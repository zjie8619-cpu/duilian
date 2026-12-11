#!/bin/bash
cd "$(dirname "$0")" || exit 1
echo "=== 部署到线上 ==="
python3 deploy.py
echo ""
read -n 1 -s -r -p "按任意键关闭窗口"
