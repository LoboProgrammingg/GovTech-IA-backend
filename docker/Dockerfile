FROM python:3.12-slim as deps


# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
   gcc \
   g++ \
   && rm -rf /var/lib/apt/lists/*


# Instalar Poetry
RUN pip install --no-cache-dir poetry==1.7.1


# Configurar Poetry para não criar ambiente virtual
RUN poetry config virtualenvs.create false


# Definir diretório de trabalho
WORKDIR /app


# Copiar arquivos de configuração do Poetry
COPY pyproject.toml poetry.lock ./


# Instalar dependências de produção
RUN poetry install --only=main --no-interaction --no-ansi


# -----------------------------------------------------------------------------
# STAGE 2: DESENVOLVIMENTO (opcional)
# -----------------------------------------------------------------------------
FROM deps as dev


# Instalar dependências de desenvolvimento
RUN poetry install --with=dev,test --no-interaction --no-ansi


# Instalar curl para debug e healthcheck
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*


# Variáveis de ambiente para desenvolvimento
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1


# Copiar código da aplicação
COPY src/ /app/src/
COPY docs/ /app/docs/
COPY configs/ /app/configs/


# -----------------------------------------------------------------------------
# STAGE 3: PRODUÇÃO
# -----------------------------------------------------------------------------
FROM python:3.12-slim as production


# Instalar dependências mínimas do sistema
RUN apt-get update && apt-get install -y \
   curl \
   && rm -rf /var/lib/apt/lists/* \
   && apt-get clean


# Criar usuário não-root para segurança
RUN groupadd -r appuser && useradd -r -g appuser appuser


# Definir diretório de trabalho
WORKDIR /app


# Copiar dependências do stage deps
COPY --from=deps /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin


# Copiar código da aplicação
COPY --chown=appuser:appuser src/ /app/src/
COPY --chown=appuser:appuser docs/ /app/docs/
COPY --chown=appuser:appuser configs/ /app/configs/


# Criar diretórios necessários
RUN mkdir -p /app/logs /app/temp && \
   chown -R appuser:appuser /app


# Mudar para usuário não-root
USER appuser


# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
   CMD curl -f http://localhost:8000/health/ || exit 1


# Expor porta
EXPOSE 8000


# Variáveis de ambiente
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1


# Comando de inicialização
CMD ["python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
