#!/bin/bash
# AI Hot News 启动脚本

cd "$(dirname "$0")"

echo "🚀 AI Hot News 启动脚本"
echo "========================"

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装"
    exit 1
fi

# 安装依赖
echo "📦 安装依赖..."
cd backend
pip install -r requirements.txt -q

# 初始化数据库
echo "🗄️ 初始化数据库..."
python init_db.py

# 启动服务
echo "🌐 启动服务..."
echo "访问地址: http://localhost:8000"
echo ""
python -c "
import asyncio
import sys
sys.path.append('..')

# 先抓取一次数据
print('📡 首次抓取数据...')
from scraper.fetcher import NewsFetcher

async def first_fetch():
    fetcher = NewsFetcher()
    articles = await fetcher.fetch_all()
    if articles:
        fetcher.save_to_db(articles)
        print(f'✅ 已抓取 {len(articles)} 篇文章')
    else:
        print('⚠️ 本次未抓取到文章')

asyncio.run(first_fetch())
"

# 启动 Web 服务
echo ""
echo "🚀 启动 Web 服务..."
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
