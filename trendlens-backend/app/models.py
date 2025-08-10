from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class NewsArticle(BaseModel):
    title: str
    content: str
    url: str
    source: str
    industry: str
    published_date: datetime
    summary: Optional[str] = None

class Trend(BaseModel):
    keyword: str
    frequency: int
    industry: str
    articles: List[NewsArticle]
    trend_score: float
    first_seen: datetime

class Insight(BaseModel):
    title: str
    description: str
    industry: str
    trend_keywords: List[str]
    actionable_recommendation: str
    confidence_score: float
    supporting_articles: List[str]
    generated_date: datetime

class DailyInsights(BaseModel):
    date: str
    insights: List[Insight]
    total_articles_processed: int
    trends_identified: int
