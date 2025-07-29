from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status

from ...ai.tools.config import ToolConfig, WebSearchConfig
from ...core.keycloak import require_roles

router = APIRouter(
    prefix="/tools",
    tags=["Tools Management"],
    dependencies=[Depends(require_roles("admin"))],
)


@router.get(
    "/config",
    summary="Obter configurações das ferramentas",
    description="Retorna as configurações atuais de todas as ferramentas disponíveis. Protegido por JWT e requer role 'admin'.",
)
def get_tools_config() -> Dict[str, Any]:
    """Retorna as configurações de todas as ferramentas."""
    return ToolConfig.get_all_configs()


@router.get(
    "/web-search/config",
    summary="Obter configurações da busca na web",
    description="Retorna as configurações específicas da ferramenta de busca na web. Protegido por JWT e requer role 'admin'.",
)
def get_web_search_config() -> Dict[str, Any]:
    """Retorna as configurações da busca na web."""
    return WebSearchConfig.get_config()


@router.get(
    "/web-search/providers",
    summary="Listar provedores de busca disponíveis",
    description="Retorna a lista de provedores de busca na web disponíveis. Protegido por JWT e requer role 'admin'.",
)
def get_web_search_providers() -> Dict[str, str]:
    """Retorna os provedores de busca disponíveis."""
    return WebSearchConfig.PROVIDERS


@router.get(
    "/web-search/keywords",
    summary="Listar palavras-chave que ativam busca na web",
    description="Retorna a lista de palavras-chave que automaticamente ativam a busca na web. Protegido por JWT e requer role 'admin'.",
)
def get_web_search_keywords() -> Dict[str, Any]:
    """Retorna as palavras-chave que ativam busca na web."""
    return {
        "keywords": WebSearchConfig.WEB_SEARCH_KEYWORDS,
        "count": len(WebSearchConfig.WEB_SEARCH_KEYWORDS),
    }


@router.get(
    "/web-search/allowed-sites",
    summary="Listar sites permitidos para busca",
    description="Retorna a lista de sites permitidos para busca na web. Protegido por JWT e requer role 'admin'.",
)
def get_web_search_allowed_sites() -> Dict[str, Any]:
    """Retorna os sites permitidos para busca."""
    config = WebSearchConfig.get_config()
    return {
        "allowed_sites": config["allowed_sites"],
        "count": len(config["allowed_sites"]),
        "categories": {
            "governamentais": [
                site for site in config["allowed_sites"] if "gov.br" in site
            ],
            "gestao_governanca": [
                site
                for site in config["allowed_sites"]
                if any(x in site for x in ["ibge", "tcu", "planejamento", "gestao"])
            ],
            "tecnologia_ti": [
                site
                for site in config["allowed_sites"]
                if any(x in site for x in ["digital", "serpro", "dataprev"])
            ],
            "normas_padroes": [
                site
                for site in config["allowed_sites"]
                if any(x in site for x in ["iso", "abnt", "inmetro"])
            ],
            "metodologias_ageis": [
                site
                for site in config["allowed_sites"]
                if any(x in site for x in ["scrum", "agile"])
            ],
            "governanca_ti": [
                site
                for site in config["allowed_sites"]
                if any(x in site for x in ["isaca", "itil", "cobit"])
            ],
            "protecao_dados": [
                site
                for site in config["allowed_sites"]
                if any(x in site for x in ["anpd", "lgpd"])
            ],
            "inovacao": [
                site
                for site in config["allowed_sites"]
                if any(x in site for x in ["cnpq", "finep", "bndes"])
            ],
        },
    }


@router.get(
    "/web-search/blocked-sites",
    summary="Listar sites bloqueados",
    description="Retorna a lista de sites bloqueados para busca na web. Protegido por JWT e requer role 'admin'.",
)
def get_web_search_blocked_sites() -> Dict[str, Any]:
    """Retorna os sites bloqueados."""
    config = WebSearchConfig.get_config()
    return {
        "blocked_sites": config["blocked_sites"],
        "count": len(config["blocked_sites"]),
    }


@router.get(
    "/web-search/search-prompts",
    summary="Listar prompts de busca específicos",
    description="Retorna os prompts específicos usados para diferentes tipos de busca. Protegido por JWT e requer role 'admin'.",
)
def get_web_search_prompts() -> Dict[str, Any]:
    """Retorna os prompts de busca específicos."""
    config = WebSearchConfig.get_config()
    return {
        "search_prompts": config["search_prompts"],
        "types": list(config["search_prompts"].keys()),
    }


@router.post(
    "/web-search/test",
    summary="Testar busca na web",
    description="Testa a funcionalidade de busca na web com uma query específica. Protegido por JWT e requer role 'admin'.",
)
def test_web_search(query: str) -> Dict[str, Any]:
    """Testa a busca na web com uma query específica."""
    try:
        from ...ai.tools.web_search import create_web_search_tool

        tool = create_web_search_tool()
        results = tool.search(query)

        return {
            "query": query,
            "results_count": len(results),
            "results": [
                {
                    "title": result.title,
                    "url": result.url,
                    "snippet": result.snippet,
                    "source": result.source,
                }
                for result in results
            ],
            "formatted_context": tool.format_results_for_context(results),
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao testar busca na web: {str(e)}",
        )


@router.get(
    "/web-search/status",
    summary="Verificar status da busca na web",
    description="Verifica se a busca na web está habilitada e configurada corretamente. Protegido por JWT e requer role 'admin'.",
)
def get_web_search_status() -> Dict[str, Any]:
    """Verifica o status da busca na web."""
    config = WebSearchConfig.get_config()

    return {
        "enabled": WebSearchConfig.is_web_search_enabled(),
        "provider": config["provider"],
        "num_results": config["num_results"],
        "timeout": config["timeout"],
        "serper_api_key_configured": bool(config["serper_api_key"]),
        "keywords_count": len(config["keywords"]),
        "allowed_sites_count": len(config["allowed_sites"]),
        "blocked_sites_count": len(config["blocked_sites"]),
        "search_prompts_count": len(config["search_prompts"]),
    }
