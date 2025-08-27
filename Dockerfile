FROM registry-gitlab.mti.mt.gov.br/docker-images/python:3.12-slim

RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install poetry==1.7.1
RUN poetry config virtualenvs.create false

WORKDIR /app

COPY pyproject.toml poetry.lock ./

RUN poetry install --only=main --no-interaction --no-ansi

RUN python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger'); nltk.download('maxent_ne_chunker'); nltk.download('words')"

COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./
COPY config/ai/ ./config/ai/
COPY docs/ ./docs/
COPY scripts/ ./scripts/
COPY .env ./.env

RUN chmod +x /app/scripts/start.sh

# Criar diretório de logs e usuário
RUN mkdir -p /app/logs && \
    useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser

ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health/ || exit 1

CMD ["/app/scripts/start.sh", "python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]