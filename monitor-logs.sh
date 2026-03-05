#!/bin/bash
# 实时显示带地理位置的访问日志

LOG_FILE="/var/log/nginx/access.log"

# 获取IP地理位置的函数
get_ip_location() {
    local ip=$1
    
    # 排除内网IP
    if [[ $ip =~ ^127\. ]] || [[ $ip =~ ^10\. ]] || [[ $ip =~ ^192\.168\. ]] || [[ $ip =~ ^172\.(1[6-9]|2[0-9]|3[01])\. ]]; then
        echo "内网/本地"
        return
    fi
    
    # 查询IP地理位置 (使用 ip-api.com 免费版)
    local result=$(curl -s "http://ip-api.com/json/${ip}?fields=country,regionName,city&lang=zh-CN" 2>/dev/null)
    
    if [ -n "$result" ]; then
        local country=$(echo "$result" | grep -o '"country":"[^"]*"' | cut -d'"' -f4)
        local region=$(echo "$result" | grep -o '"regionName":"[^"]*"' | cut -d'"' -f4)
        local city=$(echo "$result" | grep -o '"city":"[^"]*"' | cut -d'"' -f4)
        
        if [ -n "$country" ]; then
            echo "${country} ${region} ${city}" | sed 's/  / /g'
        else
            echo "未知位置"
        fi
    else
        echo "查询失败"
    fi
}

# 清屏并显示标题
clear
echo "╔══════════════════════════════════════════════════════════════════════════════════════════════════════╗"
echo "║                           🌐 实时访问日志 - IP地理位置监控                                          ║"
echo "╚══════════════════════════════════════════════════════════════════════════════════════════════════════╝"
echo ""
echo "时间                    IP地址              地理位置                           请求                        状态"
echo "─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────"

# 缓存IP位置
declare -A ip_cache

# 实时监控日志
tail -f "$LOG_FILE" | while read line; do
    # 提取信息
    ip=$(echo "$line" | awk '{print $1}')
    time=$(echo "$line" | awk -F'[\\[\\]]' '{print $2}' | cut -d' ' -f1)
    request=$(echo "$line" | awk -F'"' '{print $2}')
    status=$(echo "$line" | awk '{print $9}')
    
    # 获取地理位置（使用缓存）
    if [ -z "${ip_cache[$ip]}" ]; then
        location=$(get_ip_location "$ip")
        ip_cache[$ip]="$location"
    else
        location="${ip_cache[$ip]}"
    fi
    
    # 格式化输出
    printf "%-20s  %-18s  %-35s  %-30s  %s\n" "$time" "$ip" "$location" "${request:0:30}" "$status"
done
