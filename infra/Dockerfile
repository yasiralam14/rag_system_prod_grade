FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY apps ./apps
COPY src ./src
COPY scripts ./scripts

RUN pip install --no-cache-dir -e ".[rag,agent,eval,report]"

EXPOSE 8000 8501
