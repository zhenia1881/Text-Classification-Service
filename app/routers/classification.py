"""Classification routes for text sentiment analysis."""

import time
import logging
from fastapi import APIRouter, HTTPException

from app.models import TextRequest, ClassificationResponse, ClassificationLabel
from app.ml_client import MLClient
from app.cache import get_shared_cache
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Инициализация зависимостей
ml_client = MLClient()
cache = get_shared_cache()


def _process_ml_response(api_response: list) -> list:
    """
    Process ML API response into a unified format.

    Args:
        api_response: Raw response from ML API

    Returns:
        List of classification labels sorted by score (descending)
    """
    labels = []

    for item in api_response:
        if isinstance(item, dict):
            # Handle different response formats
            label = item.get("label", item.get("label_name", "unknown"))
            score = item.get("score", item.get("confidence", 0.0))

            # Normalize label names (remove prefixes like "LABEL_0", "POSITIVE", etc.)
            if label.startswith("LABEL_"):
                # Try to extract meaningful label from the response
                label = item.get("label_name", label)

            labels.append({
                "label": label,
                "score": float(score)
            })

    # Sort by score descending
    labels.sort(key=lambda x: x["score"], reverse=True)

    return labels


@router.post("/classify", response_model=ClassificationResponse)
async def classify_text(request: TextRequest):
    """
    Classify text sentiment/tonality.

    Args:
        request: TextRequest containing the text to classify

    Returns:
        ClassificationResponse with labels, scores, and metadata
    """
    start_time = time.time()
    text = request.text.strip()
    cached_result = None
    from_cache = False

    # Check cache first
    cached_result = cache.get(text)

    if cached_result:
        from_cache = True
        api_response = cached_result
        logger.info("Using cached result")
    else:
        # Call ML API
        try:
            api_response = await ml_client.classify_text(text)
            # Store in cache
            cache.set(text, api_response)
        except HTTPException:
            # Re-raise HTTP exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="An unexpected error occurred while processing your request."
            )

    # Process response
    processed_labels = _process_ml_response(api_response)
    labels = [ClassificationLabel(label=item["label"], score=item["score"]) for item in processed_labels]

    processing_time = (time.time() - start_time) * 1000  # Convert to milliseconds

    response = ClassificationResponse(
        text=text,
        labels=labels,
        cached=from_cache,
        processing_time_ms=round(processing_time, 2)
    )

    logger.info(
        f"Classification completed - cached: {from_cache}, "
        f"time: {processing_time:.2f}ms, labels: {len(labels)}"
    )

    return response