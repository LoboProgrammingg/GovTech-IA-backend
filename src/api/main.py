from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from sqlalchemy import text

from .database import get_db_session
from .logging_config import get_main_logger
from .routers import auth, chat, configs, documents, health, system, tools

logger = get_main_logger()

security = HTTPBearer(auto_error=False)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Context manager para gerenciar o ciclo de vida da aplicação."""
    logger.info("🚀 Iniciando aplicação IA-MARKDOWN API...")

    try:
        async with get_db_session() as session:
            await session.execute(text("SELECT 1"))
        logger.info("✅ Conexão com banco de dados estabelecida")
    except Exception as e:
        logger.error(f"❌ Erro ao conectar com banco de dados: {e}")

    yield

    logger.info("🛑 Encerrando aplicação IA-MARKDOWN API...")


def create_app() -> FastAPI:
    """Cria e configura a aplicação FastAPI."""

    app = FastAPI(
        title="IA-MARKDOWN API",
        description="""
        API para o sistema IA-MARKDOWN com autenticação JWT via Keycloak.
        
        ## Autenticação
        
        1. Use `POST /api/v1/auth/token` para obter um token JWT
        2. Use `POST /api/v1/auth/validate` para validar o token e conceder acesso
        3. Clique no botão "Authorize" no canto superior direito
        4. Digite: `Bearer SEU_TOKEN_AQUI`
        5. Clique em "Authorize"
        6. Agora você pode acessar todos os endpoints protegidos
        
        ## Exemplo de Token Request
        ```json
        {
          "username": "admin.mti",
          "password": "admin123"
        }
        ```
        """,
        version="1.0.0",
        contact={"name": "Equipe IA-MARKDOWN", "email": "admin.mti@mti.mt.gov.br"},
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(chat.router, prefix="/api/v1")
    app.include_router(documents.router, prefix="/api/v1")
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(system.router, prefix="/api/v1")
    app.include_router(tools.router, prefix="/api/v1")
    app.include_router(configs.router, prefix="/api/v1")

    logger.info("✅ Todos os routers registrados com sucesso")

    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema

        from fastapi.openapi.utils import get_openapi

        openapi_schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )

        openapi_schema["components"]["securitySchemes"] = {
            "BearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT",
                "description": "Digite: Bearer SEU_TOKEN_AQUI",
            }
        }

        for path in openapi_schema["paths"]:
            if not path.startswith("/api/v1/auth") and not path.startswith(
                "/api/v1/health"
            ):
                for method in openapi_schema["paths"][path]:
                    if method.lower() in ["get", "post", "put", "delete", "patch"]:
                        if "security" not in openapi_schema["paths"][path][method]:
                            openapi_schema["paths"][path][method]["security"] = [
                                {"BearerAuth": []}
                            ]

        app.openapi_schema = openapi_schema
        return app.openapi_schema

    app.openapi = custom_openapi

    @app.get("/api/v1/test-auth", tags=["Test"])
    async def test_auth(request: Request):
        """Endpoint de teste para verificar se a autenticação está funcionando."""
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return {
                "status": "error",
                "message": "Header Authorization não encontrado",
                "headers_received": dict(request.headers),
            }

        if not auth_header.startswith("Bearer "):
            return {
                "status": "error",
                "message": "Formato inválido. Use: Bearer SEU_TOKEN",
                "auth_header": auth_header,
            }

        token = auth_header.split()[1]

        from .routers.auth import get_user_info_from_token, is_token_valid

        if not is_token_valid(token):
            return {
                "status": "error",
                "message": "Token inválido ou não validado. Use POST /api/v1/auth/validate primeiro.",
                "token_preview": token[:20] + "...",
            }

        user_info = get_user_info_from_token(token)
        return {
            "status": "success",
            "message": "Autenticação funcionando!",
            "user": user_info,
            "token_preview": token[:20] + "...",
        }

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        """Handler para erros de validação de requisição."""
        logger.error(f"❌ Erro de validação: {exc}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": "Erro de validação dos dados", "errors": exc.errors()},
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handler para exceções gerais."""
        logger.error(f"❌ Erro não tratado: {exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Erro interno do servidor", "message": str(exc)},
        )

    return app


app = create_app()
logger.info("🚀 Aplicação IA-MARKDOWN API pronta para uso!")
