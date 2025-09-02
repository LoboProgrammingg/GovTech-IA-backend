# Usar Python 3.12 slim do registry interno
FROM registry-gitlab.mti.mt.gov.br/docker-images/python:3.12-slim

# Declarar ARGs para todas as variáveis de ambiente
ARG APP_NAME
ARG APP_VERSION
ARG ENVIRONMENT
ARG HOST
ARG PORT
ARG RELOAD
ARG ACCESS_TOKEN_SECRET_KEY
ARG REFRESH_TOKEN_SECRET_KEY
ARG SECRET_KEY
ARG ACCESS_TOKEN_EXPIRE_MINUTES
ARG REFRESH_TOKEN_EXPIRE_MINUTES
ARG DATABASE_URL
ARG GEMINI_API_KEY
ARG KEYCLOAK_URL
ARG KEYCLOAK_REALM
ARG KEYCLOAK_CLIENT_ID
ARG KEYCLOAK_CLIENT_SECRET
ARG KEYCLOAK_AUDIENCE
ARG CORS_ALLOWED_ORIGINS
ARG DEBUG
ARG LOG_LEVEL
ARG LOG_FORMAT
ARG SERPER_API_KEY
ARG REFLECTION_ENABLED
ARG REFLECTION_THINKING_STEPS
ARG WEB_SEARCH_ENABLED
ARG WEB_SEARCH_NUM_RESULTS
ARG WEB_SEARCH_PROVIDER
ARG WEB_SEARCH_TIMEOUT
ARG HEALTH_CHECK_ENABLED
ARG LOGGING_LEVEL
ARG CACHE_ENABLED
ARG CACHE_TTL
ARG CACHE_MAX_SIZE

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar Poetry
RUN pip install poetry==1.7.1
RUN poetry config virtualenvs.create false

# Definir diretório de trabalho
WORKDIR /app

# Copiar arquivos de dependências
COPY pyproject.toml poetry.lock ./

# Instalar dependências Python
RUN poetry install --only=main --no-interaction --no-ansi

RUN python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger'); nltk.download('maxent_ne_chunker'); nltk.download('words')"

COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./
COPY config/ai/ ./config/ai/
COPY docs/ ./docs/
COPY scripts/ ./scripts/
#COPY .env ./.env

# Tornar script executável
RUN chmod +x /app/scripts/start.sh

# Criar diretório de logs e usuário
RUN mkdir -p /app/logs && \
    useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser

# Converter ARGs para ENVs (as variáveis ficam disponíveis no runtime)
ENV APP_NAME=${APP_NAME}
ENV APP_VERSION=${APP_VERSION}
ENV ENVIRONMENT=${ENVIRONMENT}
ENV HOST=${HOST}
ENV PORT=${PORT}
ENV RELOAD=${RELOAD}
ENV ACCESS_TOKEN_SECRET_KEY=${ACCESS_TOKEN_SECRET_KEY}
ENV REFRESH_TOKEN_SECRET_KEY=${REFRESH_TOKEN_SECRET_KEY}
ENV SECRET_KEY=${SECRET_KEY}
ENV ACCESS_TOKEN_EXPIRE_MINUTES=${ACCESS_TOKEN_EXPIRE_MINUTES}
ENV REFRESH_TOKEN_EXPIRE_MINUTES=${REFRESH_TOKEN_EXPIRE_MINUTES}
ENV DATABASE_URL=${DATABASE_URL}
ENV GEMINI_API_KEY=${GEMINI_API_KEY}
ENV KEYCLOAK_URL=${KEYCLOAK_URL}
ENV KEYCLOAK_REALM=${KEYCLOAK_REALM}
ENV KEYCLOAK_CLIENT_ID=${KEYCLOAK_CLIENT_ID}
ENV KEYCLOAK_CLIENT_SECRET=${KEYCLOAK_CLIENT_SECRET}
ENV KEYCLOAK_AUDIENCE=${KEYCLOAK_AUDIENCE}
ENV CORS_ALLOWED_ORIGINS=${CORS_ALLOWED_ORIGINS}
ENV DEBUG=${DEBUG}
ENV LOG_LEVEL=${LOG_LEVEL}
ENV LOG_FORMAT=${LOG_FORMAT}
ENV SERPER_API_KEY=${SERPER_API_KEY}
ENV REFLECTION_ENABLED=${REFLECTION_ENABLED}
ENV REFLECTION_THINKING_STEPS=${REFLECTION_THINKING_STEPS}
ENV WEB_SEARCH_ENABLED=${WEB_SEARCH_ENABLED}
ENV WEB_SEARCH_NUM_RESULTS=${WEB_SEARCH_NUM_RESULTS}
ENV WEB_SEARCH_PROVIDER=${WEB_SEARCH_PROVIDER}
ENV WEB_SEARCH_TIMEOUT=${WEB_SEARCH_TIMEOUT}
ENV HEALTH_CHECK_ENABLED=${HEALTH_CHECK_ENABLED}
ENV LOGGING_LEVEL=${LOGGING_LEVEL}
ENV CACHE_ENABLED=${CACHE_ENABLED}
ENV CACHE_TTL=${CACHE_TTL}
ENV CACHE_MAX_SIZE=${CACHE_MAX_SIZE}

# Variáveis de ambiente adicionais do Python
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Expor porta
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health/ || exit 1

# Comando para iniciar com o script
CMD ["/app/scripts/start.sh", "python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]