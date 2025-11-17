FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for PyTorch and transformers
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better Docker layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Create directory for model cache (transforms will download models here)
RUN mkdir -p /root/.cache/huggingface

EXPOSE 8000

# Use environment variables for configuration
# Default to local mode (no API key needed)
ENV ML_MODE=local
ENV ML_MODEL_NAME=cardiffnlp/twitter-roberta-base-sentiment
ENV CACHE_SIZE=1000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]