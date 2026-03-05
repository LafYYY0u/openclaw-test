# AI 热点文章聚合器

每日自动抓取全网 AI 热点文章，按热度排序展示，支持关键词搜索。

## 功能特性

- 🔥 每日自动抓取昨日 AI 热点文章
- ⭐ 按热度、星标、时间排序
- 🔍 关键词搜索
- 🌐 全网数据源（Hacker News、Reddit、GitHub、知乎等）
- 📱 响应式 Web 界面
- ⏰ 每天早上自动更新

## 技术栈

- **后端**: Python + FastAPI
- **前端**: HTML + TailwindCSS + Alpine.js
- **数据库**: SQLite
- **爬虫**: RSS + API 聚合
- **定时任务**: APScheduler

## 快速开始

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
python init_db.py
```

### 3. 启动服务

```bash
python main.py
```

访问 http://localhost:8000

### 4. 手动触发抓取（可选）

```bash
python -m scraper.fetcher
```

## 部署

### Docker 部署

```bash
docker-compose up -d
```

## 目录结构

```
ai-hotnews/
├── backend/          # FastAPI 后端
├── frontend/         # Web 前端
├── scraper/          # 数据抓取
├── database/         # 数据库文件
└── docker-compose.yml
```

## 数据源

- Hacker News (AI 相关)
- Reddit (r/MachineLearning, r/artificial)
- GitHub Trending
- 知乎 AI 话题
- Twitter/X AI 热门
- Papers With Code

## 定时任务

每天 7:00 AM 自动抓取昨日文章并更新数据库。
