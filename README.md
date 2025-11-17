# Text Classification Service

A FastAPI service for text classification/tonality analysis with caching. Supports both local model inference (using Hugging Face transformers) and Hugging Face Inference API.

## Features

- Text sentiment/tonality classification
- **Local model inference** using transformers library (default, no API required)
- Alternative: Hugging Face Inference API mode (optional)
- In-memory caching with LRU eviction strategy
- Health check and cache statistics endpoints
- Async/await support for better performance

## Setup

### Prerequisites

- Python 3.11+
- pip

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

This will install:
- FastAPI and uvicorn for the web server
- transformers and torch for local model inference
- Other required dependencies

**Note:** The first time you run the service with local mode, it will download the model (typically 500MB-1GB). This happens automatically on first request.

2. Set up environment variables (optional):

The service uses **local model mode by default** (no API key required). To customize:

```bash
# Inference mode: "local" (default) or "api"
export ML_MODE="local"  # Use local transformers model (recommended)

# Model configuration (for both modes)
export ML_MODEL_NAME="cardiffnlp/twitter-roberta-base-sentiment"

# API mode configuration (only used if ML_MODE="api")
export HUGGINGFACE_API_KEY="your-api-key-here"
export ML_API_BASE_URL="https://api-inference.huggingface.co/models"
export ML_API_TIMEOUT="30.0"

# Cache configuration
export CACHE_SIZE="1000"
```

You can also create a `.env` file in the project root:
```bash
# .env file
ML_MODE=local
ML_MODEL_NAME=cardiffnlp/twitter-roberta-base-sentiment
CACHE_SIZE=1000
```

### Inference Modes

#### Local Mode (Default - Recommended)

The service runs models locally using the `transformers` library. **No API key required!**

- **Pros:** No API costs, no rate limits, works offline after initial download
- **Cons:** Requires more disk space (model download ~500MB-1GB), higher memory usage
- Model downloads automatically on first use

To use local mode (default):
```bash
export ML_MODE="local"  # or just don't set it - local is default
```

#### API Mode (Optional)

Use Hugging Face Inference API (requires API key and may have rate limits/costs):

- **Pros:** Lower memory usage, no model download
- **Cons:** Requires API key, may have rate limits, requires internet connection

To use API mode:
```bash
export ML_MODE="api"
export HUGGINGFACE_API_KEY="your-api-key-here"
```

**Getting a Hugging Face API Key** (only needed for API mode):
1. Go to [Hugging Face](https://huggingface.co/)
2. Sign up or log in
3. Go to Settings > Access Tokens
4. Create a new token with "Read" permissions
5. Set it as the `HUGGINGFACE_API_KEY` environment variable

## Running the Service

### Development Mode

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
```

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Using Docker

```bash
docker-compose up
```

## API Endpoints

### Root
- `GET /` - Service information

### Classification
- `POST /api/v1/classify` - Classify text sentiment/tonality
  ```json
  {
    "text": "I love this product!"
  }
  ```

### Health & Cache
- `GET /api/v1/health` - Health check
- `GET /api/v1/cache/stats` - Cache statistics

## API Documentation

Once the service is running, visit:
- Swagger UI: `http://localhost:8002/docs`
- ReDoc: `http://localhost:8002/redoc`

## Troubleshooting

### Local Model Issues

**Model download takes time on first request:**
- First request will download the model (500MB-1GB). This is normal and only happens once.
- Ensure you have sufficient disk space and internet connection.

**Out of memory errors:**
- The model requires ~1-2GB RAM when loaded
- If memory is limited, consider using API mode instead or a smaller model

**Transformers not found:**
- Ensure you installed dependencies: `pip install -r requirements.txt`
- The transformers library should be installed automatically

### API Mode Issues

**Error 410 (Gone):**
- The old Hugging Face API endpoint is deprecated
- Switch to local mode: `export ML_MODE="local"` (recommended)
- Or use a different API endpoint if available

**Error 401/403 (Authentication):**
- Ensure `HUGGINGFACE_API_KEY` is set correctly
- Consider using local mode instead (no API key needed)

### Model Loading (503)

**API mode:** Some models need to "wake up" on first request:
- Wait a few seconds and try again
- The model will remain loaded for subsequent requests

**Local mode:** Model loads on first request:
- First request may take 10-30 seconds while model downloads and loads
- Subsequent requests are fast (model stays in memory)

## Testing

Run the test suite:
```bash
pytest
```

