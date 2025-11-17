# Docker Guide

## Docker Image Built Successfully! ✅

The Docker image `text-classification-service` has been built and is ready to use.

## Running with Docker

### Option 1: Using Docker Compose (Recommended)

```bash
# Start the service
docker-compose up --build

# Or using Makefile
make docker-compose-up

# Stop the service
docker-compose down

# View logs
docker-compose logs -f
```

The service will be available at: http://localhost:8000

### Option 2: Using Docker Directly

```bash
# Run the container
docker run -p 8000:8000 text-classification-service

# Or with custom environment variables
docker run -p 8000:8000 \
  -e ML_MODE=local \
  -e ML_MODEL_NAME=cardiffnlp/twitter-roberta-base-sentiment \
  -e CACHE_SIZE=1000 \
  text-classification-service

# Or using Makefile
make docker-run
```

### Option 3: Interactive Mode (for debugging)

```bash
docker run -it --rm -p 8000:8000 text-classification-service /bin/bash
```

## Testing the Docker Container

Once the container is running, test it from another terminal:

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Root endpoint
curl http://localhost:8000/

# Text classification (first request will download model - may take 1-2 minutes)
curl -X POST http://localhost:8000/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this product!"}'
```

## Docker Volume for Model Cache

The `docker-compose.yml` includes a volume to persist the model cache. This means:
- Models won't re-download on container restart
- The cache persists even after stopping the container
- More efficient container restarts

## Environment Variables

You can override environment variables in `docker-compose.yml` or when running:

```bash
# API mode (requires HUGGINGFACE_API_KEY)
docker run -p 8000:8000 \
  -e ML_MODE=api \
  -e HUGGINGFACE_API_KEY=your-token-here \
  text-classification-service

# Local mode with different model
docker run -p 8000:8000 \
  -e ML_MODE=local \
  -e ML_MODEL_NAME=distilbert-base-uncased-finetuned-sst-2-english \
  text-classification-service
```

## Container Management

```bash
# List running containers
docker ps

# Stop a container
docker stop <container-id>

# View container logs
docker logs <container-id>

# View logs in real-time
docker logs -f <container-id>

# Remove container
docker rm <container-id>

# Remove image
docker rmi text-classification-service
```

## Docker Image Size

The image includes:
- Python 3.11 slim base (~50MB)
- PyTorch and dependencies (~500MB+)
- Transformers library (~100MB)
- Application code (~1MB)

**Total size:** ~650MB-1GB (depending on architecture)

## Notes

1. **First Request:** The first classification request will download the model (~500MB-1GB), which may take 1-2 minutes.

2. **Memory Requirements:** The container needs at least 2GB RAM when running with local model mode.

3. **Model Cache:** Models are cached in `/root/.cache/huggingface` inside the container. The docker-compose setup uses a named volume to persist this cache.

4. **Port:** Default port is 8000. Change it in `docker-compose.yml` or use `-p` flag with docker run.

## Troubleshooting

### Container won't start
```bash
docker logs <container-id>
```

### Out of memory
- Increase Docker memory limits in Docker Desktop settings
- Consider using API mode instead of local mode

### Port already in use
```bash
# Use a different port
docker run -p 8001:8000 text-classification-service
```

### Rebuild after code changes
```bash
docker-compose up --build
```

