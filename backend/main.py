from fastapi import FastAPI, Depends, Query, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, func, or_
from datetime import datetime, timedelta
from typing import Optional, List

from database import get_db, init_database, Article
from schemas import ArticleResponse, ArticleList, SearchQuery

app = FastAPI(title="AI Hot News", version="1.0.0")

# 静态文件和模板
app.mount("/static", StaticFiles(directory="../frontend"), name="static")
templates = Jinja2Templates(directory="../frontend")


@app.on_event("startup")
async def startup():
    init_database()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/articles", response_model=ArticleList)
async def get_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("hot_score", regex="^(hot_score|published_at|stars|comments_count)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    source: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取文章列表（支持筛选和排序）"""
    
    query = db.query(Article)
    
    # 默认只显示最近3天的
    if not date_from:
        date_from = (datetime.utcnow() - timedelta(days=3)).strftime("%Y-%m-%d")
    
    # 筛选条件
    if date_from:
        query = query.filter(Article.published_at >= datetime.fromisoformat(date_from))
    if date_to:
        query = query.filter(Article.published_at <= datetime.fromisoformat(date_to))
    if source:
        query = query.filter(Article.source == source)
    if category:
        query = query.filter(Article.category == category)
    if q:
        query = query.filter(or_(
            Article.title.ilike(f"%{q}%"),
            Article.summary.ilike(f"%{q}%"),
            Article.tags.ilike(f"%{q}%")
        ))
    
    # 排序
    sort_column = getattr(Article, sort_by)
    if sort_order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))
    
    # 分页
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    pages = (total + page_size - 1) // page_size
    
    return ArticleList(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages
    )


@app.get("/api/articles/{article_id}", response_model=ArticleResponse)
async def get_article(article_id: int, db: Session = Depends(get_db)):
    """获取单篇文章"""
    article = db.query(Article).filter(Article.id == article_id).first()
    if article:
        article.views += 1
        db.commit()
    return article


@app.get("/api/sources")
async def get_sources(db: Session = Depends(get_db)):
    """获取所有来源（用于筛选）"""
    sources = db.query(Article.source, Article.source_name, func.count(Article.id)).\
        group_by(Article.source, Article.source_name).all()
    return [
        {"source": s[0], "name": s[1] or s[0], "count": s[2]}
        for s in sources
    ]


@app.get("/api/categories")
async def get_categories(db: Session = Depends(get_db)):
    """获取所有分类"""
    categories = db.query(Article.category, func.count(Article.id)).\
        group_by(Article.category).all()
    return [{"name": c[0], "count": c[1]} for c in categories if c[0]]


@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    """获取统计信息"""
    total = db.query(Article).count()
    today = datetime.utcnow().date()
    today_count = db.query(Article).filter(
        func.date(Article.published_at) == today
    ).count()
    yesterday = today - timedelta(days=1)
    yesterday_count = db.query(Article).filter(
        func.date(Article.published_at) == yesterday
    ).count()
    
    return {
        "total": total,
        "today": today_count,
        "yesterday": yesterday_count,
        "last_updated": db.query(Article).order_by(desc(Article.fetched_at)).first().fetched_at if total > 0 else None
    }


@app.post("/api/fetch")
async def trigger_fetch():
    """手动触发抓取（用于测试）"""
    import asyncio
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'scraper'))
    from fetcher import NewsFetcher
    
    fetcher = NewsFetcher()
    articles = await fetcher.fetch_all()
    if articles:
        fetcher.save_to_db(articles)
        return {"status": "success", "count": len(articles)}
    return {"status": "no_data", "count": 0}
