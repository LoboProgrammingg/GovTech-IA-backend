from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from sqlalchemy import text
from fastapi.openapi.utils import get_openapi


from ..core.config import settings
from .database import get_db_session
from .logging_config import get_main_logger
from .routers import (
    chat,
    configs,
    documents,
    health,
    pipeline_configs,
    prompts,
    simple_auth,
    system,
    tools,
)

logger = get_main_logger()


security = HTTPBearer(auto_error=False)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Iniciando aplicação IA-MARKDOWN API...")

    try:
        async with get_db_session() as session:
            await session.execute(text("SELECT 1"))
        logger.info("✅ Conexão com banco de dados estabelecida")

        try:
            from src.ai.pipeline.config_manager import initialize_configs

            await initialize_configs()
            logger.info("✅ Configurações do pipeline inicializadas automaticamente")
        except Exception as e:
            logger.warning(f"⚠️ Erro ao inicializar configurações do pipeline: {e}")

    except Exception as e:
        logger.error(f"❌ Erro ao conectar com banco de dados: {e}")

    yield

    logger.info("🛑 Encerrando aplicação IA-MARKDOWN API...")


def create_app() -> FastAPI:
    app = FastAPI(
        title=getattr(settings, "app_title", "IA-MARKDOWN API"),
        description=getattr(
            settings,
            "app_description",
            "API para o sistema IA-MARKDOWN com autenticação JWT simples.",
        ),
        version=getattr(settings, "app_version", "1.0.0"),
        contact={
            "name": getattr(settings, "app_contact_name", "Equipe IA-MARKDOWN"),
            "email": getattr(settings, "app_contact_email", "admin.mti@mti.mt.gov.br"),
        },
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # =================== INÍCIO DA ALTERAÇÃO PARA TESTE DE CORS ===================
    # A lógica original que lia das variáveis de ambiente foi removida para este teste.
    # Estamos definindo a lista de origens permitidas diretamente aqui.
    
    logger.info("⚠️ USANDO CONFIGURAÇÃO DE CORS HARD CODED PARA TESTE ⚠️")
    
    cors_origins_hardcoded = [
        "https://govtech-ia.mti.mt.gov.br",
        "https://govtech-ia-hmg.apps.mti-ocp.infovia-mt",
        # Se precisar testar de sua máquina local, descomente e ajuste a linha abaixo:
        # "http://localhost:5173", 
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins_hardcoded,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    logger.info(f"✅ CORS configurado para permitir as seguintes origens: {cors_origins_hardcoded}")
    # ==================== FIM DA ALTERAÇÃO PARA TESTE DE CORS ====================

    app.include_router(simple_auth.router, prefix="/api/v1")
    app.include_router(chat.router, prefix="/api/v1")
    app.include_router(documents.router, prefix="/api/v1")
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(system.router, prefix="/api/v1")
    app.include_router(tools.router, prefix="/api/v1")
    app.include_router(configs.router, prefix="/api/v1")
    app.include_router(pipeline_configs.router, prefix="/api/v1")
    app.include_router(prompts.router, prefix="/api/v1")

    logger.info("✅ Todos os routers registrados com sucesso")

    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema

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
            if not path.startswith("/api/v1/auth"):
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

        from ..core.simple_auth import verify_jwt_token as verify_simple_jwt
        from .routers.auth import validate_keycloak_token

        jwt_payload = verify_simple_jwt(token)
        if jwt_payload:
            logger.info(
                f"✅ Token JWT interno válido para usuário: {jwt_payload.get('username')}"
            )
            return {
                "status": "success",
                "message": "Autenticação JWT interna funcionando!",
                "token_type": "JWT interno",
                "user": jwt_payload,
                "token_preview": token[:20] + "...",
            }

        try:
            keycloak_user_info = await validate_keycloak_token(token)
            if keycloak_user_info:
                logger.info(
                    f"✅ Token do Keycloak válido para usuário: {keycloak_user_info.get('preferred_username')}"
                )
                return {
                    "status": "success",
                    "message": "Autenticação Keycloak funcionando!",
                    "token_type": "Keycloak",
                    "user": keycloak_user_info,
                    "token_preview": token[:20] + "...",
                }
        except Exception as e:
            logger.error(f"❌ Erro ao validar token do Keycloak: {e}")

        logger.error("❌ Token inválido (nem JWT nem Keycloak)")
        return {
            "status": "error",
            "message": "Token inválido (nem JWT interno nem Keycloak)",
            "token_preview": token[:20] + "...",
        }

    @app.get("/api/v1/test-keycloak", tags=["Test"])
    async def test_keycloak_auth(request: Request):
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

        from .routers.auth import validate_keycloak_token

        try:
            keycloak_user_info = await validate_keycloak_token(token)
            if keycloak_user_info:
                logger.info(
                    f"✅ Token do Keycloak válido para usuário: {keycloak_user_info.get('preferred_username')}"
                )
                return {
                    "status": "success",
                    "message": "Autenticação Keycloak funcionando!",
                    "token_type": "Keycloak",
                    "user": keycloak_user_info,
                    "token_preview": token[:20] + "...",
                    "keycloak_url": settings.keycloak_url,
                    "keycloak_realm": settings.keycloak_realm,
                }
            else:
                return {
                    "status": "error",
                    "message": "Token do Keycloak inválido",
                    "token_preview": token[:20] + "...",
                    "keycloak_url": settings.keycloak_url,
                    "keycloak_realm": settings.keycloak_realm,
                }
        except Exception as e:
            logger.error(f"❌ Erro ao validar token do Keycloak: {e}")
            return {
                "status": "error",
                "message": f"Erro ao validar token do Keycloak: {str(e)}",
                "token_preview": token[:20] + "...",
                "keycloak_url": settings.keycloak_url,
                "keycloak_realm": settings.keycloak_realm,
            }

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        logger.error(f"❌ Erro de validação: {exc}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": "Erro de validação dos dados", "errors": exc.errors()},
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.error(f"❌ Erro não tratado: {exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Erro interno do servidor", "message": str(exc)},
        )

    return app


app = create_app()
logger.info("🚀 Aplicação IA-MARKDOWN API pronta para uso!")
