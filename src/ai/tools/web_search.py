from __future__ import annotations

import asyncio
import hashlib
import os
import re
from dataclasses import dataclass
from typing import List, Optional

import requests
from bs4 import BeautifulSoup
from cachetools import TTLCache
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from tavily import TavilyClient

from ..logging_config import get_tools_logger
from .config import WebSearchConfig

load_dotenv()
logger = get_tools_logger()

SEARCH_KEYWORDS = [
    "pesquise na web", "busque na web", "procure na web",
    "pesquisa web", "busca web", "web search", "pesquise sobre",
    "busque por", "encontre na internet", "google", "tavily",
]


def extract_urls_from_text(text: str) -> list[str]:
    """Extrai URLs do texto usando regex."""
    url_pattern = r"https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?"
    return re.findall(url_pattern, text)

def fetch_url_content(url: str, timeout: int = 10) -> Optional[str]:
    """Busca e limpa o conteúdo de uma URL, de forma mais eficiente."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
            
        text = soup.get_text(separator=" ", strip=True)
        return text[:5000]
        
    except requests.RequestException as e:
        logger.error(f"❌ Erro de rede ao buscar URL {url}: {e}")
    except Exception as e:
        logger.error(f"❌ Erro inesperado ao processar URL {url}: {e}")
    return None

def process_user_links(question: str) -> str:
    """Processa links enviados pelo usuário e retorna o conteúdo formatado."""
    urls = extract_urls_from_text(question)
    if not urls:
        return ""

    logger.info(f"🔗 Links encontrados na pergunta: {urls}")
    
    link_contents = [
        f"**Conteúdo de {url}:**\n{content}" if (content := fetch_url_content(url))
        else f"**Link {url}:** Não foi possível acessar o conteúdo"
        for url in urls
    ]
    
    return "\n\n".join(link_contents) if link_contents else ""


def _transform_query_for_web_search(question: str) -> str:
    """Usa um LLM para transformar a pergunta do usuário em uma query de busca otimizada."""
    logger.info(f"Transformando a pergunta do usuário em uma query de busca: '{question}'")
    
    try:
        # Instancia o modelo Gemini diretamente aqui
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            logger.warning("GEMINI_API_KEY não encontrada para transformar a query. Usando a pergunta original.")
            return question

        chat_model = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=api_key, convert_system_message_to_human=True)
        
        # Este é o prompt que você havia tentado adicionar, agora no lugar certo
        prompt = f"""
        Sua tarefa é transformar a pergunta de um usuário em uma query curta e eficaz para um motor de busca na web.
        - Remova palavras de preenchimento e frases conversacionais (como "me fale sobre", "explique como").
        - Expanda acrônimos conhecidos no contexto da MTI e governo: 'PTA' é 'Plano de Trabalho Anual', 'RAG' é 'Relatório Anual de Gestão', 'MTI' é 'Empresa Mato-grossense de Tecnologia da Informação', 'OMs' é 'Oportunidade de melhorias'.
        - Foque nos substantivos, entidades e palavras-chave mais importantes.
        - Coloque os termos mais importantes entre aspas para uma busca exata.
        - A saída deve ser APENAS a query de busca, sem nenhuma outra explicação.
        - Dê preferência para buscar no domínio 'mti.mt.gov.br' quando o contexto for claramente interno.

        Pergunta do Usuário: "{question}"
        
        Query de Busca Otimizada:
        """
        response = chat_model.invoke(prompt)
        optimized_query = response.content.strip().replace('"', '')
        logger.info(f"Query otimizada gerada: '{optimized_query}'")
        return optimized_query
    except Exception as e:
        logger.error(f"❌ Erro ao transformar a query com LLM: {e}. Usando a pergunta original.")
        return question


@dataclass
class WebSearchResult:
    """Estrutura de dados para um resultado de busca."""
    title: str
    url: str
    snippet: str
    source: str
    direct_answer: Optional[str] = None


class WebSearchTool:
    """Ferramenta otimizada para buscas na web com a API Tavily e cache inteligente."""

    SOURCE_DEFINITIONS = {
        "OFICIAL": {"icon": "🏛️", "domains": ["gov.br", "tcu.gov.br", "mti.mt.gov.br"]},
        "ESPECIALIZADA": {"icon": "📋", "domains": ["iso.org", "cobit.org", "pmi.org", "gartner.com"]},
    }

    def __init__(self, cache_max_size: int = 100, cache_ttl: int = 3600):
        self.config = WebSearchConfig.get_config()
        self.cache = TTLCache(maxsize=cache_max_size, ttl=cache_ttl)
        self.client = None
        
        api_key = os.getenv("TAVILY_API_KEY", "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")

        if api_key:
            self.client = TavilyClient(api_key=api_key)
            logger.info(f"✅ Cliente Tavily inicializado. Cache configurado para {cache_max_size} itens com TTL de {cache_ttl}s.")
        else:
            logger.warning("⚠️ TAVILY_API_KEY não encontrada no ambiente. A busca web estará desativada.")

    def _get_cache_key(self, query: str) -> str:
        return hashlib.md5(query.encode()).hexdigest()

    def _parse_tavily_response(self, response: dict) -> list[WebSearchResult]:
        if not response: return []
        results = []
        if answer := response.get("answer"):
            results.append(WebSearchResult("Resposta Resumida (Tavily)", "", answer, "tavily_answer", answer))
        for item in response.get("results", []):
            results.append(WebSearchResult(item.get("title", "Sem título"), item.get("url", ""), item.get("content", ""), "tavily_source"))
        return results

    def search_with_tavily(self, query: str, num_results: int = 5) -> list[WebSearchResult]:
        if not self.client:
            logger.warning("Cliente Tavily não inicializado. Pulando busca.")
            return []
        cache_key = self._get_cache_key(query)
        if cache_key in self.cache:
            logger.debug(f"✅ Resultado encontrado no cache para: {query[:50]}...")
            return self.cache[cache_key][:num_results]
        try:
            logger.info(f"Buscando com Tavily (SYNC): {query[:100]}...")
            response = self.client.search(query=query, search_depth="advanced", include_answer=True, max_results=num_results)
            results = self._parse_tavily_response(response)
            if results: self.cache[cache_key] = results
            return results
        except Exception as e:
            logger.error(f"❌ Erro na busca síncrona com Tavily: {e}")
            return []

    async def async_search_with_tavily(self, query: str, num_results: int = 5) -> list[WebSearchResult]:
        if not self.client:
            logger.warning("Cliente Tavily não inicializado. Pulando busca assíncrona.")
            return []
        cache_key = self._get_cache_key(query)
        if cache_key in self.cache:
            logger.debug(f"✅ Resultado encontrado no cache para: {query[:50]}...")
            return self.cache[cache_key][:num_results]
        try:
            logger.info(f"Buscando com Tavily (ASYNC): {query[:100]}...")
            response = await self.client.asearch(query=query, search_depth="advanced", include_answer=True, max_results=num_results)
            results = self._parse_tavily_response(response)
            if results: self.cache[cache_key] = results
            return results
        except Exception as e:
            logger.error(f"❌ Erro na busca assíncrona com Tavily: {e}")
            return []
    
    def search(self, query: str, num_results: int = None) -> list[WebSearchResult]:
        num_results = num_results or self.config.get("num_results", 5)
        return self.search_with_tavily(query, num_results)

    def format_results_for_context(self, results: list[WebSearchResult]) -> str:
        """Formata os resultados para serem injetados no contexto da IA."""
        if not results: return "Nenhuma informação relevante encontrada na web para esta consulta."
        
        answer_section = ""
        if results and results[0].direct_answer:
            answer = results.pop(0)
            answer_section = f"### 💡 **RESPOSTA DIRETA DA WEB (via Tavily)**\n{answer.direct_answer}\n"
            
        source_texts = []
        for i, result in enumerate(results[:4], 1):
            source_type, source_icon = "Fonte", "🔗"
            for type_name, definition in self.SOURCE_DEFINITIONS.items():
                if any(domain in result.url.lower() for domain in definition["domains"]):
                    source_type, source_icon = f"Fonte {type_name.title()}", definition["icon"]
                    break
            snippet = result.snippet
            limited_content = f"{snippet[:500]}..." if len(snippet) > 500 else snippet
            source_texts.append(f"**{source_icon} {source_type} {i}:** {result.title}\n**🌐 URL:** {result.url}\n**📝 Conteúdo Relevante:** {limited_content}\n")
            
        sources_section = f"### 📚 **FONTES CONSULTADAS**\n" + "\n".join(source_texts) if source_texts else ""
        
        # Este é o prompt CORRETO para este local
        instructions = """
**📋 Instruções para a IA:**
- A resposta e as fontes acima foram fornecidas pela busca web.
- Use a "Resposta Direta" como um resumo de alta qualidade.
- Utilize o "Conteúdo Relevante" das fontes para aprofundar detalhes se necessário.
- Combine esta análise com os dados internos da MTI para uma resposta completa, priorizando sempre os dados internos em caso de conflito.
"""
        return "\n".join(filter(None, [answer_section, sources_section, instructions]))


_tool_instance = None
def get_web_search_tool() -> WebSearchTool:
    global _tool_instance
    if _tool_instance is None: _tool_instance = WebSearchTool()
    return _tool_instance

def search_web_and_format(query: str, num_results: int = None) -> str:
    tool = get_web_search_tool()
    results = tool.search(query, num_results)
    return tool.format_results_for_context(results)

async def async_search_web_and_format(query: str, num_results: int = None) -> str:
    tool = get_web_search_tool()
    results = await tool.async_search_with_tavily(query, num_results)
    return tool.format_results_for_context(results)

def should_use_web_search(question: str) -> bool:
    lower_question = question.lower()
    if any(keyword in lower_question for keyword in SEARCH_KEYWORDS) or "http" in lower_question:
        logger.info("✅ Ativação da busca web por palavra-chave explícita ou link.")
        return True
    logger.info("ℹ️ Nenhuma palavra-chave de busca web encontrada. Usando apenas contexto interno.")
    return False

def enhance_context_with_web_search(
    original_context: str, original_question: str, web_results_count: int = 4
) -> str:
    """Enriquece um contexto existente com resultados de busca web síncrona."""
    try:
        tool = get_web_search_tool()
        if not tool.client:
            logger.warning("⚠️ Cliente Tavily não configurado. Pulando enriquecimento com busca web.")
            return original_context
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar a ferramenta de busca: {e}. Mantendo contexto original.")
        return original_context

    # Transforma a pergunta original em uma query de busca otimizada
    search_query = _transform_query_for_web_search(original_question)
    
    logger.info(f"🚀 Iniciando busca web (Tavily) para query otimizada: '{search_query}'...")
    
    user_link_content = process_user_links(original_question)
    web_content = search_web_and_format(search_query, web_results_count)

    if web_content.startswith("Nenhuma informação") and not user_link_content:
        logger.warning("⚠️ Nenhum resultado encontrado na web - mantendo contexto original")
        return original_context

    final_content = []
    if web_content and not web_content.startswith("Nenhuma informação"):
        final_content.append(web_content)
    if user_link_content:
        final_content.append(f"### 🔗 **CONTEÚDO DOS LINKS DO USUÁRIO**\n{user_link_content}")
        
    if not final_content:
        return original_context
        
    enhanced_context = f"{original_context}\n\n" + "\n\n".join(final_content)
    logger.info(f"✅ Contexto enriquecido com busca web. Tamanho final: {len(enhanced_context)} caracteres.")
    return enhanced_context