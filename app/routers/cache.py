"""Cache management and health check routes."""

from fastapi import APIRouter

from app.models import HealthResponse, CacheStatsResponse
from app.cache import get_shared_cache
from app.config import settings

router = APIRouter()
cache = get_shared_cache()

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "cache_size": cache.size(),
        "cache_max_size": settings.cache_size
    }

@router.get("/cache/stats", response_model=CacheStatsResponse)
async def cache_stats():
    """Get cache statistics."""
    utilization = (cache.size() / settings.cache_size * 100) if settings.cache_size > 0 else 0
    return {
        "cache_size": cache.size(),
        "cache_max_size": settings.cache_size,
        "cache_utilization": f"{utilization:.1f}%"
    }