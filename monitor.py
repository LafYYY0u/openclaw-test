#!/usr/bin/env python3
import json
import urllib.request
import time
from datetime import datetime

def get_ip_location(ip):
    """获取IP地理位置"""
    # 内网IP
    if ip.startswith(('127.', '10.', '192.168.')) or \
       (ip.startswith('172.') and 16 <= int(ip.split('.')[1]) <= 31):
        return "内网/本地"
    
    try:
        url = f"http://ip-api.com/json/{ip}?fields=country,regionName,city,isp&lang=zh-CN"
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read().decode())
            country = data.get('country', '')
            region = data.get('regionName', '')
            city = data.get('city', '')
            isp = data.get('isp', '')
            return f"{country} {region} {city}".strip()
    except Exception as e:
        return "查询失败"

def parse_log_line(line):
    """解析日志行"""
    parts = line.split()
    if len(parts) < 10:
        return None
    
    try:
        ip = parts[0]
        # 时间格式: [05/Mar/2026:11:32:00 +0800]
        time_match = line[line.find('[')+1:line.find(']')]
        time_str = time_match.split()[0] if ' ' in time_match else time_match
        
        # 请求格式: "GET / HTTP/1.1"
        request_start = line.find('"') + 1
        request_end = line.find('"', request_start)
        request = line[request_start:request_end]
        
        # 状态码
        status = parts[8]
        
        return {
            'ip': ip,
            'time': time_str,
            'request': request,
            'status': status
        }
    except:
        return None

def main():
    print("╔══════════════════════════════════════════════════════════════════════════════════════════════════╗")
    print("║                        🌐 实时访问日志 - IP地理位置监控                                          ║")
    print("╚══════════════════════════════════════════════════════════════════════════════════════════════════╝")
    print()
    print(f"{'时间':<22} {'IP地址':<18} {'地理位置':<35} {'请求':<35} {'状态':<6}")
    print("─" * 118)
    
    # IP缓存
    ip_cache = {}
    
    # 读取已有日志
    try:
        with open('/var/log/nginx/access.log', 'r') as f:
            lines = f.readlines()[-20:]  # 最近20条
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                data = parse_log_line(line)
                if not data:
                    continue
                
                ip = data['ip']
                
                # 获取地理位置
                if ip not in ip_cache:
                    ip_cache[ip] = get_ip_location(ip)
                location = ip_cache[ip]
                
                # 截断显示
                request = data['request'][:33] + '..' if len(data['request']) > 35 else data['request']
                location = location[:33] + '..' if len(location) > 35 else location
                
                print(f"{data['time']:<22} {ip:<18} {location:<35} {request:<35} {data['status']:<6}")
    except Exception as e:
        print(f"读取日志错误: {e}")
    
    print("\n" + "─" * 118)
    print("实时监控中... (Ctrl+C 退出)")
    print("─" * 118 + "\n")
    
    # 实时监控新日志
    try:
        import subprocess
        process = subprocess.Popen(['tail', '-f', '/var/log/nginx/access.log'], 
                                   stdout=subprocess.PIPE, 
                                   stderr=subprocess.PIPE,
                                   text=True)
        
        while True:
            line = process.stdout.readline()
            if not line:
                time.sleep(0.1)
                continue
            
            line = line.strip()
            data = parse_log_line(line)
            if not data:
                continue
            
            ip = data['ip']
            
            # 获取地理位置
            if ip not in ip_cache:
                ip_cache[ip] = get_ip_location(ip)
            location = ip_cache[ip]
            
            # 截断显示
            request = data['request'][:33] + '..' if len(data['request']) > 35 else data['request']
            location = location[:33] + '..' if len(location) > 35 else location
            
            print(f"{data['time']:<22} {ip:<18} {location:<35} {request:<35} {data['status']:<6}", flush=True)
            
    except KeyboardInterrupt:
        print("\n\n监控已停止")
    except Exception as e:
        print(f"\n错误: {e}")

if __name__ == "__main__":
    main()
