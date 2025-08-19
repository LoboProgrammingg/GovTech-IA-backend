# Usar Python 3.12 slim do registry interno
FROM registry-gitlab.mti.mt.gov.br/docker-images/python:3.12-slim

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

# Copiar código da aplicação
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./
COPY api_config/ ./api_config/
COPY docs/ ./docs/
COPY scripts/ ./scripts/
COPY .env ./.env

# Tornar script executável
RUN chmod +x /app/scripts/start.sh

# Criar usuário não-root
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Variáveis de ambiente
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