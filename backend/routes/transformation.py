"""Transformation endpoints (Silver layer)"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/transform", tags=["transformation"])

@router.post("/clean")
async def clean_articles(articles: List[Dict]):
    """Clean Bronze articles to Silver"""
    try:
        from backend.services.transformations.clean_html import TextCleaner
        
        cleaner = TextCleaner()
        cleaned = []
        
        for article in articles:
            silver = cleaner.process_article(article)
            is_valid, _ = cleaner.validate_silver(silver)
            if is_valid:
                cleaned.append(silver)
        
        return {
            "status": "success",
            "input_count": len(articles),
            "output_count": len(cleaned),
            "articles": cleaned,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        logger.error(f"❌ Cleaning failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/filter-language")
async def filter_language_articles(articles: List[Dict], target_languages: List[str] = ['en']):
    """Filter articles by language"""
    try:
        from backend.services.transformations.detect_language import LanguageDetector
        
        detector = LanguageDetector(target_languages)
        kept, rejected = detector.filter_batch(articles)
        
        return {
            "status": "success",
            "kept_count": len(kept),
            "rejected_count": len(rejected),
            "kept_articles": kept,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        logger.error(f"❌ Language filtering failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
