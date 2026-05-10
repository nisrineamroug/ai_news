"""Ingestion endpoints"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ingest", tags=["ingestion"])

class IngestRequest(BaseModel):
    """Request model for ingestion"""
    articles: List[Dict]
    source_type: str = "mixed"

@router.post("")
async def ingest_articles_api(request: IngestRequest):
    """
    Ingest articles into MinIO Bronze layer.
    
    Args:
        articles: List of article dictionaries
        source_type: Type of articles
    
    Returns:
        Ingestion statistics
    """
    logger.info(f"🔄 Ingestion request: {len(request.articles)} articles")
    
    try:
        from backend.utils.minio_client import MinIOClient
        from backend.services.ingestion import IngestionService
        
        minio_client = MinIOClient()
        ingestion_service = IngestionService(minio_client)
        stats = ingestion_service.ingest_batch(request.articles, request.source_type)
        
        return {
            "status": "success",
            "stats": stats,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        logger.error(f"❌ Ingestion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def get_ingestion_status():
    """Get current ingestion status"""
    try:
        from backend.utils.minio_client import MinIOClient
        from backend.services.ingestion import IngestionService
        
        minio_client = MinIOClient()
        ingestion_service = IngestionService(minio_client)
        status = ingestion_service.get_ingestion_status()
        
        return {
            "status": "success",
            "data": status,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        logger.error(f"❌ Error getting ingestion status: {e}")
        raise HTTPException(status_code=500, detail=str(e))
