# src/core/logging_config.py (Arquivo centralizado de Logging)

import logging
import sys
import os
from pathlib import Path
from typing import Optional

# Tenta importar as configurações globais (necessário para 'log_path')
try:
    # A importação deve ser relativa se 'config.py' estiver em 'src/core/'
    from .config import settings 
except ImportError:
    # Fallback em ambientes sem o módulo core.config (como testes)
    class SettingsFallback:
        log_path = "logs"
    settings = SettingsFallback()


class ColoredFormatter(logging.Formatter):
    """Formatter customizado para saída no console com cores."""
    
    COLORS = {
        "DEBUG": "\033[36m",
        "INFO": "\033[32m",
        "WARNING": "\033[33m",
        "ERROR": "\033[31m",
        "CRITICAL": "\033[35m",
        "RESET": "\033[0m",
    }
    
    # Definindo formatos para reuso
    DEFAULT_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    DETAILED_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(funcName)s:%(lineno)d | %(message)s"

    def format(self, record):
        levelname = record.levelname
        
        # Aplicar cores ao levelname
        if levelname in self.COLORS:
            record.levelname = (
                f"{self.COLORS[levelname]}{levelname}{self.COLORS['RESET']}"
            )

        # Escolher formato detalhado para erros
        if record.levelno >= logging.ERROR:
            formatter = logging.Formatter(self.DETAILED_FORMAT)
        else:
            formatter = logging.Formatter(self.DEFAULT_FORMAT)

        return formatter.format(record)


def setup_base_logger(
    name: str,
    level: int = logging.INFO,
    log_file_name: Optional[str] = None,
    console_output: bool = True,
    file_output: bool = False,
) -> logging.Logger:
    """Função base para configurar um logger com handlers de console e arquivo."""
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(level)

    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(ColoredFormatter())
        logger.addHandler(console_handler)

    if file_output and log_file_name:
        log_path = getattr(settings, "log_path", "logs")
        full_log_path = Path(log_path) / log_file_name
        
        full_log_path.parent.mkdir(parents=True, exist_ok=True) 

        file_handler = logging.FileHandler(full_log_path, encoding="utf-8")
        file_handler.setLevel(level)

        file_formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(funcName)s:%(lineno)d | %(message)s"
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger

# --- FUNÇÃO PRINCIPAL DE ACESSO (O CORE) ---

def _get_domain_logger(
    domain: str, 
    module_name: str,
) -> logging.Logger:
    """Função auxiliar para criar loggers com prefixo de domínio (api, ai, core, data)."""
    
    file_output_enabled = os.getenv("ENABLE_FILE_LOGGING", "false").lower() == "true"
    
    # O arquivo de log principal é genérico para o domínio
    log_file_name = f"{domain}_main.log" 
    
    return setup_base_logger(
        name=f"{domain}.{module_name}",
        log_file_name=log_file_name,
        console_output=True,
        file_output=file_output_enabled,
    )

# --- FUNÇÕES PÚBLICAS DE ACESSO RÁPIDO ---

# --- LOGGERS CORE ---

def get_core_logger(module_name: str) -> logging.Logger:
    """Logger base para o módulo core."""
    return _get_domain_logger("core", module_name)

def get_config_logger() -> logging.Logger:
    return get_core_logger("config")

# O get_security_logger e get_auth_logger foram consolidados aqui:
def get_security_logger() -> logging.Logger:
    return get_core_logger("security")

def get_auth_logger() -> logging.Logger:
    return get_core_logger("auth")

# --- LOGGERS API ---

def get_api_logger(module_name: str) -> logging.Logger:
    """Obtém um logger configurado para módulos da API."""
    return _get_domain_logger("api", module_name)

# Wrappers API (consolidados):
def get_router_logger() -> logging.Logger:
    return get_api_logger("routers")

# Nota: get_auth_logger e get_security_logger já estão definidos acima, 
# mas se a API precisar de uma instância de API (api.auth), mantemos a wrapper:
def get_api_auth_logger() -> logging.Logger:
    return get_api_logger("auth")

def get_chat_logger() -> logging.Logger:
    return get_api_logger("chat")

def get_documents_logger() -> logging.Logger:
    return get_api_logger("documents")

def get_system_logger() -> logging.Logger:
    return get_api_logger("system")

def get_tools_logger() -> logging.Logger:
    return get_api_logger("tools")

def get_dependencies_logger() -> logging.Logger:
    return get_api_logger("dependencies")

def get_database_logger() -> logging.Logger:
    return get_api_logger("database")

def get_main_logger() -> logging.Logger:
    return get_api_logger("main")

def get_responses_logger() -> logging.Logger:
    return get_api_logger("responses")

def get_settings_logger() -> logging.Logger:
    return get_api_logger("settings")

def get_utils_logger() -> logging.Logger:
    return get_api_logger("utils")

def get_schemas_logger() -> logging.Logger:
    return get_api_logger("schemas")

def get_models_logger() -> logging.Logger:
    # Conflito resolvido: Se é para API (schemas, models), usamos o domínio 'api'.
    return get_api_logger("models") 

def get_tests_logger() -> logging.Logger:
    return get_api_logger("tests")

def get_configs_logger() -> logging.Logger:
    return get_api_logger("configs")

def get_pipeline_configs_logger() -> logging.Logger:
    return get_api_logger("pipeline_configs")

# --- LOGGERS AI ---

def get_ai_logger(module_name: str) -> logging.Logger:
    """Obtém um logger configurado para módulos da IA."""
    return _get_domain_logger("ai", module_name)

# Wrappers AI (consolidados):
def get_pipeline_logger() -> logging.Logger:
    return get_ai_logger("pipeline")

def get_retriever_logger() -> logging.Logger:
    return get_ai_logger("retriever")

def get_ai_tools_logger() -> logging.Logger:
    # Renomeado para evitar conflito com get_api_logger("tools")
    return get_ai_logger("tools")

def get_memory_logger() -> logging.Logger:
    return get_ai_logger("memory")

# --- LOGGERS DATA ---

def get_data_logger(module_name: str) -> logging.Logger:
    """Obtém um logger configurado para módulos de processamento de dados."""
    return _get_domain_logger("data", module_name)

# Wrappers DATA (consolidados):
def get_vectorstore_logger() -> logging.Logger:
    return get_data_logger("vectorstore")

def get_ingestion_logger() -> logging.Logger:
    return get_data_logger("ingestion")

def get_metadata_logger() -> logging.Logger:
    return get_data_logger("metadata")

def get_repositories_logger() -> logging.Logger:
    return get_data_logger("repositories")

def get_data_models_logger() -> logging.Logger:
    return get_data_logger("models")


ai_logger = get_ai_logger("main")