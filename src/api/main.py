import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis.asyncio import from_url
from redis.exceptions import ConnectionError as RedisConnectionError

from ..core.config import settings
from .routers import auth, chat, documents, health, system, users
from .utils.responses import error_response, success_response


def setup_logging():
    """Configura o sistema de logging da aplicação."""
    
    logging.getLogger("langchain_community.utils.math").setLevel(logging.ERROR)
    logging.getLogger("faiss").setLevel(logging.ERROR)
    logging.getLogger("pydantic").setLevel(logging.ERROR)
    
    if settings.environment == "production":

        class JsonFormatter(logging.Formatter):
            def format(self, record):
                log_record = {
                    "level": record.levelname,
                    "time": self.formatTime(record, self.datefmt),
                    "message": record.getMessage(),
                    "name": record.name,
                }
                if record.exc_info:
                    log_record["exception"] = self.formatException(record.exc_info)
                return json.dumps(log_record)

        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logging.basicConfig(
            level=getattr(logging, settings.log_level), handlers=[handler]
        )
    else:
        logging.basicConfig(level=getattr(logging, settings.log_level))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""
    logging.info("🚀 Iniciando IA-MARKDOWN API...")

    # Configurar LangSmith
    if settings.langsmith_tracing and settings.langsmith_tracing.lower() == "true":
        try:
            import os
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_ENDPOINT"] = settings.langsmith_endpoint or "https://api.smith.langchain.com"
            os.environ["LANGCHAIN_API_KEY"] = settings.langsmith_api_key or ""
            os.environ["LANGCHAIN_PROJECT"] = settings.langsmith_project or "default"
            
            logging.info(f"✅ LangSmith configurado - Projeto: {settings.langsmith_project}")
            logging.info(f"✅ LangSmith endpoint: {settings.langsmith_endpoint}")
        except Exception as e:
            logging.error(f"❌ Erro ao configurar LangSmith: {e}")
    else:
        logging.info("⚠️ LangSmith não configurado")

    try:
        from fastapi_limiter import FastAPILimiter

        redis = from_url(settings.redis_url, encoding="utf-8", decode_responses=True)
        await FastAPILimiter.init(redis)
        logging.info("✅ Redis conectado para rate limiting")
    except RedisConnectionError as e:
        logging.warning(f"⚠️ Redis não disponível: {e}")
        logging.warning("⚠️ Rate limiting desabilitado")

    try:
        from ..ai.pipeline.config_manager import (
            load_configurations as load_pipeline_configs,
        )
        from ..ai.retriever.config_manager import (
            load_configurations as load_retriever_configs,
        )

        load_pipeline_configs()
        load_retriever_configs()
        logging.info("✅ Configurações de IA carregadas")
    except Exception as e:
        logging.error(f"❌ Erro ao carregar configurações de IA: {e}")

    logging.info("✅ IA-MARKDOWN API iniciada com sucesso!")

    yield

    logging.info("🛑 Encerrando IA-MARKDOWN API...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
# IA-MARKDOWN API

API para gerenciamento de recursos de IA (documentos, prompts, contextos, pipelines, retrievers, etc).

## Autenticação

Todos os endpoints protegidos exigem JWT emitido pelo Keycloak.

### Como obter um token:

1. Faça uma requisição POST para:
   ```
   http://<KEYCLOAK_HOST>/realms/<REALM>/protocol/openid-connect/token
   ```

2. Com os campos:
   - `grant_type=password`
   - `client_id=<CLIENT_ID>`
   - `client_secret=<CLIENT_SECRET>` (se necessário)
   - `username=<USUÁRIO>`
   - `password=<SENHA>`

3. Envie o token no header:
   ```
   Authorization: Bearer <token>
   ```

## RBAC

Endpoints sensíveis exigem roles específicos do Keycloak (ex: `admin`).

**Não existe mais login/logout local.**
""",
    contact={
        "name": "Matheus Lobo Camara",
        "email": "matheuscamara@mti.mt.gov.br",
    },
    license_info={
        "name": "MTI - GOV",
        "url": "https://www.mti.mt.gov.br/",
    },
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

setup_logging()

allowed_origins = [
    origin.strip()
    for origin in settings.cors_allowed_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(auth.router, tags=["Authentication"])
app.include_router(users.router, tags=["Users"])
app.include_router(documents.router, tags=["Documents"])
app.include_router(chat.router, tags=["Chat"])
app.include_router(system.router, tags=["System"])


@app.get("/", tags=["Root"], summary="Verificar o status da API")
def read_root():
    """Endpoint raiz que retorna uma mensagem de boas-vindas e o status da API."""
    return success_response(
        data={
            "app_name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
            "docs_url": "/docs" if settings.debug else None,
        },
        message="API online e funcionando!",
    )

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handler para erros de validação de requisição."""
    return error_response(
        message="Erro de validação nos dados enviados.",
        status_code=422,
        error_code="validation_error",
        details=exc.errors(),
    )


@app.exception_handler(Exception)
def generic_exception_handler(request: Request, exc: Exception):
    """Handler para erros genéricos."""
    logging.exception(f"Erro inesperado: {exc}")
    return error_response(
        message="Erro interno inesperado.",
        status_code=500,
        error_code="internal_error",
        details={"exception": str(exc), "path": request.url.path},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower(),
    )
