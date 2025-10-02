import json
import os
from typing import Any, Dict

from ..logging_config import get_retriever_logger
from .default_configs import DEFAULT_RETRIEVER_CONFIGS
from .section import Section

logger = get_retriever_logger()

# Define o caminho do arquivo de configuração de forma robusta
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
CONFIG_FILE_PATH = os.path.join(PROJECT_ROOT, "config", "retriever_configs.json")
_current_configs: Dict[str, Any] = {}


def _get_default_configs_as_dict() -> Dict[str, Any]:
    """Converte a estrutura de configuração padrão em um dicionário simples."""
    return {
        section.name: config_tuple[1]
        for section, config_tuple in DEFAULT_RETRIEVER_CONFIGS.items()
    }


def load_configurations():
    """
    Carrega as configurações do arquivo JSON e as mescla com as configurações padrão.
    É executada uma vez quando o módulo é importado.
    """
    global _current_configs
    default_configs = _get_default_configs_as_dict()
    _current_configs = default_configs.copy()

    if os.path.exists(CONFIG_FILE_PATH):
        try:
            with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
                loaded_configs = json.load(f)
            # Mescla as configurações salvas sobre as padrão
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
            f"Arquivo de configuração não encontrado. Criando '{CONFIG_FILE_PATH}' com valores padrão."
        )
        save_configurations()


def save_configurations():
    """Salva as configurações atuais em memória no arquivo JSON."""
    try:
        # Garante que o diretório de configuração exista
        os.makedirs(os.path.dirname(CONFIG_FILE_PATH), exist_ok=True)
        with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(_current_configs, f, indent=4, ensure_ascii=False)
        logger.info(f"Configurações do retriever salvas em '{CONFIG_FILE_PATH}'")
    except IOError as e:
        logger.error(
            f"Erro crítico ao salvar configurações em '{CONFIG_FILE_PATH}': {e}",
            exc_info=True,
        )


def get_configurations() -> Dict[str, Any]:
    """Retorna um dicionário com todas as configurações atuais."""
    return _current_configs


def get_configuration(section: Section) -> Dict[str, Any]:
    """Retorna a configuração para uma seção específica."""
    return _current_configs.get(section.name)


def update_configuration(
    section: Section, new_config_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Atualiza a configuração para uma seção, salva no arquivo e retorna a configuração atualizada."""
    if section.name not in _current_configs:
        logger.warning(
            f"Tentativa de atualizar configuração para seção inexistente: {section.name}"
        )
        return None

    _current_configs[section.name].update(new_config_data)
    save_configurations()
    logger.info(f"Configuração para a seção '{section.name}' foi atualizada e salva.")
    return _current_configs[section.name]


def reset_to_defaults():
    """Reseta todas as configurações para os valores padrão e salva no arquivo."""
    global _current_configs
    _current_configs = _get_default_configs_as_dict()
    save_configurations()
    logger.info(
        "Todas as configurações do retriever foram resetadas para os valores padrão."
    )


# Carrega as configurações na inicialização do módulo
load_configurations()
