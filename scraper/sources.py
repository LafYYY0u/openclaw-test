import httpx
import feedparser
from datetime import datetime, timedelta
from typing import List, Dict
import re

class HackerNewsFetcher:
    """Hacker News AI 相关文章抓取"""
    
    BASE_URL = "https://hacker-news.firebaseio.com/v0"
    AI_KEYWORDS = ['ai', 'artificial intelligence', 'machine learning', 'ml', 'llm', 
                   'gpt', 'openai', 'chatgpt', 'claude', 'neural', 'deep learning']
    
    async def fetch(self) -> List[Dict]:
        articles = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 获取热门故事ID
            resp = await client.get(f"{self.BASE_URL}/topstories.json")
            story_ids = resp.json()[:100]  # 前100个
            
            for story_id in story_ids:
                try:
                    story_resp = await client.get(f"{self.BASE_URL}/item/{story_id}.json")
                    story = story_resp.json()
                    
                    if not story or 'title' not in story:
                        continue
                    
                    # 检查是否AI相关
                    title_lower = story['title'].lower()
                    if not any(kw in title_lower for kw in self.AI_KEYWORDS):
                        continue
                    
                    articles.append({
                        'title': story['title'],
                        'url': story.get('url', f"https://news.ycombinator.com/item?id={story_id}"),
                        'source': 'hackernews',
                        'source_name': 'Hacker News',
                        'external_id': f"hn_{story_id}",
                        'score': story.get('score', 0),
                        'stars': story.get('score', 0),
                        'comments_count': story.get('descendants', 0),
                        'published_at': datetime.fromtimestamp(story.get('time', 0)),
                        'category': self._categorize(title_lower)
                    })
                except Exception as e:
                    print(f"Error fetching story {story_id}: {e}")
                    continue
        
        return articles
    
    def _categorize(self, title: str) -> str:
        if 'llm' in title or 'gpt' in title or 'claude' in title:
            return 'LLM'
        elif 'vision' in title or 'cv' in title or 'image' in title:
            return 'CV'
        elif 'robot' in title:
            return 'Robotics'
        return 'AI'


class RedditFetcher:
    """Reddit AI 社区抓取"""
    
    SUBREDDITS = ['MachineLearning', 'artificial', 'LocalLLaMA', 'OpenAI']
    
    async def fetch(self) -> List[Dict]:
        articles = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            for subreddit in self.SUBREDDITS:
                try:
                    url = f"https://www.reddit.com/r/{subreddit}/top.json?t=day&limit=25"
                    resp = await client.get(url, headers={'User-Agent': 'AI-HotNews/1.0'})
                    data = resp.json()
                    
                    for post in data.get('data', {}).get('children', []):
                        post_data = post['data']
                        articles.append({
                            'title': post_data['title'],
                            'url': post_data.get('url_overridden_by_dest') or f"https://reddit.com{post_data['permalink']}",
                            'source': 'reddit',
                            'source_name': f"Reddit r/{subreddit}",
                            'external_id': f"reddit_{post_data['id']}",
                            'score': int(post_data['score']),
                            'stars': int(post_data['ups']),
                            'comments_count': post_data['num_comments'],
                            'published_at': datetime.fromtimestamp(post_data['created_utc']),
                            'category': 'AI'
                        })
                except Exception as e:
                    print(f"Error fetching reddit {subreddit}: {e}")
                    continue
        
        return articles


class GitHubTrendingFetcher:
    """GitHub AI 项目 Trending"""
    
    AI_TOPICS = ['artificial-intelligence', 'machine-learning', 'deep-learning', 
                 'neural-network', 'tensorflow', 'pytorch', 'nlp', 'llm']
    
    async def fetch(self) -> List[Dict]:
        articles = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 使用 GitHub Search API 获取最近热门的 AI 项目
            query = "created:>" + (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            topics_query = " OR ".join([f"topic:{t}" for t in self.AI_TOPICS])
            
            url = f"https://api.github.com/search/repositories?q={topics_query}+created:>{query}&sort=stars&order=desc&per_page=30"
            
            try:
                resp = await client.get(url, headers={'User-Agent': 'AI-HotNews/1.0'})
                data = resp.json()
                
                for repo in data.get('items', []):
                    articles.append({
                        'title': f"[GitHub] {repo['full_name']}: {repo['description'] or 'No description'}",
                        'url': repo['html_url'],
                        'source': 'github',
                        'source_name': 'GitHub Trending',
                        'external_id': f"github_{repo['id']}",
                        'score': repo['stargazers_count'],
                        'stars': repo['stargazers_count'],
                        'comments_count': repo['open_issues_count'],
                        'published_at': datetime.fromisoformat(repo['created_at'].replace('Z', '+00:00')),
                        'category': 'Open Source'
                    })
            except Exception as e:
                print(f"Error fetching github: {e}")
        
        return articles


class PapersWithCodeFetcher:
    """Papers With Code 最新论文"""
    
    async def fetch(self) -> List[Dict]:
        articles = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                # PwC API
                url = "https://paperswithcode.com/api/v1/papers/?ordering=-published&page_size=30"
                resp = await client.get(url)
                data = resp.json()
                
                yesterday = datetime.now() - timedelta(days=1)
                
                for paper in data.get('results', []):
                    published = datetime.fromisoformat(paper['published'].replace('Z', '+00:00'))
                    
                    # 只取昨天的
                    if published.date() < yesterday.date():
                        continue
                    
                    articles.append({
                        'title': f"[Paper] {paper['title']}",
                        'url': paper.get('url_pdf') or paper.get('url_abs') or f"https://paperswithcode.com/paper/{paper['id']}",
                        'source': 'paperswithcode',
                        'source_name': 'Papers With Code',
                        'external_id': f"pwc_{paper['id']}",
                        'summary': paper.get('abstract', '')[:500],
                        'score': paper.get('git_stars', 0) or 0,
                        'stars': paper.get('git_stars', 0) or 0,
                        'comments_count': 0,
                        'published_at': published,
                        'category': 'Research'
                    })
            except Exception as e:
                print(f"Error fetching paperswithcode: {e}")
        
        return articles
