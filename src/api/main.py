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
from .routers import auth, chat, documents, health, system, tools, users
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
    print("🚀 Iniciando IA-MARKDOWN API...")

    if hasattr(settings, "redis_url") and settings.redis_url:
        try:
            redis_client = from_url(settings.redis_url)
            await redis_client.ping()
            print("✅ Conexão com Redis estabelecida.")
        except RedisConnectionError:
            print("⚠️ Não foi possível conectar com Redis.")

    print("✅ IA-MARKDOWN API iniciada com sucesso!")

    yield

    print("🛑 Encerrando IA-MARKDOWN API...")


def create_app() -> FastAPI:
    """Cria e configura a aplicação FastAPI."""

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="""
# IA-MARKDOWN API

API para gerenciamento de recursos de IA (documentos, prompts, contextos, pipelines, retrievers, etc).

## Funcionalidades

### Busca na Web

A API agora suporta busca na web para enriquecer as respostas da IA com informações atualizadas. Esta funcionalidade é **opcional** e pode ser habilitada via parâmetro.

#### Como Usar

1. **Habilitar busca na web**:
   ```json
   {
     "pergunta": "Quais são as últimas notícias sobre LGPD?",
     "session_id": "abc123",
     "use_web_search": true
   }
   ```

2. **Busca normal** (sem web):
   ```json
   {
     "pergunta": "Quais são os riscos da UGGOV?",
     "session_id": "abc123",
     "use_web_search": false
   }
   ```

#### Configuração

1. **Serper API** (Recomendado):
   - Obtenha uma API key em [serper.dev](https://serper.dev)
   - Configure a variável de ambiente: `SERPER_API_KEY=your-key`

2. **DuckDuckGo** (Fallback gratuito):
   - Funciona sem API key
   - Usado automaticamente se Serper não estiver configurado

#### Palavras-chave que ativam busca na web

#### Endpoints Disponíveis

- `POST /chat/multi` - Chat com todos os vectorstores
- `POST /chat/single/{vectorstore_name}` - Chat com vectorstore específico
- `POST /chat/test` - Teste sem autenticação

#### Resposta

```json
{
  "resposta": "Resposta da IA...",
  "session_id": "abc123",
  "web_search_used": true
}
```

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

Endpoints sensíveis exigem roles específicas do Keycloak (ex: `admin`).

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
    app.include_router(tools.router, tags=["Tools"])

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        """Handler para erros de validação de requisição."""
        return JSONResponse(
            status_code=422,
            content=error_response(
                message="Erro de validação dos dados",
                errors=exc.errors(),
            ),
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handler para exceções gerais."""
        return JSONResponse(
            status_code=500,
            content=error_response(
                message="Erro interno do servidor",
                detail=str(exc),
            ),
        )

    return app


app = create_app()
