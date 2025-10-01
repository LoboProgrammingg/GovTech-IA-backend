import hashlib
import os
import re
import time
from dataclasses import dataclass
from typing import List, Optional

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from tavily import TavilyClient

from ..logging_config import get_tools_logger
from .config import WebSearchConfig

load_dotenv()

logger = get_tools_logger()

_search_cache = {}
_cache_ttl = 3600
_last_cleanup = time.time()
_cache_max_size = 100


def extract_urls_from_text(text: str) -> List[str]:
    """Extrai URLs do texto usando regex."""
    url_pattern = r"https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?"
    urls = re.findall(url_pattern, text)
    return urls


def fetch_url_content(url: str, timeout: int = 10) -> Optional[str]:
    """Busca o conteúdo de uma URL."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = " ".join(chunk for chunk in chunks if chunk)
        return text[:5000]
    except Exception as e:
        logger.error(f"❌ Erro ao buscar conteúdo da URL {url}: {e}")
        return None


def process_user_links(question: str) -> str:
    """Processa links enviados pelo usuário e retorna o conteúdo."""
    urls = extract_urls_from_text(question)
    if not urls:
        return ""
    logger.info(f"🔗 Links encontrados na pergunta: {urls}")
    link_contents = []
    for url in urls:
        content = fetch_url_content(url)
        if content:
            link_contents.append(f"**Conteúdo de {url}:**\n{content}")
        else:
            link_contents.append(f"**Link {url}:** Não foi possível acessar o conteúdo")
    if link_contents:
        return "\n\n".join(link_contents)
    return ""


@dataclass
class WebSearchResult:
    """Estrutura de dados para um resultado de busca, com suporte a resposta direta."""

    title: str
    url: str
    snippet: str
    source: str
    direct_answer: Optional[str] = None


class WebSearchTool:
    """Ferramenta para realizar buscas na web de forma otimizada com a API Tavily."""

    def __init__(self):
        self.config = WebSearchConfig.get_config()
        self.api_key = os.getenv("TAVILY_API_KEY")
        if not self.api_key:
            logger.error("TAVILY_API_KEY não encontrada no ambiente.")
            self.client = None
        else:
            self.client = TavilyClient(api_key=self.api_key)

    def _get_cache_key(self, query: str, provider: str) -> str:
        cache_data = f"{query}:{provider}"
        return hashlib.md5(cache_data.encode()).hexdigest()

    def _get_from_cache(
        self, query: str, provider: str
    ) -> Optional[List[WebSearchResult]]:
        global _last_cleanup, _search_cache
        current_time = time.time()
        if current_time - _last_cleanup > 300:
            self._cleanup_cache()
            _last_cleanup = current_time
        cache_key = self._get_cache_key(query, provider)
        if cache_key in _search_cache:
            cached_data = _search_cache[cache_key]
            if current_time - cached_data["timestamp"] < _cache_ttl:
                logger.debug(f"✅ Resultado encontrado no cache: {query[:50]}...")
                return cached_data["results"]
            else:
                del _search_cache[cache_key]
        return None

    def _save_to_cache(self, query: str, provider: str, results: List[WebSearchResult]):
        global _search_cache
        if len(_search_cache) >= _cache_max_size:
            oldest_key = min(_search_cache, key=lambda k: _search_cache[k]["timestamp"])
            del _search_cache[oldest_key]
        cache_key = self._get_cache_key(query, provider)
        _search_cache[cache_key] = {"results": results, "timestamp": time.time()}
        logger.debug(f"💾 Resultado salvo no cache: {query[:50]}...")

    def _cleanup_cache(self):
        global _search_cache
        current_time = time.time()
        expired_keys = [
            key
            for key, data in _search_cache.items()
            if current_time - data["timestamp"] > _cache_ttl
        ]
        for key in expired_keys:
            del _search_cache[key]
        if expired_keys:
            logger.debug(
                f"🧹 Cache limpo: {len(expired_keys)} entradas expiradas removidas."
            )

    def search_with_tavily(
        self, query: str, num_results: int = 5
    ) -> List[WebSearchResult]:
        """Executa uma busca síncrona otimizada usando a API do Tavily com cache."""
        if not self.client:
            logger.warning("Cliente Tavily não inicializado. Pulando busca.")
            return []
        cached_results = self._get_from_cache(query, "tavily")
        if cached_results:
            return cached_results[:num_results]
        try:
            logger.info(f"Iniciando busca avançada com Tavily (API): {query[:100]}...")
            response = self.client.search(
                query=query,
                search_depth="advanced",
                include_answer=True,
                max_results=num_results,
            )
            results = []
            if response.get("answer"):
                results.append(
                    WebSearchResult(
                        title="Resposta Resumida (Tavily)",
                        url="",
                        snippet=response["answer"],
                        source="tavily_answer",
                        direct_answer=response["answer"],
                    )
                )
            for item in response.get("results", []):
                results.append(
                    WebSearchResult(
                        title=item.get("title", ""),
                        url=item.get("url", ""),
                        snippet=item.get("content", ""),
                        source="tavily_source",
                    )
                )
            if results:
                self._save_to_cache(query, "tavily", results)
            return results
        except Exception as e:
            logger.error(f"❌ Erro inesperado na busca Tavily: {e}")
            return []

    async def async_search_with_tavily(
        self, query: str, num_results: int = 5
    ) -> List[WebSearchResult]:
        """Executa uma busca assíncrona otimizada usando a API do Tavily com cache."""
        if not self.client:
            logger.warning("Cliente Tavily não inicializado. Pulando busca.")
            return []
        cached_results = self._get_from_cache(query, "tavily")
        if cached_results:
            return cached_results[:num_results]
        try:
            logger.info(
                f"Iniciando busca avançada ASYNC com Tavily (API): {query[:100]}..."
            )
            response = await self.client.asearch(
                query=query,
                search_depth="advanced",
                include_answer=True,
                max_results=num_results,
            )
            results = []
            if response.get("answer"):
                results.append(
                    WebSearchResult(
                        title="Resposta Resumida (Tavily)",
                        url="",
                        snippet=response["answer"],
                        source="tavily_answer",
                        direct_answer=response["answer"],
                    )
                )
            for item in response.get("results", []):
                results.append(
                    WebSearchResult(
                        title=item.get("title", ""),
                        url=item.get("url", ""),
                        snippet=item.get("content", ""),
                        source="tavily_source",
                    )
                )
            if results:
                self._save_to_cache(query, "tavily", results)
            return results
        except Exception as e:
            logger.error(f"❌ Erro inesperado na busca ASYNC Tavily: {e}")
            return []

    def search(
        self, query: str, num_results: int = None, provider: str = None
    ) -> List[WebSearchResult]:
        """Método principal de busca síncrona, focado em Tavily."""
        num_results = num_results or self.config.get("num_results", 5)
        return self.search_with_tavily(query, num_results)

    def format_results_for_context(self, results: List[WebSearchResult]) -> str:
        """Formata os resultados do Tavily para serem injetados no contexto da IA."""
        if not results:
            return "Nenhuma informação relevante encontrada na web para esta consulta."
        answer_section = ""
        sources_section = []
        if results and results[0].direct_answer:
            answer_section = f"""### 💡 **RESPOSTA DIRETA DA WEB (via Tavily)**
{results[0].direct_answer}
"""
            results.pop(0)
        for i, result in enumerate(results[:4], 1):
            source_icon = "🔗"
            source_type = "Fonte"
            url_lower = result.url.lower()
            if any(
                domain in url_lower
                for domain in ["gov.br", "tcu.gov.br", "mti.mt.gov.br"]
            ):
                source_icon = "🏛️"
                source_type = "Fonte Oficial"
            elif any(
                domain in url_lower
                for domain in ["iso.org", "cobit.org", "pmi.org", "gartner.com"]
            ):
                source_icon = "📋"
                source_type = "Fonte Especializada"
            limited_content = (
                result.snippet[:500] + "..."
                if len(result.snippet) > 500
                else result.snippet
            )
            sources_section.append(
                f"**{source_icon} {source_type} {i}:** {result.title}\n"
                f"**🌐 URL:** {result.url}\n"
                f"**📝 Conteúdo Relevante:** {limited_content}\n"
            )
        formatted_sources = "\n".join(sources_section)
        final_output = [answer_section]
        if formatted_sources:
            final_output.append(f"### 📚 **FONTES CONSULTADAS**\n{formatted_sources}")
        final_output.append(
            """
**📋 Instruções para a IA:**
- A resposta e as fontes acima foram fornecidas pela busca web.
- Use a "Resposta Direta" como um resumo de alta qualidade.
- Utilize o "Conteúdo Relevante" das fontes para aprofundar detalhes se necessário.
- Combine esta análise com os dados internos da MTI para uma resposta completa, priorizando sempre os dados internos em caso de conflito.
"""
        )
        return "\n".join(filter(None, final_output))


def create_web_search_tool() -> WebSearchTool:
    """Cria uma instância da ferramenta de busca web."""
    return WebSearchTool()


def search_web_and_format(query: str, num_results: int = None) -> str:
    """Função de alto nível síncrona que busca na web e formata o resultado."""
    tool = create_web_search_tool()
    results = tool.search(query, num_results)
    return tool.format_results_for_context(results)


def should_use_web_search(question: str) -> bool:
    """
    Determina se a busca web deve ser acionada para uma dada pergunta.
    A ativação agora é explícita para evitar buscas desnecessárias.
    """
    lower_question = question.lower()
    search_keywords = [
        "pesquise na web",
        "busque na web",
        "procure na web",
        "pesquisa web",
        "busca web",
        "web search",
        "pesquise sobre",
        "busque por",
        "encontre na internet",
        "google",
        "tavily",
    ]
    if any(keyword in lower_question for keyword in search_keywords):
        logger.info("✅ Ativação da busca web por palavra-chave explícita.")
        return True
    if "http://" in lower_question or "https://" in lower_question:
        logger.info("✅ Ativação da busca web pela presença de um link.")
        return True
    logger.info(
        "ℹ️ Nenhuma palavra-chave de busca web ou link encontrado. Usando apenas contexto interno."
    )
    return False


def enhance_context_with_web_search(
    original_context: str, original_question: str, web_results_count: int = 4
) -> str:
    """Enriquece um contexto existente com resultados de busca web síncrona."""
    logger.info(
        f"🚀 INICIANDO BUSCA WEB OTIMIZADA (Tavily) - Pergunta: {original_question[:100]}..."
    )
    user_link_content = process_user_links(original_question)
    web_content = search_web_and_format(original_question, web_results_count)
    if (
        web_content
        == "Nenhuma informação relevante encontrada na web para esta consulta."
        and not user_link_content
    ):
        logger.warning(
            "⚠️ Nenhum resultado encontrado na web - mantendo contexto original"
        )
        return original_context
    combined_content = [web_content]
    if user_link_content:
        user_link_formatted = f"""### 🔗 **CONTEÚDO DOS LINKS ENVIADOS PELO USUÁRIO**
{user_link_content}"""
        combined_content.append(user_link_formatted)
    enhanced_context = f"{original_context}\n\n" + "\n\n".join(combined_content)
    logger.info(
        f"✅ Contexto com web search (Tavily): {len(enhanced_context)} caracteres"
    )
    return enhanced_context


async def async_search_web_and_format(query: str, num_results: int = None) -> str:
    """Função de alto nível assíncrona que busca na web e formata o resultado."""
    tool = create_web_search_tool()
    results = await tool.async_search_with_tavily(query, num_results)
    return tool.format_results_for_context(results)
