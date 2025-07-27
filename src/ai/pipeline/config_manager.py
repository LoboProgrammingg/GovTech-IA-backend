import json
import os
from typing import Any, Dict

CONFIG_FILE_PATH = "pipeline_configs.json"

DEFAULT_PIPELINE_CONFIGS = {
    "multi_vectorstore": {
        "model": "gemini-2.5-pro",
        "temperature": 0.2,
        "max_output_tokens": 64000,
        "thinking_budget": 2000,
    },
    "single_vectorstore": {
        "model": "gemini-1.5-pro",
        "temperature": 0.3,
        "max_output_tokens": 8192,
        "thinking_budget": 3300,
    },
}

_current_configs: Dict[str, Any] = {}


def load_configurations():
    global _current_configs
    if os.path.exists(CONFIG_FILE_PATH):
        try:
            with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
                _current_configs = json.load(f)
            print(f"✅ Configurações do pipeline carregadas de '{CONFIG_FILE_PATH}'.")
        except (json.JSONDecodeError, IOError) as e:
            print(
                f"⚠️ Erro ao ler '{CONFIG_FILE_PATH}': {e}. Carregando configurações padrão."
            )
            _current_configs = DEFAULT_PIPELINE_CONFIGS
            save_configurations()
    else:
        print(
            f"ℹ️ Arquivo '{CONFIG_FILE_PATH}' não encontrado. Criando com configurações padrão."
        )
        _current_configs = DEFAULT_PIPELINE_CONFIGS
        save_configurations()


def save_configurations():
    try:
        with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(_current_configs, f, indent=2, ensure_ascii=False)
        print(f"💾 Configurações do pipeline salvas em '{CONFIG_FILE_PATH}'.")
    except IOError as e:
        print(f"❌ Erro ao salvar '{CONFIG_FILE_PATH}': {e}")


def get_config(pipeline_type: str) -> Dict[str, Any]:
    return _current_configs.get(pipeline_type, {})


def update_config(pipeline_type: str, new_config: Dict[str, Any]):
    if pipeline_type not in _current_configs:
        _current_configs[pipeline_type] = {}
    _current_configs[pipeline_type].update(new_config)
    save_configurations()


def reset_to_defaults():
    global _current_configs
    _current_configs = DEFAULT_PIPELINE_CONFIGS.copy()
    save_configurations()
    print("🔄 Configurações do pipeline resetadas para os valores padrão.")


load_configurations()
