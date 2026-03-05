from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# 数据库路径
DATABASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'database')
os.makedirs(DATABASE_DIR, exist_ok=True)
DATABASE_URL = f"sqlite:///{os.path.join(DATABASE_DIR, 'ai_hotnews.db')}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Article(Base):
    __tablename__ = "articles"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False, index=True)
    url = Column(String(1000), nullable=False)
    source = Column(String(100), nullable=False, index=True)  # 来源：hn, reddit, github等
    source_name = Column(String(200))  # 来源名称
    summary = Column(Text)
    published_at = Column(DateTime, index=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    
    # 热度指标
    score = Column(Integer, default=0)  # 基础分数
    stars = Column(Integer, default=0)  # 星标/点赞数
    comments_count = Column(Integer, default=0)  # 评论数
    views = Column(Integer, default=0)  # 浏览量
    
    # 分类标签
    category = Column(String(100))  # AI, ML, LLM, CV等
    tags = Column(String(500))  # 逗号分隔的标签
    
    # 搜索相关
    is_featured = Column(Boolean, default=False)  # 是否精选
    hot_score = Column(Float, default=0.0)  # 综合热度分数，用于排序
    
    # 唯一标识（防止重复）
    external_id = Column(String(200), unique=True, index=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_database():
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized!")

if __name__ == "__main__":
    init_database()
