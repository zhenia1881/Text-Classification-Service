"""Pydantic models for request/response schemas."""

from pydantic import BaseModel, Field
from typing import List

class TextRequest(BaseModel):
    """Request model for text classification."""
    text: str = Field(..., min_length=1, description="Text to analyze")

class ClassificationLabel(BaseModel):
    """Model for a single classification label."""
    label: str = Field(..., description="Classification label")
    score: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")

class ClassificationResponse(BaseModel):
    """Response model for text classification."""
    text: str = Field(..., description="Input text")
    labels: List[ClassificationLabel] = Field(..., description="Classification results")
    cached: bool = Field(..., description="Whether the result was retrieved from cache")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")

class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    cache_size: int
    cache_max_size: int

class CacheStatsResponse(BaseModel):
    """Cache statistics response model."""
    cache_size: int
    cache_max_size: int
    cache_utilization: str