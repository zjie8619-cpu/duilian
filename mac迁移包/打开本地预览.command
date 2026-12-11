#!/bin/bash
cd "$(dirname "$0")" || exit 1
echo "本地地址： http://localhost:8899/duilian.html"
echo "关闭：按 Control + C"
open "http://localhost:8899/duilian.html" 2>/dev/null
python3 -m http.server 8899
