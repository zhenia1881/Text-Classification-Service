"""
FastAPI service for text classification/tonality analysis with caching.
Uses Hugging Face Inference API for sentiment analysis.
"""

import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import classification, cache
from app.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Text Classification Service",
    description="A service for text classification/tonality analysis with caching",
    version="1.0.0"
)

# Подключение роутеров
app.include_router(classification.router, prefix="/api/v1", tags=["classification"])
app.include_router(cache.router, prefix="/api/v1", tags=["cache"])

@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Text Classification Service",
        "version": "1.0.0",
        "endpoints": {
            "POST /api/v1/classify": "Classify text sentiment/tonality",
            "GET /api/v1/health": "Health check",
            "GET /api/v1/cache/stats": "Cache statistics"
        }
    }

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": "An unexpected error occurred. Please try again later."
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)