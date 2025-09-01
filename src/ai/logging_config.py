import logging
import sys
from pathlib import Path
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """Formatter customizado com cores para diferentes níveis de log"""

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

        formatted = super().format(record)

        if levelname == "ERROR" or levelname == "CRITICAL":
            formatted = f"{self.COLORS[levelname]}{formatted}{self.COLORS['RESET']}"

        return formatted


def setup_logger(
    name: str,
    level: int = logging.INFO,
    log_file: Optional[Path] = None,
    console_output: bool = True,
    file_output: bool = False,
) -> logging.Logger:
    """
    Configura um logger personalizado para o sistema de IA

    Args:
        name: Nome do logger
        level: Nível de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Caminho para o arquivo de log (opcional)
        console_output: Se deve exibir logs no console
        file_output: Se deve salvar logs em arquivo

    Returns:
        Logger configurado
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    colored_formatter = ColoredFormatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(colored_formatter)
        logger.addHandler(console_handler)

    if file_output and log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_ai_logger(module_name: str) -> logging.Logger:
    """
    Obtém um logger configurado para módulos da IA

    Args:
        module_name: Nome do módulo (ex: 'ai.pipeline.handler')

    Returns:
        Logger configurado
    """
    import os

    # Desabilitar file output em ambiente Docker por padrão
    file_output = os.getenv("ENABLE_FILE_LOGGING", "false").lower() == "true"
    
    log_dir = Path("logs")
    log_file = log_dir / f"ai_{module_name.replace('.', '_')}.log"

    return setup_logger(
        name=f"ai.{module_name}",
        level=logging.INFO,
        log_file=log_file if file_output else None,
        console_output=True,
        file_output=file_output,
    )


def get_pipeline_logger() -> logging.Logger:
    """Logger para o pipeline de IA"""
    return get_ai_logger("pipeline")


def get_retriever_logger() -> logging.Logger:
    """Logger para o sistema de retrieval"""
    return get_ai_logger("retriever")


def get_tools_logger() -> logging.Logger:
    """Logger para as ferramentas de IA"""
    return get_ai_logger("tools")


def get_memory_logger() -> logging.Logger:
    """Logger para o sistema de memória"""
    return get_ai_logger("memory")


ai_logger = get_ai_logger("main")
