import feedparser
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from datetime import datetime, timedelta
import logging
from .models import NewsArticle

logger = logging.getLogger(__name__)

class NewsSourceConfig:
    HOSPITALITY_SOURCES = [
        {
            "name": "Hotel Management",
            "rss_url": "https://www.hotelmanagement.net/rss.xml",
            "industry": "hospitality"
        },
        {
            "name": "Skift",
            "rss_url": "https://skift.com/feed/",
            "industry": "hospitality"
        },
        {
            "name": "Travel Weekly",
            "rss_url": "https://www.travelweekly.com/rss",
            "industry": "hospitality"
        }
    ]
    
    HEALTHCARE_SOURCES = [
        {
            "name": "Healthcare Dive",
            "rss_url": "https://www.healthcaredive.com/feeds/news/",
            "industry": "healthcare"
        },
        {
            "name": "Becker's Hospital Review",
            "rss_url": "https://www.beckershospitalreview.com/rss-feeds/",
            "industry": "healthcare"
        },
        {
            "name": "Modern Healthcare",
            "rss_url": "https://www.modernhealthcare.com/rss.xml",
            "industry": "healthcare"
        }
    ]
    
    RECRUITMENT_SOURCES = [
        {
            "name": "HR Dive",
            "rss_url": "https://www.hrdive.com/feeds/news/",
            "industry": "recruitment"
        },
        {
            "name": "RecruitingDaily",
            "rss_url": "https://recruitingdaily.com/feed/",
            "industry": "recruitment"
        },
        {
            "name": "SHRM",
            "rss_url": "https://www.shrm.org/rss/all.xml",
            "industry": "recruitment"
        }
    ]

class NewsScraper:
    def __init__(self):
        self.sources = (
            NewsSourceConfig.HOSPITALITY_SOURCES + 
            NewsSourceConfig.HEALTHCARE_SOURCES + 
            NewsSourceConfig.RECRUITMENT_SOURCES
        )
    
    def fetch_articles_from_rss(self, source: Dict) -> List[NewsArticle]:
        articles = []
        try:
            import requests
            headers = {'User-Agent': 'TrendLens/1.0 (News Aggregator)'}
            response = requests.get(source["rss_url"], headers=headers, timeout=15)
            
            if response.status_code != 200:
                logger.warning(f"HTTP {response.status_code} for {source['name']}")
                return articles
            
            feed = feedparser.parse(response.content)
            
            for entry in feed.entries[:10]:  # Limit to 10 most recent articles per source
                try:
                    published_date = datetime.now()
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published_date = datetime(*entry.published_parsed[:6])
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        published_date = datetime(*entry.updated_parsed[:6])
                    
                    if published_date < datetime.now() - timedelta(days=7):
                        continue
                    
                    content = ""
                    if hasattr(entry, 'summary'):
                        content = entry.summary
                    elif hasattr(entry, 'description'):
                        content = entry.description
                    
                    if content:
                        soup = BeautifulSoup(content, 'html.parser')
                        content = soup.get_text().strip()
                    
                    article = NewsArticle(
                        title=entry.title,
                        content=content,
                        url=entry.link,
                        source=source["name"],
                        industry=source["industry"],
                        published_date=published_date
                    )
                    articles.append(article)
                    
                except Exception as e:
                    logger.error(f"Error processing article from {source['name']}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error fetching RSS feed from {source['name']}: {e}")
        
        return articles
    
    def fetch_all_articles(self) -> List[NewsArticle]:
        all_articles = []
        
        for source in self.sources:
            logger.info(f"Fetching articles from {source['name']}")
            articles = self.fetch_articles_from_rss(source)
            all_articles.extend(articles)
            logger.info(f"Fetched {len(articles)} articles from {source['name']}")
        
        logger.info(f"Total articles fetched: {len(all_articles)}")
        return all_articles
