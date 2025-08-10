from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg
import logging
from datetime import datetime, date
from typing import List
import asyncio
import schedule
import threading
import time

from .models import DailyInsights, Insight, NewsArticle, Trend
from .news_scraper import NewsScraper
from .trend_analyzer import TrendAnalyzer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="TrendLens API", description="Daily trend analysis for hospitality, healthcare, and recruitment industries")

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

daily_insights_store = {}
latest_articles_store = []
latest_trends_store = []

news_scraper = NewsScraper()
trend_analyzer = TrendAnalyzer()

@app.on_event("startup")
async def startup_event():
    """Initialize NLTK data and start background scheduler"""
    try:
        import nltk
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        logger.info("NLTK data downloaded successfully")
    except Exception as e:
        logger.error(f"Error downloading NLTK data: {e}")
    
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    logger.info("Background scheduler started")
    
    await generate_daily_insights()

def run_scheduler():
    """Run the daily insights generation scheduler"""
    schedule.every().day.at("06:00").do(lambda: asyncio.create_task(generate_daily_insights()))
    
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

async def generate_daily_insights():
    """Generate daily insights from news articles"""
    try:
        logger.info("Starting daily insights generation")
        
        articles = news_scraper.fetch_all_articles()
        global latest_articles_store
        latest_articles_store = articles
        
        if not articles:
            logger.warning("No articles fetched")
            return
        
        trends = trend_analyzer.identify_trends(articles)
        global latest_trends_store
        latest_trends_store = trends
        
        if not trends:
            logger.warning("No trends identified")
            return
        
        insights = trend_analyzer.generate_insights(trends)
        
        today = date.today().isoformat()
        daily_insights = DailyInsights(
            date=today,
            insights=insights,
            total_articles_processed=len(articles),
            trends_identified=len(trends)
        )
        
        daily_insights_store[today] = daily_insights
        logger.info(f"Generated {len(insights)} insights for {today}")
        
    except Exception as e:
        logger.error(f"Error generating daily insights: {e}")

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/insights/today", response_model=DailyInsights)
async def get_today_insights():
    """Get today's insights"""
    today = date.today().isoformat()
    
    if today not in daily_insights_store:
        await generate_daily_insights()
    
    if today not in daily_insights_store:
        raise HTTPException(status_code=404, detail="No insights available for today")
    
    return daily_insights_store[today]

@app.get("/insights/{date}", response_model=DailyInsights)
async def get_insights_by_date(date: str):
    """Get insights for a specific date (YYYY-MM-DD format)"""
    if date not in daily_insights_store:
        raise HTTPException(status_code=404, detail=f"No insights available for {date}")
    
    return daily_insights_store[date]

@app.get("/insights", response_model=List[DailyInsights])
async def get_all_insights():
    """Get all available daily insights"""
    return list(daily_insights_store.values())

@app.get("/articles/latest", response_model=List[NewsArticle])
async def get_latest_articles():
    """Get the latest fetched articles"""
    return latest_articles_store

@app.get("/trends/latest", response_model=List[Trend])
async def get_latest_trends():
    """Get the latest identified trends"""
    return latest_trends_store

@app.post("/insights/generate")
async def trigger_insights_generation():
    """Manually trigger insights generation"""
    await generate_daily_insights()
    return {"message": "Insights generation triggered successfully"}

@app.get("/stats")
async def get_stats():
    """Get system statistics"""
    return {
        "total_insights_days": len(daily_insights_store),
        "latest_articles_count": len(latest_articles_store),
        "latest_trends_count": len(latest_trends_store),
        "last_update": datetime.now().isoformat()
    }
