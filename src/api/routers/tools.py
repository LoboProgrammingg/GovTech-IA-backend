from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status

from ...ai.tools.config import ReflectionConfig, ToolConfig, WebSearchConfig
from ...ai.tools.reflection import create_reflection_tool, should_use_reflection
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
                if any(x in site for x in ["lgpd", "gdpr", "privacidade"])
            ],
        },
    }


@router.get(
    "/web-search/blocked-sites",
    summary="Listar sites bloqueados",
    description="Retorna a lista de sites bloqueados para busca na web. Protegido por JWT e requer role 'admin'.",
)
def get_web_search_blocked_sites() -> Dict[str, Any]:
    """Retorna os sites bloqueados para busca."""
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
    return {
        "prompts": {
            "gestao_governanca": "Buscar informações sobre gestão e governança em órgãos públicos",
            "tecnologia_ti": "Buscar informações sobre tecnologia da informação e transformação digital",
            "normas_padroes": "Buscar informações sobre normas, padrões e certificações",
            "metodologias_ageis": "Buscar informações sobre metodologias ágeis e gestão de projetos",
            "governanca_ti": "Buscar informações sobre governança de TI e frameworks",
            "protecao_dados": "Buscar informações sobre proteção de dados e LGPD",
        }
    }


@router.post(
    "/web-search/test",
    summary="Testar busca na web",
    description="Testa a funcionalidade de busca na web com uma query específica. Protegido por JWT e requer role 'admin'.",
)
def test_web_search(query: str) -> Dict[str, Any]:
    """Testa a funcionalidade de busca na web."""
    try:
        from ...ai.tools.web_search import search_web_and_format

        results = search_web_and_format(query, num_results=3)
        return {
            "query": query,
            "results": results,
            "count": len(results),
            "status": "success",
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
        "has_api_key": bool(config["serper_api_key"]),
        "keywords_count": len(config["keywords"]),
        "allowed_sites_count": len(config["allowed_sites"]),
        "blocked_sites_count": len(config["blocked_sites"]),
    }


# ============================================================================
# REFLECTION ENDPOINTS
# ============================================================================


@router.get(
    "/reflection/config",
    summary="Obter configurações da reflexão",
    description="Retorna as configurações específicas da ferramenta de reflexão. Protegido por JWT e requer role 'admin'.",
)
def get_reflection_config() -> Dict[str, Any]:
    """Retorna as configurações da reflexão."""
    return ReflectionConfig.get_config()


@router.get(
    "/reflection/keywords",
    summary="Listar palavras-chave que ativam reflexão",
    description="Retorna a lista de palavras-chave que automaticamente ativam a reflexão. Protegido por JWT e requer role 'admin'.",
)
def get_reflection_keywords() -> Dict[str, Any]:
    """Retorna as palavras-chave que ativam reflexão."""
    return {
        "keywords": ReflectionConfig.REFLECTION_KEYWORDS,
        "count": len(ReflectionConfig.REFLECTION_KEYWORDS),
    }


@router.post(
    "/reflection/test",
    summary="Testar reflexão",
    description="Testa a funcionalidade de reflexão com uma pergunta específica. Protegido por JWT e requer role 'admin'.",
)
def test_reflection(
    question: str, context: str = None, thinking_steps: int = 3
) -> Dict[str, Any]:
    """Testa a funcionalidade de reflexão."""
    try:
        tool = create_reflection_tool()
        result = tool._run(
            question=question, context=context, thinking_steps=thinking_steps
        )
        return {
            "question": question,
            "context": context,
            "thinking_steps": thinking_steps,
            "result": result,
            "status": "success",
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao testar reflexão: {str(e)}",
        )


@router.get(
    "/reflection/status",
    summary="Verificar status da reflexão",
    description="Verifica se a reflexão está habilitada e configurada corretamente. Protegido por JWT e requer role 'admin'.",
)
def get_reflection_status() -> Dict[str, Any]:
    """Verifica o status da reflexão."""
    config = ReflectionConfig.get_config()
    return {
        "enabled": ReflectionConfig.is_reflection_enabled(),
        "thinking_steps": config["thinking_steps"],
        "keywords_count": len(config["keywords"]),
        "reflection_prompt": config["reflection_prompt"],
    }


@router.post(
    "/reflection/check",
    summary="Verificar se uma pergunta deve usar reflexão",
    description="Verifica se uma pergunta específica deve usar reflexão baseado nas palavras-chave. Protegido por JWT e requer role 'admin'.",
)
def check_reflection_usage(question: str) -> Dict[str, Any]:
    """Verifica se uma pergunta deve usar reflexão."""
    should_use = should_use_reflection(question)
    keywords_found = [
        keyword
        for keyword in ReflectionConfig.REFLECTION_KEYWORDS
        if keyword in question.lower()
    ]

    return {
        "question": question,
        "should_use_reflection": should_use,
        "keywords_found": keywords_found,
        "keywords_count": len(keywords_found),
        "all_keywords": ReflectionConfig.REFLECTION_KEYWORDS,
    }
