#!/bin/bash
# 查看访问日志脚本

LOG_FILE="/var/log/nginx/access.log"

echo "=== 最近10条访问记录 ==="
tail -10 $LOG_FILE

echo ""
echo "=== 统计独立 IP 数量 ==="
awk '{print $1}' $LOG_FILE | sort | uniq | wc -l

echo ""
echo "=== 访问最多的 IP Top 10 ==="
awk '{print $1}' $LOG_FILE | sort | uniq -c | sort -rn | head -10

echo ""
echo "=== 实时监控新访问（Ctrl+C 退出）==="
tail -f $LOG_FILE
