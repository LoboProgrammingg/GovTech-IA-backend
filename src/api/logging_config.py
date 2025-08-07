import logging
import sys
from pathlib import Path
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """Formatter personalizado com cores para console."""

    COLORS = {
        "DEBUG": "\033[36m",
        "INFO": "\033[32m",
        "WARNING": "\033[33m",
        "ERROR": "\033[31m",
        "CRITICAL": "\033[35m",
        "RESET": "\033[0m",
    }

    def format(self, record):
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = (
                f"{self.COLORS[levelname]}{levelname}{self.COLORS['RESET']}"
            )

        if record.levelno >= logging.ERROR:
            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(name)s | %(funcName)s:%(lineno)d | %(message)s"
            )
        else:
            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
            )

        return formatter.format(record)


def setup_logger(
    name: str,
    level: int = logging.INFO,
    log_file: Optional[Path] = None,
    console_output: bool = True,
    file_output: bool = False,
) -> logging.Logger:
    """Configura um logger personalizado para a API."""

    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(level)

    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(ColoredFormatter())
        logger.addHandler(console_handler)

    if file_output and log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)

        file_formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(funcName)s:%(lineno)d | %(message)s"
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger


def get_api_logger(module_name: str) -> logging.Logger:
    """Obtém um logger específico para módulos da API."""
    return setup_logger(
        f"api.{module_name}",
        log_file=Path("logs/api_main.log"),
        console_output=True,
        file_output=True,
    )


def get_router_logger() -> logging.Logger:
    """Logger específico para routers."""
    return get_api_logger("routers")


def get_auth_logger() -> logging.Logger:
    """Logger específico para autenticação."""
    return get_api_logger("auth")


def get_chat_logger() -> logging.Logger:
    """Logger específico para chat."""
    return get_api_logger("chat")


def get_documents_logger() -> logging.Logger:
    """Logger específico para documentos."""
    return get_api_logger("documents")


def get_system_logger() -> logging.Logger:
    """Logger específico para sistema."""
    return get_api_logger("system")


def get_tools_logger() -> logging.Logger:
    """Logger específico para ferramentas."""
    return get_api_logger("tools")


def get_dependencies_logger() -> logging.Logger:
    """Logger específico para dependências."""
    return get_api_logger("dependencies")


def get_security_logger() -> logging.Logger:
    """Logger específico para segurança."""
    return get_api_logger("security")


def get_database_logger() -> logging.Logger:
    """Logger específico para banco de dados."""
    return get_api_logger("database")


def get_main_logger() -> logging.Logger:
    """Logger específico para main."""
    return get_api_logger("main")


def get_responses_logger() -> logging.Logger:
    """Logger específico para respostas."""
    return get_api_logger("responses")


def get_settings_logger() -> logging.Logger:
    """Logger específico para configurações."""
    return get_api_logger("settings")


def get_utils_logger() -> logging.Logger:
    """Logger específico para utilitários."""
    return get_api_logger("utils")


def get_schemas_logger() -> logging.Logger:
    """Logger específico para schemas."""
    return get_api_logger("schemas")


def get_models_logger() -> logging.Logger:
    """Logger específico para models."""
    return get_api_logger("models")


def get_tests_logger() -> logging.Logger:
    """Logger específico para testes."""
    return get_api_logger("tests")


def get_configs_logger():
    """Logger para o router de configurações."""
    return logging.getLogger("api.configs")
