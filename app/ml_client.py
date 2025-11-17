"""ML API client for text classification."""

import logging
import time
from typing import List, Dict, Optional

import httpx
from fastapi import HTTPException

from app.config import settings

logger = logging.getLogger(__name__)


class MLClient:
    """Client for text classification using either local model or Hugging Face Inference API."""

    def __init__(self):
        self.mode = settings.ml_mode.lower()
        self.model_name = settings.ml_model_name
        self.api_url = settings.ml_api_url
        self.api_key = settings.ml_api_key
        self.timeout = settings.ml_api_timeout
        
        # Local model components (lazy loaded)
        self._local_model = None
        self._local_tokenizer = None
        self._local_pipeline = None

    def _load_local_model(self):
        """Load the local model and tokenizer."""
        if self._local_pipeline is not None:
            return  # Already loaded
        
        try:
            from transformers import pipeline
            
            logger.info(f"Loading local model: {self.model_name}")
            self._local_pipeline = pipeline(
                "text-classification",
                model=self.model_name,
                return_all_scores=True
            )
            logger.info(f"Local model {self.model_name} loaded successfully")
        except ImportError:
            raise HTTPException(
                status_code=500,
                detail=(
                    "Transformers library not installed. "
                    "Install it with: pip install transformers torch"
                )
            )
        except Exception as e:
            logger.error(f"Failed to load local model: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to load local model {self.model_name}: {str(e)}"
            )

    def _classify_local(self, text: str) -> List[Dict]:
        """Classify text using local model."""
        if self._local_pipeline is None:
            self._load_local_model()
        
        try:
            # Run inference
            results = self._local_pipeline(text)
            
            # Convert to API-like format: [{"label": "...", "score": 0.xxx}]
            if isinstance(results, list) and len(results) > 0:
                # Pipeline returns list of lists when return_all_scores=True
                if isinstance(results[0], list):
                    return results[0]  # Take first item's scores
                elif isinstance(results[0], dict):
                    # Single result format, wrap if needed
                    if "label" in results[0]:
                        return results
                    else:
                        # Multiple scores format
                        return results if isinstance(results, list) else [results]
            
            return results if isinstance(results, list) else [results]
        except Exception as e:
            logger.error(f"Local model inference failed: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Local model inference failed: {str(e)}"
            )

    async def _classify_api(self, text: str) -> List[Dict]:
        """
        Call the ML API for text classification.

        Args:
            text: Text to classify

        Returns:
            List of classification results with labels and scores

        Raises:
            httpx.HTTPError: If the API request fails
        """
        logger.info(f"Calling ML API for text: {text[:50]}...")

        headers = {
            "Content-Type": "application/json",
        }
        # Add API key if provided
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "inputs": text
        }

        start_time = time.time()

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.api_url,
                    json=payload,
                    headers=headers
                )
                elapsed_time = time.time() - start_time
                logger.info(f"ML API response received in {elapsed_time:.2f}s, status: {response.status_code}")

                # Check for errors before raising status
                result = response.json()
                
                # Handle deprecation errors and other API errors
                if isinstance(result, dict) and "error" in result:
                    error_msg = result.get("error", "Unknown error")
                    logger.error(f"ML API error: {error_msg}")
                    
                    # Check for deprecation message
                    if "no longer supported" in error_msg.lower() or "use https://router" in error_msg.lower():
                        raise HTTPException(
                            status_code=503,
                            detail=(
                                "The Hugging Face Inference API endpoint has been deprecated. "
                                "The router endpoint (https://router.huggingface.co/hf-inference/models) "
                                "requires special permissions that your API token doesn't have. "
                                "Options: 1) Upgrade your Hugging Face account to get Inference Provider access, "
                                "2) Use Hugging Face Inference Endpoints (requires paid account), "
                                "3) Run the model locally using transformers library, or "
                                "4) Use a different text classification API service."
                            )
                        )
                    # Check for permission errors
                    elif "permissions" in error_msg.lower() or "insufficient" in error_msg.lower():
                        raise HTTPException(
                            status_code=403,
                            detail=(
                                "Insufficient API permissions. The router endpoint requires special permissions. "
                                "Options: 1) Use the old endpoint by setting ML_API_BASE_URL=https://api-inference.huggingface.co/models "
                                "(may still be deprecated), 2) Upgrade your Hugging Face token permissions, "
                                "or 3) Run the model locally using transformers library."
                            )
                        )
                    else:
                        raise HTTPException(
                            status_code=503,
                            detail=f"ML API error: {error_msg}"
                        )
                
                response.raise_for_status()

                # Handle different response formats from Hugging Face API
                if isinstance(result, list):
                    return result
                else:
                    # If it's a single dict, wrap it in a list
                    return [result] if isinstance(result, dict) else result

        except httpx.TimeoutException:
            elapsed_time = time.time() - start_time
            logger.error(f"ML API timeout after {elapsed_time:.2f}s")
            raise HTTPException(
                status_code=504,
                detail="ML API request timed out. Please try again later."
            )
        except httpx.HTTPStatusError as e:
            elapsed_time = time.time() - start_time
            status_code = e.response.status_code
            response_text = e.response.text
            
            logger.error(f"ML API HTTP error: {status_code} - {response_text}")
            
            # Handle specific error codes with helpful messages
            if status_code == 410:
                error_msg = (
                    "The Hugging Face API endpoint is no longer available (410 Gone). "
                    "Please configure HUGGINGFACE_API_KEY environment variable or update ML_API_URL. "
                    "The old endpoint may require authentication."
                )
            elif status_code == 401 or status_code == 403:
                error_msg = (
                    "Authentication failed. Please provide a valid HUGGINGFACE_API_KEY "
                    "environment variable."
                )
            elif status_code == 503:
                # Model might be loading
                try:
                    error_data = e.response.json()
                    if isinstance(error_data, dict) and "error" in error_data:
                        error_msg = f"Model is loading: {error_data['error']}. Please try again in a moment."
                    else:
                        error_msg = "ML API service is temporarily unavailable. Please try again later."
                except:
                    error_msg = "ML API service is temporarily unavailable. Please try again later."
            else:
                error_msg = f"ML API returned an error: {status_code}"
            
            raise HTTPException(
                status_code=502 if status_code != 503 else 503,
                detail=error_msg
            )
        except httpx.RequestError as e:
            elapsed_time = time.time() - start_time
            logger.error(f"ML API request error: {str(e)}")
            raise HTTPException(
                status_code=502,
                detail="Failed to connect to ML API. Please try again later."
            )

    async def classify_text(self, text: str) -> List[Dict]:
        """
        Classify text using either local model or Hugging Face Inference API.
        
        Args:
            text: Text to classify
            
        Returns:
            List of classification results with labels and scores
        """
        start_time = time.time()
        
        if self.mode == "local":
            logger.info(f"Using local model for text: {text[:50]}...")
            try:
                # Local model runs synchronously but we wrap in async
                results = self._classify_local(text)
                elapsed_time = time.time() - start_time
                logger.info(f"Local model inference completed in {elapsed_time:.2f}s")
                return results
            except HTTPException:
                # Re-raise HTTP exceptions
                raise
            except Exception as e:
                logger.error(f"Local model error: {str(e)}", exc_info=True)
                raise HTTPException(
                    status_code=500,
                    detail=f"Local model inference failed: {str(e)}"
                )
        else:
            # Use API mode
            logger.info(f"Using API mode for text: {text[:50]}...")
            return await self._classify_api(text)