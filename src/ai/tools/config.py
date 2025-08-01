"""
Configurações para as ferramentas de IA.
"""

import os
from typing import Any, Dict


class ReflectionConfig:
    """Configurações para a tool de reflexão."""

    DEFAULT_ENABLED = True
    DEFAULT_THINKING_STEPS = 3
    DEFAULT_REFLECTION_PROMPT = """
    Antes de responder, reflita sobre a pergunta e o contexto:
    
    1. **Análise da Pergunta**: O que está sendo perguntado?
    2. **Contexto Relevante**: Que informações são mais importantes?
    3. **Estratégia de Resposta**: Como posso estruturar a melhor resposta?
    
    Agora responda de forma clara e completa.
    """

    REFLECTION_KEYWORDS = [
        "explique",
        "analise",
        "compare",
        "avalie",
        "considere",
        "pense",
        "reflete",
        "opine",
        "discuta",
        "argumente",
        "justifique",
        "fundamente",
        "detalhe",
        "esclareça",
        "comente",
    ]

    @classmethod
    def get_config(cls) -> Dict[str, Any]:
        """Retorna a configuração atual da reflexão."""
        return {
            "enabled": cls.is_reflection_enabled(),
            "thinking_steps": cls.get_thinking_steps(),
            "reflection_prompt": cls.get_reflection_prompt(),
            "keywords": cls.REFLECTION_KEYWORDS,
        }

    @classmethod
    def is_reflection_enabled(cls) -> bool:
        """Verifica se a reflexão está habilitada."""
        return os.getenv("REFLECTION_ENABLED", "true").lower() == "true"

    @classmethod
    def get_thinking_steps(cls) -> int:
        """Retorna o número de passos de pensamento."""
        return int(os.getenv("REFLECTION_THINKING_STEPS", cls.DEFAULT_THINKING_STEPS))

    @classmethod
    def get_reflection_prompt(cls) -> str:
        """Retorna o prompt de reflexão."""
        return os.getenv("REFLECTION_PROMPT", cls.DEFAULT_REFLECTION_PROMPT)

    @classmethod
    def should_use_reflection(cls, question: str) -> bool:
        """
        Determina se a pergunta deve usar reflexão baseado em palavras-chave.
        """
        print(f"🤔 DEBUG: should_use_reflection chamado")
        print(f"   - question: {question}")
        print(f"   - is_reflection_enabled: {cls.is_reflection_enabled()}")

        if not cls.is_reflection_enabled():
            print(f"⚠️ DEBUG: Reflexão não está habilitada")
            return False

        question_lower = question.lower()
        keywords_found = [
            keyword for keyword in cls.REFLECTION_KEYWORDS if keyword in question_lower
        ]
        print(f"🤔 DEBUG: Palavras-chave de reflexão encontradas: {keywords_found}")

        result = any(keyword in question_lower for keyword in cls.REFLECTION_KEYWORDS)
        print(f"✅ DEBUG: should_use_reflection retorna: {result}")

        return result


class WebSearchConfig:
    """Configurações para busca na web."""

    PROVIDERS = {
        "serper": "Google Search via Serper API",
        "duckduckgo": "DuckDuckGo (gratuito)",
        "auto": "Automático (tenta Serper, depois DuckDuckGo)",
    }

    DEFAULT_NUM_RESULTS = 3
    DEFAULT_PROVIDER = "auto"
    DEFAULT_TIMEOUT = 10

    WEB_SEARCH_KEYWORDS = [
        "comparar",
        "gestão",
        "tecnologia",
        "lgpd",
        "iso",
        "agile",
        "scrum",
        "cobit",
        "itil",
        "isaca",
        "gestão em orgão público",
        "governança",
        "melhorias",
        "metodologias",
        "projetos",
        "projetos de tecnologia",
    ]

    @classmethod
    def get_config(cls) -> Dict[str, Any]:
        """Retorna a configuração atual da busca na web."""
        return {
            "num_results": int(
                os.getenv("WEB_SEARCH_NUM_RESULTS", cls.DEFAULT_NUM_RESULTS)
            ),
            "provider": os.getenv("WEB_SEARCH_PROVIDER", cls.DEFAULT_PROVIDER),
            "timeout": int(os.getenv("WEB_SEARCH_TIMEOUT", cls.DEFAULT_TIMEOUT)),
            "serper_api_key": os.getenv("SERPER_API_KEY"),
            "keywords": cls.WEB_SEARCH_KEYWORDS,
        }

    @classmethod
    def is_web_search_enabled(cls) -> bool:
        """Verifica se a busca na web está habilitada."""
        return os.getenv("WEB_SEARCH_ENABLED", "true").lower() == "true"

    @classmethod
    def get_serper_api_key(cls) -> str:
        """Retorna a API key do Serper."""
        return os.getenv("SERPER_API_KEY", "")

    @classmethod
    def should_use_web_search(cls, question: str) -> bool:
        """
        Determina se a pergunta deve usar busca na web baseado em palavras-chave.
        """
        print(f"🔍 DEBUG: should_use_web_search chamado")
        print(f"   - question: {question}")
        print(f"   - is_web_search_enabled: {cls.is_web_search_enabled()}")

        if not cls.is_web_search_enabled():
            print(f"⚠️ DEBUG: Web search não está habilitado")
            return False

        question_lower = question.lower()
        keywords_found = [
            keyword for keyword in cls.WEB_SEARCH_KEYWORDS if keyword in question_lower
        ]
        print(f"🔍 DEBUG: Palavras-chave encontradas: {keywords_found}")

        result = any(keyword in question_lower for keyword in cls.WEB_SEARCH_KEYWORDS)
        print(f"✅ DEBUG: should_use_web_search retorna: {result}")

        return result


class ToolConfig:
    """Configurações gerais para ferramentas."""

    @classmethod
    def get_all_configs(cls) -> Dict[str, Any]:
        """Retorna todas as configurações de ferramentas."""
        return {
            "web_search": WebSearchConfig.get_config(),
            "reflection": ReflectionConfig.get_config(),
            "enabled_tools": os.getenv("ENABLED_TOOLS", "web_search,reflection").split(
                ","
            ),
        }
