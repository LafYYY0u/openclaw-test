import asyncio
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Dict
import math

from database import SessionLocal, Article
from sources import HackerNewsFetcher, RedditFetcher, GitHubTrendingFetcher, PapersWithCodeFetcher


class HotScoreCalculator:
    """计算文章热度分数"""
    
    @staticmethod
    def calculate(article: Dict) -> float:
        """
        热度算法（类似 Hacker News 热度算法）
        考虑因素：
        - 基础分数（stars/score）
        - 评论互动
        - 时间衰减
        """
        score = article.get('score', 0) or 0
        comments = article.get('comments_count', 0) or 0
        stars = article.get('stars', 0) or 0
        
        # 基础热度 = stars + 评论 * 2（评论权重更高）
        base_hotness = stars + (comments * 2)
        
        # 时间衰减（越新分数越高）
        published = article.get('published_at')
        if published:
            hours_ago = (datetime.utcnow() - published).total_seconds() / 3600
            # 24小时内线性衰减
            time_factor = max(0.1, 1 - (hours_ago / 48))
        else:
            time_factor = 0.5
        
        # 来源加成
        source_bonus = {
            'hackernews': 1.2,
            'reddit': 1.0,
            'github': 1.3,  # GitHub 项目质量较高
            'paperswithcode': 1.1
        }.get(article.get('source'), 1.0)
        
        hot_score = base_hotness * time_factor * source_bonus
        return round(hot_score, 2)


class NewsFetcher:
    """主抓取器"""
    
    def __init__(self):
        self.fetchers = [
            HackerNewsFetcher(),
            RedditFetcher(),
            GitHubTrendingFetcher(),
            PapersWithCodeFetcher()
        ]
    
    async def fetch_all(self) -> List[Dict]:
        """并行抓取所有源"""
        all_articles = []
        
        tasks = [fetcher.fetch() for fetcher in self.fetchers]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, Exception):
                print(f"Fetcher error: {result}")
                continue
            all_articles.extend(result)
        
        # 计算热度分数
        for article in all_articles:
            article['hot_score'] = HotScoreCalculator.calculate(article)
        
        # 按热度排序
        all_articles.sort(key=lambda x: x['hot_score'], reverse=True)
        
        return all_articles
    
    def save_to_db(self, articles: List[Dict]):
        """保存到数据库（去重）"""
        db = SessionLocal()
        added = 0
        updated = 0
        
        try:
            for article_data in articles:
                # 检查是否已存在
                existing = db.query(Article).filter(
                    Article.external_id == article_data['external_id']
                ).first()
                
                if existing:
                    # 更新热度数据
                    existing.hot_score = article_data['hot_score']
                    existing.score = article_data['score']
                    existing.stars = article_data['stars']
                    existing.comments_count = article_data['comments_count']
                    updated += 1
                else:
                    # 新建
                    article = Article(
                        title=article_data['title'],
                        url=article_data['url'],
                        source=article_data['source'],
                        source_name=article_data.get('source_name'),
                        summary=article_data.get('summary'),
                        published_at=article_data['published_at'],
                        external_id=article_data['external_id'],
                        score=article_data.get('score', 0),
                        stars=article_data.get('stars', 0),
                        comments_count=article_data.get('comments_count', 0),
                        category=article_data.get('category', 'AI'),
                        hot_score=article_data['hot_score']
                    )
                    db.add(article)
                    added += 1
            
            db.commit()
            print(f"✅ Saved: {added} new, {updated} updated. Total: {len(articles)}")
        except Exception as e:
            db.rollback()
            print(f"❌ Database error: {e}")
            raise
        finally:
            db.close()


async def main():
    """主函数"""
    print(f"🚀 Starting news fetch at {datetime.now()}")
    
    fetcher = NewsFetcher()
    articles = await fetcher.fetch_all()
    
    if articles:
        fetcher.save_to_db(articles)
        print(f"✅ Fetch complete! Got {len(articles)} articles")
        # 打印前10条
        for i, a in enumerate(articles[:10], 1):
            print(f"{i}. [{a['hot_score']:.1f}] {a['title'][:60]}... ({a['source']})")
    else:
        print("⚠️ No articles fetched")


if __name__ == "__main__":
    asyncio.run(main())
