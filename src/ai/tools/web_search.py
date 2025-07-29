import json
import os
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from urllib.parse import quote_plus

import requests
from langchain.schema import Document

from .config import WebSearchConfig


@dataclass
class WebSearchResult:
    """Estrutura para resultados de busca na web."""

    title: str
    url: str
    snippet: str
    source: str


class WebSearchTool:
    """Ferramenta para busca na web usando diferentes provedores."""

    def __init__(self, api_key: Optional[str] = None):
        self.config = WebSearchConfig.get_config()
        self.api_key = api_key or self.config["serper_api_key"]
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
        )

    def _filter_results_by_allowed_sites(
        self, results: List[WebSearchResult]
    ) -> List[WebSearchResult]:
        """
        Filtra resultados para incluir apenas sites permitidos.
        """
        allowed_sites = self.config["allowed_sites"]
        blocked_sites = self.config["blocked_sites"]

        filtered_results = []

        for result in results:
            url_lower = result.url.lower()

            if any(blocked in url_lower for blocked in blocked_sites):
                continue

            if any(allowed in url_lower for allowed in allowed_sites):
                filtered_results.append(result)

        return filtered_results

    def _determine_search_type(self, query: str) -> str:
        """
        Determina o tipo de busca baseado na query.
        """
        query_lower = query.lower()

        if any(
            word in query_lower for word in ["gestão", "governança", "planejamento"]
        ):
            return "gestao"
        elif any(
            word in query_lower for word in ["tecnologia", "ti", "digital", "inovação"]
        ):
            return "tecnologia"
        elif any(
            word in query_lower for word in ["lgpd", "proteção de dados", "privacidade"]
        ):
            return "lgpd"
        elif any(word in query_lower for word in ["iso", "padrão", "norma"]):
            return "iso"
        elif any(
            word in query_lower for word in ["ágil", "scrum", "kanban", "metodologia"]
        ):
            return "agile"
        else:
            return "default"

    def search_google_serper(
        self, query: str, num_results: int = 5
    ) -> List[WebSearchResult]:
        """
        Busca usando Serper API (Google Search).
        Requer API key do Serper.dev
        """
        if not self.api_key:
            print("⚠️ SERPER_API_KEY não configurada. Pulando busca na web.")
            return []

        try:
            search_type = self._determine_search_type(query)
            enhanced_query = WebSearchConfig.get_search_query_with_sites(
                query, search_type
            )

            print(f"🔍 Buscando: {enhanced_query}")

            url = "https://google.serper.dev/search"
            headers = {"X-API-KEY": self.api_key, "Content-Type": "application/json"}

            payload = {
                "q": enhanced_query,
                "num": num_results * 2,
                "gl": "br",
                "hl": "pt",
            }

            response = self.session.post(
                url, headers=headers, json=payload, timeout=self.config["timeout"]
            )
            response.raise_for_status()

            data = response.json()
            results = []

            if "organic" in data:
                for item in data["organic"][: num_results * 2]:
                    results.append(
                        WebSearchResult(
                            title=item.get("title", ""),
                            url=item.get("link", ""),
                            snippet=item.get("snippet", ""),
                            source="google_serper",
                        )
                    )

            filtered_results = self._filter_results_by_allowed_sites(results)

            print(
                f"✅ Encontrados {len(filtered_results)} resultados de sites permitidos"
            )

            return filtered_results[:num_results]

        except Exception as e:
            print(f"❌ Erro na busca Serper: {e}")
            return []

    def search_duckduckgo(
        self, query: str, num_results: int = 5
    ) -> List[WebSearchResult]:
        """
        Busca usando DuckDuckGo (gratuito, sem API key).
        """
        try:
            search_type = self._determine_search_type(query)
            enhanced_query = WebSearchConfig.get_search_query_with_sites(
                query, search_type
            )

            print(f"🔍 Buscando (DuckDuckGo): {enhanced_query}")

            url = "https://api.duckduckgo.com/"
            params = {
                "q": enhanced_query,
                "format": "json",
                "no_html": "1",
                "skip_disambig": "1",
            }

            response = self.session.get(
                url, params=params, timeout=self.config["timeout"]
            )
            response.raise_for_status()

            data = response.json()
            results = []

            if data.get("Abstract"):
                results.append(
                    WebSearchResult(
                        title=data.get("AbstractSource", "DuckDuckGo"),
                        url=data.get("AbstractURL", ""),
                        snippet=data.get("Abstract", ""),
                        source="duckduckgo",
                    )
                )

            for topic in data.get("RelatedTopics", [])[: num_results - 1]:
                if isinstance(topic, dict) and topic.get("Text"):
                    results.append(
                        WebSearchResult(
                            title=topic.get("FirstURL", "").split("/")[-1]
                            or "Resultado Relacionado",
                            url=topic.get("FirstURL", ""),
                            snippet=topic.get("Text", ""),
                            source="duckduckgo",
                        )
                    )

            filtered_results = self._filter_results_by_allowed_sites(results)

            print(
                f"✅ Encontrados {len(filtered_results)} resultados de sites permitidos"
            )

            return filtered_results[:num_results]

        except Exception as e:
            print(f"❌ Erro na busca DuckDuckGo: {e}")
            return []

    def search(
        self, query: str, num_results: int = None, provider: str = None
    ) -> List[WebSearchResult]:
        """
        Executa busca na web usando o provedor especificado.

        Args:
            query: Termo de busca
            num_results: Número máximo de resultados
            provider: "auto", "serper", "duckduckgo"
        """
        if num_results is None:
            num_results = self.config["num_results"]

        if provider is None:
            provider = self.config["provider"]

        if provider == "auto":
            results = self.search_google_serper(query, num_results)
            if not results:
                results = self.search_duckduckgo(query, num_results)
        elif provider == "serper":
            results = self.search_google_serper(query, num_results)
        elif provider == "duckduckgo":
            results = self.search_duckduckgo(query, num_results)
        else:
            print(f"⚠️ Provedor '{provider}' não reconhecido. Usando DuckDuckGo.")
            results = self.search_duckduckgo(query, num_results)

        return results[:num_results]

    def format_results_for_context(self, results: List[WebSearchResult]) -> str:
        """
        Formata os resultados para inclusão no contexto da IA.
        """
        if not results:
            return "Nenhuma informação adicional encontrada na web em sites confiáveis."

        formatted_results = []
        for i, result in enumerate(results, 1):
            formatted_results.append(
                f"**Resultado {i}:** {result.title}\n"
                f"**URL:** {result.url}\n"
                f"**Resumo:** {result.snippet}\n"
                f"**Fonte:** {result.source}\n"
            )

        return "\n".join(formatted_results)


def create_web_search_tool() -> WebSearchTool:
    """Factory function para criar a ferramenta de busca na web."""
    return WebSearchTool()


def search_web_and_format(query: str, num_results: int = None) -> str:
    """
    Função utilitária para buscar na web e formatar resultados.
    """
    tool = create_web_search_tool()
    results = tool.search(query, num_results or WebSearchConfig.DEFAULT_NUM_RESULTS)
    return tool.format_results_for_context(results)


def should_use_web_search(question: str) -> bool:
    """
    Determina se a pergunta deve usar busca na web baseado em palavras-chave.
    """
    return WebSearchConfig.should_use_web_search(question)


def enhance_context_with_web_search(
    original_context: str,
    question: str,
    use_web_search: bool = False,
    web_results_count: int = None,
) -> str:
    """
    Enriquece o contexto original com informações da web quando apropriado.
    """
    if not use_web_search or not should_use_web_search(question):
        return original_context

    try:
        web_info = search_web_and_format(question, web_results_count)

        enhanced_context = f"""
{original_context}

---
## Informações Adicionais da Web (Sites Confiáveis)
{web_info}
---
"""
        return enhanced_context

    except Exception as e:
        print(f"⚠️ Erro ao buscar informações na web: {e}")
        return original_context
