#!/usr/bin/env bash
# 智孪安澜平台 - 一键启动前端 dev server
# 后端(8081)和算法(8000)通常作为独立进程长期存活，本脚本只拉起前端(5173)
# 用法: bash start-dev.sh

set -e
cd "$(dirname "$0")/frontend"

# 端口检查：5173 已在监听就直接退出
if netstat -ano 2>/dev/null | grep -q ":5173.*LISTENING"; then
  echo "[skip] 前端 dev server 已在 5173 运行"
  echo "  访问: http://localhost:5173"
  exit 0
fi

echo "[start] 启动 vite dev server..."
# nohup + disown 让进程脱离父 shell，避免后台任务系统回收
nohup node --max-old-space-size=12288 ./node_modules/vite/bin/vite.js --host \
  > /tmp/vite-dev.log 2>&1 &
VITE_PID=$!
disown $VITE_PID 2>/dev/null || true

# 等待就绪
for i in 1 2 3 4 5 6 7 8 9 10; do
  sleep 1
  if curl -s http://localhost:5173/ > /dev/null 2>&1; then
    echo "[ok] 前端已就绪 (PID=$VITE_PID)"
    echo "  访问: http://localhost:5173"
    echo "  日志: /tmp/vite-dev.log"
    echo "  停止: kill $VITE_PID  或  powershell -Command \"Stop-Process -Id $VITE_PID\""
    exit 0
  fi
done

echo "[fail] 前端 10 秒内未就绪，查看日志: /tmp/vite-dev.log"
tail -10 /tmp/vite-dev.log 2>/dev/null
exit 1
