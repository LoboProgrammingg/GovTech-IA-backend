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
    """Configura um logger personalizado para o data."""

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


def get_data_logger(module_name: str) -> logging.Logger:
    """Obtém um logger específico para módulos do data."""
    return setup_logger(
        f"data.{module_name}",
        log_file=Path("logs/data_main.log"),
        console_output=True,
        file_output=True,
    )


def get_vectorstore_logger() -> logging.Logger:
    """Logger específico para vectorstore."""
    return get_data_logger("vectorstore")


def get_ingestion_logger() -> logging.Logger:
    """Logger específico para ingestão de dados."""
    return get_data_logger("ingestion")


def get_metadata_logger() -> logging.Logger:
    """Logger específico para processamento de metadados."""
    return get_data_logger("metadata")


def get_repositories_logger() -> logging.Logger:
    """Logger específico para repositórios."""
    return get_data_logger("repositories")


def get_models_logger() -> logging.Logger:
    """Logger específico para modelos de dados."""
    return get_data_logger("models")
