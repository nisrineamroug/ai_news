"""Scraping endpoints"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/scrape", tags=["scraping"])

class ScrapingRequest(BaseModel):
    """Request model for scraping"""
    scraper_type: str  # 'rss', 'html', or 'both'
    limit_per_source: int = 5

@router.post("")
async def scrape_articles(request: ScrapingRequest):
    """
    Scrape articles from configured sources.
    
    Args:
        scraper_type: 'rss', 'html', or 'both'
        limit_per_source: Max articles per source
    
    Returns:
        Scraping results with article count
    """
    logger.info(f"📡 Scraping request: {request.scraper_type} (limit: {request.limit_per_source})")
    
    try:
        from backend.services.scrapers.rss_scraper import RSSScraper
        from backend.services.scrapers.html_scraper import HTMLScraper
        
        articles = []
        
        if request.scraper_type in ['rss', 'both']:
            rss_scraper = RSSScraper()
            rss_articles = rss_scraper.scrape_all(limit_per_source=request.limit_per_source)
            articles.extend(rss_articles)
        
        if request.scraper_type in ['html', 'both']:
            html_scraper = HTMLScraper()
            html_articles = html_scraper.scrape_all(limit_per_source=request.limit_per_source)
            articles.extend(html_articles)
        
        return {
            "status": "success",
            "scraper_type": request.scraper_type,
            "total_articles": len(articles),
            "articles": articles,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    
    except Exception as e:
        logger.error(f"❌ Scraping failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
