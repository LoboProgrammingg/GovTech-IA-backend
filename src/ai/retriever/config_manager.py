import json
import os
from typing import Any, Dict

from ..logging_config import get_retriever_logger
from .default_configs import DEFAULT_RETRIEVER_CONFIGS
from .section import Section

logger = get_retriever_logger()

# Usar caminho absoluto baseado no diretório raiz do projeto
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
)
CONFIG_FILE_PATH = os.path.join(
    PROJECT_ROOT, "config", "ai", "retriever_configs.json"
)
_current_configs: Dict[str, Any] = {}


def _get_default_configs_as_dict() -> Dict[str, Any]:
    """Converte a estrutura de tupla de configuração padrão em um dicionário simples."""
    defaults = {}
    for section, config_tuple in DEFAULT_RETRIEVER_CONFIGS.items():
        defaults[section.name] = config_tuple[1]
    return defaults


def load_configurations():
    """
    Carrega as configurações do arquivo JSON e as mescla com as configurações padrão
    para garantir que todos os valores sejam válidos e existentes.
    """
    global _current_configs
    default_configs = _get_default_configs_as_dict()

    _current_configs = default_configs.copy()

    if os.path.exists(CONFIG_FILE_PATH):
        try:
            with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
                loaded_configs = json.load(f)

            for section_name, loaded_section_config in loaded_configs.items():
                if section_name in _current_configs:
                    _current_configs[section_name].update(loaded_section_config)

            logger.info(
                f"Configurações do retriever carregadas e mescladas de '{CONFIG_FILE_PATH}'"
            )

        except (json.JSONDecodeError, IOError) as e:
            logger.warning(
                f"Erro ao ler '{CONFIG_FILE_PATH}': {e}. Usando configurações padrão."
            )
    else:
        logger.info(
            f"Arquivo '{CONFIG_FILE_PATH}' não encontrado. Criando com configurações padrão."
        )
        save_configurations()

    for section_name, config in _current_configs.items():
        if config.get("search_type") not in (
            "similarity",
            "mmr",
            "similarity_score_threshold",
        ):
            logger.warning(
                f"Valor inválido para 'search_type' na seção '{section_name}'. Revertendo para o padrão."
            )
            config["search_type"] = default_configs[section_name]["search_type"]
        if not isinstance(config.get("k"), int) or config.get("k") <= 0:
            logger.warning(
                f"Valor inválido para 'k' na seção '{section_name}'. Revertendo para o padrão."
            )
            config["k"] = default_configs[section_name]["k"]


def save_configurations():
    """Salva as configurações atuais em memória no arquivo JSON."""
    try:
        with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(_current_configs, f, indent=4, ensure_ascii=False)
        logger.info(f"Configurações do retriever salvas em '{CONFIG_FILE_PATH}'")
    except IOError as e:
        logger.error(
            f"Erro crítico ao salvar configurações em '{CONFIG_FILE_PATH}': {e}"
        )


def get_configurations() -> Dict[str, Any]:
    """Retorna todas as configurações atuais do cache em memória."""
    return _current_configs


def get_configuration(section: Section) -> Dict[str, Any]:
    """Retorna a configuração para uma seção específica do cache."""
    return _current_configs.get(section.name)


def get_config(section_name: str) -> Dict[str, Any]:
    return _current_configs.get(section_name, {})


def update_configuration(
    section: Section, new_config_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Atualiza a configuração para uma seção específica no cache e a salva no arquivo.
    """
    if section.name not in _current_configs:
        return None

    _current_configs[section.name].update(new_config_data)
    save_configurations()
    return _current_configs[section.name]


def update_config(section_name: str, new_config: Dict[str, Any]):
    if section_name not in _current_configs:
        _current_configs[section_name] = {}
    _current_configs[section_name].update(new_config)
    save_configurations()


def reset_to_defaults():
    global _current_configs
    _current_configs = _get_default_configs_as_dict().copy()
    save_configurations()
    logger.info("Configurações do retriever resetadas para os valores padrão")


load_configurations()
