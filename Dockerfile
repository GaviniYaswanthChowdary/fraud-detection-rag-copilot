# Backend image: FastAPI app + all ML/RAG dependencies.
#
# Generated artifacts (trained models, the ChromaDB index, SQLite DB) are
# NOT baked into this image -- they're produced by scripts/bootstrap_all.py
# into /app/data and /app/models, which docker-compose.yml mounts as
# volumes. This keeps the image small and reproducible instead of baking
# in a snapshot that goes stale the moment the code changes.
FROM python:3.10-slim

WORKDIR /app

# build-essential covers any dependency that doesn't ship a manylinux
# wheel for this platform; most of requirements.txt does, but this keeps
# the image resilient to that changing across dependency upgrades.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ backend/
COPY scripts/ scripts/
# Hand-written SOP/policy documents ship with the image (source content);
# generated case documents, models, and the vector index do not (see above).
COPY data/knowledge_base/policies/ data/knowledge_base/policies/

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "backend.app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
