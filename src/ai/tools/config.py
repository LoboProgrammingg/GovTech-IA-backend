"""
Configurações para as ferramentas de IA.
"""

import os
from typing import Any, Dict


class WebSearchConfig:
    """Configurações para busca na web."""

    # Provedores disponíveis
    PROVIDERS = {
        "serper": "Google Search via Serper API",
        "duckduckgo": "DuckDuckGo (gratuito)",
        "auto": "Automático (tenta Serper, depois DuckDuckGo)",
    }

    DEFAULT_NUM_RESULTS = 3
    DEFAULT_PROVIDER = "auto"
    DEFAULT_TIMEOUT = 10

    ALLOWED_SITES = [
        "mti.mt.gov.br",
        "gov.br/transformacaodigital",
        "iso.org/",
        "https://www.gov.br/transportes/pt-br/assuntos/portal-da-estrategia/artigos-gestao-estrategica/conheca-e-entenda-as-5-principais-metodologias-de-gestao-de-projetos",
        "scrum.org",
        "agilealliance.org",
        "scaledagileframework.com",
        "pmi.org",
        "apmg-international.com",
        "isaca.org",
        "itil.org",
        "cobit.com",
        "anpd.gov.br",
        "https://www.mpf.mp.br/servicos/lgpd/o-que-e-a-lgpd",
        "https://mtec.com.vc/blog/governanca-no-setor-publico/",
    ]

    BLOCKED_SITES = [
        "facebook.com",
        "twitter.com",
        "instagram.com",
        "youtube.com",
        "reddit.com",
        "blogspot.com",
        "wordpress.com",
    ]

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

    SEARCH_PROMPTS = {
        "default": "site:gov.br OR site:mti.mt.gov.br OR site:iso.org OR site:ibge.gov.br",
        "gestao": "site:gov.br gestão pública OR site:planejamento.gov.br",
        "tecnologia": "site:gov.br tecnologia da informação OR site:serpro.gov.br",
        "lgpd": "site:anpd.gov.br OR site:gov.br LGPD",
        "iso": "site:iso.org OR site:abnt.org.br",
        "agile": "site:scrum.org OR site:agilealliance.org metodologias ágeis",
    }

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
            "allowed_sites": cls.ALLOWED_SITES,
            "blocked_sites": cls.BLOCKED_SITES,
            "search_prompts": cls.SEARCH_PROMPTS,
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
        if not cls.is_web_search_enabled():
            return False

        question_lower = question.lower()
        return any(keyword in question_lower for keyword in cls.WEB_SEARCH_KEYWORDS)

    @classmethod
    def get_search_query_with_sites(
        cls, original_query: str, search_type: str = "default"
    ) -> str:
        """
        Adiciona filtros de sites à query de busca.
        """
        base_prompt = cls.SEARCH_PROMPTS.get(search_type, cls.SEARCH_PROMPTS["default"])

        # Adiciona filtros de sites permitidos
        site_filters = " OR ".join(
            [f"site:{site}" for site in cls.ALLOWED_SITES[:5]]
        )  # Limita a 5 sites principais

        enhanced_query = f"({original_query}) AND ({base_prompt} OR {site_filters})"

        return enhanced_query


class ToolConfig:
    """Configurações gerais para ferramentas."""

    @classmethod
    def get_all_configs(cls) -> Dict[str, Any]:
        """Retorna todas as configurações de ferramentas."""
        return {
            "web_search": WebSearchConfig.get_config(),
            "enabled_tools": os.getenv("ENABLED_TOOLS", "web_search").split(","),
        }
