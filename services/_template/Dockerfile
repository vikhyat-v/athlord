# Reference service image. Copied and specialized per service by the scaffolder.
FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Dependency install layer (leverage build cache).
COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install .

# Application source.
COPY src ./src
RUN pip install --no-deps .

EXPOSE 8000
CMD ["uvicorn", "service_template.main:app", "--host", "0.0.0.0", "--port", "8000"]
