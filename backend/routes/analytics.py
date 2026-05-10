"""Analytics endpoints (Gold layer)"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.post("/generate")
async def generate_analytics_api(articles: List[Dict], days: int = Query(default=7, ge=1, le=30)):
    """Generate analytics from recent articles."""
    try:
        from backend.services.analytics.trends import AnalyticsService
        
        analytics = AnalyticsService.generate_full_analytics(articles, days=days)
        return {
            "status": "success",
            "analytics": analytics,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        logger.error(f"❌ Analytics generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trends")
async def get_trends(days: int = Query(default=7, ge=1, le=30)):
    """Get current trends from PostgreSQL."""
    try:
        from backend.utils.postgres_client import PostgresClient
        
        postgres_client = PostgresClient()
        if not postgres_client.connect():
            raise HTTPException(status_code=503, detail="PostgreSQL unavailable")
        
        trends = postgres_client.get_articles_per_day(days=days)
        sources = postgres_client.get_articles_per_source(days=days)
        categories = postgres_client.get_articles_per_category(days=days)
        keywords = postgres_client.get_keyword_trends(limit=15) # Keywords are global for now
        tools = postgres_client.get_top_tools(days=days, limit=10)
        
        postgres_client.disconnect()
        
        return {
            "status": "success",
            "window_days": days,
            "trends": trends,
            "sources": sources,
            "categories": categories,
            "keywords": keywords,
            "tools": tools,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        logger.error(f"❌ Error fetching analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/articles")
async def get_recent_articles(limit: int = Query(default=50, ge=1, le=200)):
    """Get most recent articles from Gold layer."""
    try:
        from backend.utils.postgres_client import PostgresClient
        
        postgres_client = PostgresClient()
        if not postgres_client.connect():
            raise HTTPException(status_code=503, detail="PostgreSQL unavailable")
        
        articles = postgres_client.get_recent_articles(limit=limit)
        postgres_client.disconnect()
        
        return {
            "status": "success",
            "count": len(articles),
            "articles": articles,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        logger.error(f"❌ Error fetching recent articles: {e}")
        raise HTTPException(status_code=500, detail=str(e))
