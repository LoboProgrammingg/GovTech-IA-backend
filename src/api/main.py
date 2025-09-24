from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from fastapi.openapi.utils import get_openapi

from ..core.config import settings
from .database import get_db_session
from .logging_config import get_main_logger

# Importe os routers da aplicação
from .routers import (
    chat,
    configs,
    documents,
    health,
    pipeline_configs,
    prompts,
    system,
    tools,
)

logger = get_main_logger()

# Carrega as variáveis de ambiente do arquivo .env no início
load_dotenv()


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
            "API para o sistema IA-MARKDOWN com autenticação via Keycloak.",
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

    # Lógica de CORS lendo diretamente do .env
    cors_origins = []
    allowed_origins_env = os.getenv("CORS_ALLOWED_ORIGINS")

    if allowed_origins_env:
        # Pega as origens da variável de ambiente e remove espaços em branco
        cors_origins = [origin.strip() for origin in allowed_origins_env.split(",")]
        logger.info(f"✅ Origens de CORS carregadas diretamente do .env: {cors_origins}")
    
    if not cors_origins:
        # Se a variável de ambiente estiver vazia ou não definida, usa fallbacks e avisa
        logger.warning("⚠️ Variável 'CORS_ALLOWED_ORIGINS' não encontrada no .env. Usando fallbacks de desenvolvimento.")
        cors_origins = [
            "https://govtech-ia.mti.mt.gov.br",
            "https://govtech-ia-hmg.apps.mti-ocp.infovia-mt",
            "http://localhost:3000",
            "http://localhost:5173",
        ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Registra todos os routers da aplicação
    app.include_router(chat.router, prefix="/api/v1")
    app.include_router(documents.router, prefix="/api/v1")
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(system.router, prefix="/api/v1")
    app.include_router(tools.router, prefix="/api/v1")
    app.include_router(configs.router, prefix="/api/v1")
    app.include_router(pipeline_configs.router, prefix="/api/v1")
    app.include_router(prompts.router, prefix="/api/v1")
    logger.info("✅ Todos os routers da aplicação foram registrados.")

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
                "description": "Digite: Bearer SEU_TOKEN_DO_KEYCLOAK_AQUI",
            }
        }
        
        # Aplica o cadeado de segurança em todos os endpoints, exceto os de healthcheck
        protected_paths = [r.path for r in app.routes if hasattr(r, "tags") and "Health" not in r.tags]
        
        for path, methods in openapi_schema["paths"].items():
            if path in protected_paths:
                for method in methods:
                    methods[method]["security"] = [{"BearerAuth": []}]

        app.openapi_schema = openapi_schema
        return app.openapi_schema

    app.openapi = custom_openapi

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        logger.error(f"❌ Erro de validação: {exc.errors()}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": "Erro de validação dos dados.", "errors": exc.errors()},
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.error(f"❌ Erro não tratado: {exc}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Ocorreu um erro interno no servidor."},
        )

    return app


app = create_app()
logger.info("🚀 Aplicação IA-MARKDOWN API pronta para uso!")

