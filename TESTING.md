# Testing Guide - Text Classification Service

## Step 1: Install Dependencies

```bash
cd /Users/administrator/Desktop/text_classification
pip install -r requirements.txt
```

**Note:** This may take 5-10 minutes as it installs PyTorch and transformers libraries.

## Step 2: Verify Configuration

Check that the configuration loads correctly:

```bash
python3 -c "from app.config import settings; print(f'Mode: {settings.ml_mode}'); print(f'Model: {settings.ml_model_name}')"
```

Expected output:
```
Mode: local
Model: cardiffnlp/twitter-roberta-base-sentiment
```

## Step 3: Start the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
```

**Expected output:**
```
INFO:     Will watch for changes in these directories: ['/Users/administrator/Desktop/text_classification']
INFO:     Uvicorn running on http://0.0.0.0:8002 (Press CTRL+C to quit)
INFO:     Started reloader process [...]
INFO:     Started server process [...]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Keep this terminal window open** - the server needs to stay running.

## Step 4: Test Endpoints

Open a **new terminal window** and run these commands:

### 4.1: Test Root Endpoint (GET)

```bash
curl http://localhost:8002/
```

**Expected response:**
```json
{
  "service": "Text Classification Service",
  "version": "1.0.0",
  "endpoints": {
    "POST /api/v1/classify": "Classify text sentiment/tonality",
    "GET /api/v1/health": "Health check",
    "GET /api/v1/cache/stats": "Cache statistics"
  }
}
```

### 4.2: Test Health Check (GET)

```bash
curl http://localhost:8002/api/v1/health
```

**Expected response:**
```json
{
  "status": "healthy",
  "cache_size": 0,
  "cache_max_size": 1000
}
```

### 4.3: Test Cache Statistics (GET)

```bash
curl http://localhost:8002/api/v1/cache/stats
```

**Expected response:**
```json
{
  "cache_size": 0,
  "cache_max_size": 1000,
  "cache_utilization": "0.0%"
}
```

### 4.4: Test Text Classification (POST) - First Request

**⚠️ IMPORTANT: First request will take 1-2 minutes** as it downloads the model (~500MB-1GB).

```bash
curl -X POST http://localhost:8002/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this product!"}'
```

**Expected response (after model loads):**
```json
{
  "text": "I love this product!",
  "labels": [
    {
      "label": "POSITIVE",
      "score": 0.999
    },
    {
      "label": "NEUTRAL",
      "score": 0.001
    },
    {
      "label": "NEGATIVE",
      "score": 0.000
    }
  ],
  "cached": false,
  "processing_time_ms": 123.45
}
```

### 4.5: Test Text Classification - Second Request (Cached)

```bash
curl -X POST http://localhost:8002/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this product!"}'
```

**Expected response:**
- `"cached": true` (should be true since it's the same text)
- Faster `processing_time_ms` (from cache)

### 4.6: Test Different Text

```bash
curl -X POST http://localhost:8002/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "This is terrible and I hate it!"}'
```

**Expected response:**
- Different sentiment labels
- `"cached": false` (new text, not in cache yet)

### 4.7: Test Cache Statistics After Requests

```bash
curl http://localhost:8002/api/v1/cache/stats
```

**Expected response:**
```json
{
  "cache_size": 2,
  "cache_max_size": 1000,
  "cache_utilization": "0.2%"
}
```

## Step 5: Test Multiple Texts

Test various sentiment examples:

```bash
# Positive sentiment
curl -X POST http://localhost:8002/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "Amazing service, highly recommended!"}'

# Negative sentiment
curl -X POST http://localhost:8002/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "Very disappointed with the quality."}'

# Neutral sentiment
curl -X POST http://localhost:8002/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "The package arrived on time."}'
```

## Step 6: Pretty Print JSON Responses (Optional)

For better readability, use `python3 -m json.tool`:

```bash
curl -X POST http://localhost:8002/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this product!"}' | python3 -m json.tool
```

## Step 7: Interactive API Documentation

Open in your browser:

- **Swagger UI:** http://localhost:8002/docs
- **ReDoc:** http://localhost:8002/redoc

You can test all endpoints directly in the browser using the interactive interface.

## Troubleshooting Commands

### Check if server is running:

```bash
curl http://localhost:8002/
```

If you get "Connection refused", the server is not running.

### Check server logs:

Look at the terminal where you started uvicorn. You should see:
- `INFO: Loading local model: cardiffnlp/twitter-roberta-base-sentiment`
- `INFO: Local model cardiffnlp/twitter-roberta-base-sentiment loaded successfully`

### Verify Python imports work:

```bash
python3 -c "from app.main import app; print('✓ App loads correctly')"
```

### Check if transformers is installed:

```bash
python3 -c "import transformers; print(f'Transformers version: {transformers.__version__}')"
```

## Quick Test Script

Save this as `test_endpoints.sh` and run `chmod +x test_endpoints.sh && ./test_endpoints.sh`:

```bash
#!/bin/bash

BASE_URL="http://localhost:8002"

echo "Testing root endpoint..."
curl -s $BASE_URL/ | python3 -m json.tool

echo -e "\n\nTesting health endpoint..."
curl -s $BASE_URL/api/v1/health | python3 -m json.tool

echo -e "\n\nTesting cache stats..."
curl -s $BASE_URL/api/v1/cache/stats | python3 -m json.tool

echo -e "\n\nTesting classification (first request - may take 1-2 minutes)..."
curl -s -X POST $BASE_URL/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this product!"}' | python3 -m json.tool

echo -e "\n\nTesting classification (cached - should be fast)..."
curl -s -X POST $BASE_URL/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this product!"}' | python3 -m json.tool

echo -e "\n\nTesting cache stats after requests..."
curl -s $BASE_URL/api/v1/cache/stats | python3 -m json.tool
```

