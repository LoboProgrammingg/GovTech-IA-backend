FROM registry-gitlab.mti.mt.gov.br/docker-images/python:3.12-slim as deps

RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

RUN pip install --no-cache-dir poetry==1.7.1
RUN poetry config virtualenvs.create false
RUN poetry config installer.max-workers 1

WORKDIR /app

COPY pyproject.toml poetry.lock ./

RUN poetry install --only=main --no-interaction --no-ansi || \
    (sleep 30 && poetry install --only=main --no-interaction --no-ansi)

FROM deps as dev

RUN poetry install --with=dev,test --no-interaction --no-ansi || \
    (sleep 30 && poetry install --with=dev,test --no-interaction --no-ansi)

ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY src/ /app/src/
COPY docs/ /app/docs/
COPY scripts/ /app/scripts/
COPY alembic/ /app/alembic/
COPY alembic.ini /app/alembic.ini
COPY api_config/ /app/api_config/

EXPOSE 8000

RUN sed -i 's/\r$//' /app/scripts/start.sh /app/scripts/setup.sh
RUN chmod +x /app/scripts/start.sh
RUN chmod +x /app/scripts/setup.sh

CMD ["/app/scripts/start.sh", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--workers", "1", "--log-level", "warning", "--timeout-keep-alive", "300"]

FROM registry-gitlab.mti.mt.gov.br/docker-images/python:3.12-slim as production

RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

COPY --from=deps /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin

COPY --chown=appuser:appuser src/ /app/src/
COPY --chown=appuser:appuser docs/ /app/docs/
COPY --chown=appuser:appuser scripts/ /app/scripts/
COPY --chown=appuser:appuser alembic/ /app/alembic/
COPY --chown=appuser:appuser alembic.ini /app/alembic.ini
COPY --chown=appuser:appuser api_config/ /app/api_config/
COPY --chown=appuser:appuser scripts/start.sh /app/start.sh

RUN mkdir -p /app/logs /app/temp && \
    chown -R appuser:appuser /app && \
    sed -i 's/\r$//' /app/start.sh && \
    chmod +x /app/start.sh

USER appuser

ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

CMD ["/app/start.sh", "python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"] 