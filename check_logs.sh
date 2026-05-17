#!/bin/bash
LOG_DIR="/root/MetaPal"
BACKUP_COUNT=$(ls -1 $LOG_DIR/server.log.*.gz 2>/dev/null | wc -l)
MAIN_SIZE=$(du -h $LOG_DIR/server.log 2>/dev/null | cut -f1)

echo "=== 日志状态 $(date) ==="
echo "主日志大小: $MAIN_SIZE"
echo "备份文件数: $BACKUP_COUNT"
echo "磁盘使用: $(df -h / | tail -1 | awk '{print $5}')"
