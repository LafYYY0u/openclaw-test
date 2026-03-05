from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class ArticleBase(BaseModel):
    title: str
    url: str
    source: str
    source_name: Optional[str] = None
    summary: Optional[str] = None
    published_at: Optional[datetime] = None
    score: int = 0
    stars: int = 0
    comments_count: int = 0
    category: Optional[str] = None
    tags: Optional[str] = None
    external_id: str

class ArticleCreate(ArticleBase):
    pass

class ArticleResponse(ArticleBase):
    id: int
    fetched_at: datetime
    hot_score: float
    is_featured: bool
    views: int
    
    class Config:
        from_attributes = True

class ArticleList(BaseModel):
    items: List[ArticleResponse]
    total: int
    page: int
    page_size: int
    pages: int

class SearchQuery(BaseModel):
    q: Optional[str] = None
    source: Optional[str] = None
    category: Optional[str] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    sort_by: str = "hot_score"  # hot_score, published_at, stars, comments_count
    sort_order: str = "desc"
    page: int = 1
    page_size: int = 20
