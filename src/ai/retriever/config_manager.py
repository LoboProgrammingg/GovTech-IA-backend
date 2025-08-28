import asyncio
import json
import os
from typing import Any, Dict

from ..logging_config import get_pipeline_logger

logger = get_pipeline_logger()

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
)
CONFIG_FILE_PATH = os.path.join(
    PROJECT_ROOT, "config", "ai", "pipeline_configs.json"
)

DEFAULT_PIPELINE_CONFIGS = {
    "multi_vectorstore": {
        "model": "gemini-2.5-pro",
        "temperature": 0.2,
        "max_output_tokens": 65536,
        "thinking_budget": 2000,
    },
}

_current_configs: Dict[str, Any] = {}
_db_sync_enabled = False


def load_configurations():
    global _current_configs
    if os.path.exists(CONFIG_FILE_PATH):
        try:
            with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
                _current_configs = json.load(f)
            logger.info(f"Configurações do pipeline carregadas de '{CONFIG_FILE_PATH}'")
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(
                f"Erro ao ler '{CONFIG_FILE_PATH}': {e}. Carregando configurações padrão."
            )
            _current_configs = DEFAULT_PIPELINE_CONFIGS
            save_configurations()
    else:
        logger.info(
            f"Arquivo '{CONFIG_FILE_PATH}' não encontrado. Criando com configurações padrão."
        )
        _current_configs = DEFAULT_PIPELINE_CONFIGS
        save_configurations()


def save_configurations():
    try:
        with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(_current_configs, f, indent=2, ensure_ascii=False)
        logger.info(f"Configurações do pipeline salvas em '{CONFIG_FILE_PATH}'")
    except IOError as e:
        logger.error(f"Erro ao salvar '{CONFIG_FILE_PATH}': {e}")


def get_config(pipeline_type: str) -> Dict[str, Any]:
    return _current_configs.get(pipeline_type, {})


def get_configurations() -> Dict[str, Any]:
    """Retorna todas as configurações de pipeline."""
    return _current_configs


def get_configuration(pipeline_name: str) -> Dict[str, Any]:
    """Retorna a configuração de um pipeline específico."""
    return _current_configs.get(pipeline_name, {})


def update_config(pipeline_type: str, new_config: Dict[str, Any]):
    if pipeline_type not in _current_configs:
        _current_configs[pipeline_type] = {}
    _current_configs[pipeline_type].update(new_config)
    save_configurations()


def update_configuration(
    pipeline_name: str, update_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Atualiza a configuração de um pipeline específico."""
    if pipeline_name not in _current_configs:
        _current_configs[pipeline_name] = {}

    _current_configs[pipeline_name].update(update_data)
    save_configurations()
    return _current_configs[pipeline_name]


def reset_to_defaults():
    global _current_configs
    _current_configs = DEFAULT_PIPELINE_CONFIGS.copy()
    save_configurations()
    logger.info("Configurações do pipeline resetadas para os valores padrão")


async def sync_with_database():
    """Sincroniza configurações com o banco de dados."""
    try:
        from sqlalchemy import select

        from src.api.database import get_db_session
        from src.api.models import PipelineConfig

        async with get_db_session() as db:
            result = await db.execute(
                select(PipelineConfig).where(PipelineConfig.is_active == True)
            )
            db_configs = result.scalars().all()

            for db_config in db_configs:
                _current_configs[db_config.pipeline_type] = {
                    "model": db_config.model,
                    "temperature": db_config.temperature / 100.0,
                    "max_output_tokens": db_config.max_output_tokens,
                    "thinking_budget": db_config.thinking_budget,
                }

            save_configurations()
            logger.info(
                f"Configurações sincronizadas com banco: {len(db_configs)} pipelines"
            )

    except Exception as e:
        logger.warning(
            f"Erro ao sincronizar com banco: {e}. Usando configurações locais."
        )


async def ensure_database_configs():
    """Garante que as configurações existam no banco de dados."""
    try:
        from sqlalchemy import select

        from src.api.database import get_db_session
        from src.api.models import PipelineConfig

        async with get_db_session() as db:
            for pipeline_type, config in DEFAULT_PIPELINE_CONFIGS.items():
                result = await db.execute(
                    select(PipelineConfig).where(
                        PipelineConfig.pipeline_type == pipeline_type
                    )
                )
                existing = result.scalar_one_or_none()

                if not existing:
                    new_config = PipelineConfig(
                        pipeline_type=pipeline_type,
                        model=config.get("model", "gemini-2.5-pro"),
                        temperature=int(config.get("temperature", 0.2) * 100),
                        max_output_tokens=config.get("max_output_tokens", 65536),
                        thinking_budget=config.get("thinking_budget", 2000),
                        created_by="system",
                    )
                    db.add(new_config)
                    logger.info(f"Configuração criada no banco: {pipeline_type}")

            await db.commit()
            logger.info("Configurações do banco verificadas/criadas com sucesso")

    except Exception as e:
        logger.warning(f"Erro ao verificar configurações no banco: {e}")


def enable_db_sync():
    """Habilita sincronização automática com banco de dados."""
    global _db_sync_enabled
    _db_sync_enabled = True
    logger.info("Sincronização com banco de dados habilitada")


def disable_db_sync():
    """Desabilita sincronização automática com banco de dados."""
    global _db_sync_enabled
    _db_sync_enabled = False
    logger.info("Sincronização com banco de dados desabilitada")


async def initialize_configs():
    """Inicializa configurações automaticamente."""
    logger.info("🔄 Inicializando configurações do pipeline...")

    load_configurations()

    try:
        await ensure_database_configs()
        await sync_with_database()
        enable_db_sync()
        logger.info("✅ Configurações inicializadas com sucesso")
    except Exception as e:
        logger.warning(f"⚠️ Erro na inicialização automática: {e}")
        logger.info("ℹ️ Usando configurações locais")


def _auto_init():
    """Inicialização automática não-bloqueante."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.create_task(initialize_configs())
        else:
            asyncio.run(initialize_configs())
    except Exception as e:
        logger.warning(f"Erro na inicialização automática: {e}")
        load_configurations()


load_configurations()

_auto_init()
