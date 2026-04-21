FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/services/api

WORKDIR /app/services/api

RUN pip install --no-cache-dir \
    "alembic>=1.18,<1.19" \
    "fastapi>=0.135,<0.136" \
    "python-multipart>=0.0.20,<0.1" \
    "psycopg[binary]>=3.2,<3.3" \
    "sqlalchemy>=2.0.49,<2.1" \
    "uvicorn>=0.38,<0.39" \
    "llama-index-core>=0.14,<0.15" \
    "llama-index-vector-stores-postgres>=0.8,<0.9" \
    "llama-index-embeddings-ollama>=0.9,<1.0" \
    "llama-index-embeddings-openai>=0.6,<0.7" \
    "pgvector>=0.4,<0.5"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
