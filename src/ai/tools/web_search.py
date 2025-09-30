import hashlib
import os
import re
import time
from dataclasses import dataclass
from typing import List, Optional

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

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

        # Remove scripts, styles e outros elementos desnecessários
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()

        # Extrai texto limpo
        text = soup.get_text()

        # Limpa espaços em branco extras
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = " ".join(chunk for chunk in chunks if chunk)

        return text[:5000]  # Limita a 5000 caracteres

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
        logger.info(f"📥 Buscando conteúdo de: {url}")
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
    title: str
    url: str
    snippet: str
    source: str


class WebSearchTool:
    def __init__(self, api_key: Optional[str] = None):
        self.config = WebSearchConfig.get_config()
        self.api_key = api_key or self.config["serper_api_key"]
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
        )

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

        if len(_search_cache) > _cache_max_size:
            sorted_items = sorted(
                _search_cache.items(), key=lambda x: x[1]["timestamp"]
            )
            items_to_remove = len(_search_cache) - _cache_max_size
            for i in range(items_to_remove):
                del _search_cache[sorted_items[i][0]]

        if expired_keys or len(_search_cache) > _cache_max_size:
            logger.debug(
                f"🧹 Cache limpo: {len(expired_keys)} entradas expiradas removidas, "
                f"tamanho atual: {len(_search_cache)}"
            )

    def _process_query_for_search(self, query: str) -> str:
        mti_context_keywords = {
            "mti": "Empresa Mato-grossense de tecnologia da informação",
            "uggov": "Unidade de Gestão de Governança MTI",
            "dtic": "Diretoria de Tecnologia da Informação e Comunicação",
            "drc": "Diretoria de Relacionamento com Cliente",
            "unijur": "Unidade Jurídica MTI",
            "unicrs": "Unidade de Crédito MTI",
            "ugpro": "Unidade de Projetos MTI",
            "ouvidoria": "Ouvidoria MTI",
            "asscom": "Assessoria de Comunicação MTI",
            "unisici": "Unidade de Segurança da Informação e Continuidade",
            "ugsti": "Unidade de Gestão de Sistemas e Tecnologia da Informação",
            "ugiti": "Unidade de Gestão de Infraestrutura e Tecnologia da Informação",
            "ugsdg": "Unidade de Gestão de Sistemas de Gestão",
            "uggdc": "Unidade de Gestão de Governança de Dados e Conhecimento",
            "uggdi": "Unidade de Gestão de Governança Digital e Inovação",
            "ugarq": "Unidade de Gestão de Arquitetura",
            "dirc": "Diretoria de Relacionamento com Cliente",
            "ugven": "Unidade de Gestão de Vendas",
            "ugepv": "Unidade de Gestão de Projetos e Vendas",
            "ugenp": "Unidade de Gestão de Negócios e Projetos",
            "ugoff": "Unidade de Gestão de Ofertas",
            "ugadm": "Unidade de Gestão Administrativa",
            "ugpes": "Unidade de Gestão de Pessoas",
            "ugaco": "Unidade de Gestão de Acompanhamento",
        }

        governance_keywords = {
            "governança": "governança pública tecnologia informação",
            "iesgo": "iESGo TCU governança pública",
            "imgg": "IMGG Instrumento Maturidade Governança Gestão",
            "compliance": "compliance regulamentação setor público",
            "auditoria": "auditoria TI setor público",
            "riscos": "gestão riscos TI setor público",
            "continuidade": "continuidade negócios TI setor público",
            "lgpd": "LGPD Lei Geral Proteção Dados 2024",
            "iso": "ISO 27001 segurança informação setor público",
            "cobit": "COBIT governança TI setor público",
            "itil": "ITIL gestão serviços TI setor público",
            "agile": "metodologia ágil gestão projetos setor público",
            "scrum": "Scrum metodologia ágil setor público",
            "bpm": "BPM Business Process Management setor público",
            "kpi": "KPI indicadores performance setor público",
            "incidentes": "gestão incidentes TI setor público",
            "mudanças": "gestão mudanças TI setor público",
            "projetos": "gestão projetos TI setor público",
            "estratégia": "estratégia TI setor público",
            "planejamento": "planejamento estratégico TI setor público",
            "indicadores": "indicadores performance TI setor público",
            "processos": "processos TI setor público",
            "frameworks": "frameworks governança TI setor público",
        }

        query_lower = query.lower()
        processed_query = query

        mti_context_found = False
        for term, replacement in mti_context_keywords.items():
            if term in query_lower:
                processed_query = processed_query.replace(term, replacement)
                processed_query = processed_query.replace(term.upper(), replacement)
                processed_query = processed_query.replace(term.title(), replacement)
                mti_context_found = True
                break

        governance_context_found = False
        for term, replacement in governance_keywords.items():
            if term in query_lower:
                processed_query = processed_query.replace(term, replacement)
                processed_query = processed_query.replace(term.upper(), replacement)
                processed_query = processed_query.replace(term.title(), replacement)
                governance_context_found = True
                break

        if not mti_context_found and not governance_context_found:
            common_words = [
                "quero",
                "que",
                "você",
                "me",
                "retorne",
                "insights",
                "valores",
                "sobre",
                "busque",
                "na",
                "web",
                "informações",
                "relevantes",
                "por",
                "favor",
                "ajude",
                "explique",
                "analise",
                "compare",
                "dados",
                "internos",
                "documentos",
                "empresa",
                "organização",
                "como",
                "qual",
                "quais",
                "onde",
                "quando",
                "porque",
                "por que",
            ]

            words = processed_query.split()
            relevant_words = [
                word
                for word in words
                if word.lower() not in common_words and len(word) > 2
            ]

            if relevant_words:
                processed_query = " ".join(relevant_words[:10])

        if not mti_context_found:
            processed_query += " setor público tecnologia informação governo"

        if not governance_context_found and any(
            word in query_lower
            for word in ["governança", "gestão", "processos", "estratégia"]
        ):
            processed_query += " governança pública"

        processed_query = " ".join(processed_query.split())

        logger.debug(f"Query processada: '{query}' -> '{processed_query}'")
        return processed_query

    def _filter_results_by_allowed_sites(
        self, results: List[WebSearchResult]
    ) -> List[WebSearchResult]:
        logger.debug(f"IA livre para escolher - {len(results)} resultados disponíveis")
        return results

    def _evaluate_relevance(self, result: WebSearchResult, query: str) -> float:
        query_lower = query.lower()
        title_lower = result.title.lower()
        snippet_lower = result.snippet.lower()

        relevance_score = 0.0

        mti_keywords = [
            "mti",
            "mato-grossense",
            "tecnologia",
            "informação",
            "governo",
            "público",
            "conselhos",
            "dtic",
            "dirc",
            "gadp",
            "dafi",
            "lgpd",
            "transparencia",
            "organizacional",
            "diretores",
            "orgão público",
            "gestão",
            "governança",
            "pta",
            "padrões",
            "riscos",
            "iniciativas",
            "indicadores",
            "objetivos estratégicos",
            "dados",
            "serviços",
            "estrutura organizacional",
            "unidades",
            "estrutura de governança",
            "servicenow",
        ]

        governance_keywords = [
            "governança",
            "iesgo",
            "imgg",
            "compliance",
            "auditoria",
            "riscos",
            "continuidade",
            "lgpd",
            "iso",
            "cobit",
            "itil",
            "agile",
            "scrum",
            "bpm",
            "kpi",
            "incidentes",
            "mudanças",
            "projetos",
            "estratégia",
            "planejamento",
            "indicadores",
            "processos",
            "frameworks",
            "gestão",
            "maturidade",
        ]

        query_words = set(query_lower.split())

        for keyword in mti_keywords + governance_keywords:
            if keyword in query_lower:
                if keyword in title_lower:
                    relevance_score += 3.0
                if keyword in snippet_lower:
                    relevance_score += 2.0

        title_words = set(title_lower.split())
        snippet_words = set(snippet_lower.split())

        word_overlap_title = len(query_words.intersection(title_words))
        word_overlap_snippet = len(query_words.intersection(snippet_words))

        relevance_score += word_overlap_title * 2.0
        relevance_score += word_overlap_snippet * 1.0

        if any(
            domain in result.url.lower()
            for domain in ["gov.br", "tcu.gov.br", "iso.org", "itil.org", "cobit.org"]
        ):
            relevance_score += 1.5

        if len(result.snippet) > 50:
            relevance_score += 0.5

        return relevance_score

    def _filter_relevant_results(
        self, results: List[WebSearchResult], query: str, min_relevance: float = 2.0
    ) -> List[WebSearchResult]:
        relevant_results = []

        for result in results:
            relevance_score = self._evaluate_relevance(result, query)
            if relevance_score >= min_relevance:
                relevant_results.append((result, relevance_score))

        relevant_results.sort(key=lambda x: x[1], reverse=True)

        logger.info(
            f"Filtrados {len(relevant_results)} resultados relevantes de {len(results)} encontrados"
        )

        return [result for result, score in relevant_results[:4]]

    def search_google_serper(
        self, query: str, num_results: int = 5
    ) -> List[WebSearchResult]:
        if not self.api_key:
            logger.warning("SERPER_API_KEY não configurada. Pulando busca na web.")
            return []

        cached_results = self._get_from_cache(query, "serper")
        if cached_results:
            return cached_results[:num_results]

        try:
            processed_query = self._process_query_for_search(query)
            logger.info(f"Iniciando busca Serper - Query original: {query[:100]}...")
            logger.info(f"Query processada: {processed_query}")

            url = os.getenv("SERPER_API_URL", "https://google.serper.dev/search")

            payload = {
                "q": processed_query,
                "num": 8,
                "gl": "br",
                "hl": "pt",
                "type": "search",
                "safe": "active",
                "tbs": "qdr:y",
                "engine": "google",
            }

            headers = {"X-API-KEY": self.api_key, "Content-Type": "application/json"}

            response = self.session.post(url, json=payload, headers=headers, timeout=10)

            if response.status_code == 401:
                logger.error("❌ API key do Serper inválida ou expirada")
                return []
            elif response.status_code == 429:
                logger.error("❌ Rate limit excedido para Serper API")
                return []
            elif response.status_code != 200:
                logger.error(
                    f"❌ Erro na API Serper: {response.status_code} - {response.text}"
                )
                return []

            response.raise_for_status()
            data = response.json()
            results = []

            if "organic" in data and data["organic"]:
                for item in data["organic"]:
                    result = WebSearchResult(
                        title=item.get("title", ""),
                        url=item.get("link", ""),
                        snippet=item.get("snippet", ""),
                        source="serper",
                    )
                    results.append(result)
                logger.debug(f"✅ {len(results)} resultados orgânicos encontrados")

            if "knowledgeGraph" in data and data["knowledgeGraph"]:
                kg = data["knowledgeGraph"]
                if kg.get("title") and kg.get("description"):
                    results.insert(
                        0,
                        WebSearchResult(
                            title=kg.get("title", ""),
                            url=kg.get("link", ""),
                            snippet=kg.get("description", ""),
                            source="serper_knowledge",
                        ),
                    )
                    logger.debug("✅ Resultado do Knowledge Graph adicionado")

            if "news" in data and data["news"]:
                for item in data["news"][:2]:
                    result = WebSearchResult(
                        title=item.get("title", ""),
                        url=item.get("link", ""),
                        snippet=item.get("snippet", ""),
                        source="serper_news",
                    )
                    results.append(result)
                logger.debug(
                    f"✅ {len(data['news'])} resultados de notícias adicionados"
                )

            filtered_results = self._filter_results_by_allowed_sites(results)
            relevant_results = self._filter_relevant_results(filtered_results, query)

            if relevant_results:
                self._save_to_cache(query, "serper", relevant_results)

            logger.info(
                f"Busca Serper concluída - {len(relevant_results)} resultados relevantes de {len(results)} encontrados"
            )
            return relevant_results[:num_results]

        except requests.exceptions.Timeout:
            logger.error("❌ Timeout na busca Serper")
            return []
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro de rede na busca Serper: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Erro inesperado na busca Serper: {e}")
            return []

    def search_duckduckgo(
        self, query: str, num_results: int = 5
    ) -> List[WebSearchResult]:
        cached_results = self._get_from_cache(query, "duckduckgo")
        if cached_results:
            return cached_results[:num_results]

        try:
            processed_query = self._process_query_for_search(query)
            logger.info(f"Busca DuckDuckGo - Query original: {query[:100]}...")
            logger.info(f"Query processada: {processed_query}")

            url = os.getenv("DUCKDUCKGO_API_URL", "https://api.duckduckgo.com/")
            params = {
                "q": processed_query,
                "format": "json",
                "no_html": "1",
                "skip_disambig": "1",
            }

            response = self.session.get(url, params=params, timeout=10)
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

            self._save_to_cache(query, "duckduckgo", results)

            logger.info(
                f"Busca DuckDuckGo concluída - {len(results)} resultados encontrados"
            )
            return results[:num_results]

        except Exception as e:
            logger.error(f"Erro na busca DuckDuckGo: {e}")
            return []

    def search(
        self, query: str, num_results: int = None, provider: str = None
    ) -> List[WebSearchResult]:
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
            logger.warning(f"Provedor '{provider}' não reconhecido. Usando DuckDuckGo.")
            results = self.search_duckduckgo(query, num_results)

        return results[:num_results]

    def format_results_for_context(self, results: List[WebSearchResult]) -> str:
        if not results:
            return "Nenhuma informação relevante encontrada na web para esta consulta."

        formatted_results = []
        formatted_results.append("### 🔍 **INFORMAÇÕES RELEVANTES DA WEB**\n")

        # LIMITAÇÃO: Máximo 4 resultados para economizar tokens
        limited_results = results[:4]

        for i, result in enumerate(limited_results, 1):
            url_lower = result.url.lower()

            if any(
                domain in url_lower
                for domain in ["gov.br", "tcu.gov.br", "planejamento.gov.br"]
            ):
                source_icon = "🏛️"
                source_type = "Fonte Oficial"
            elif any(
                domain in url_lower
                for domain in ["iso.org", "itil.org", "cobit.org", "pmi.org"]
            ):
                source_icon = "📋"
                source_type = "Padrão Internacional"
            elif any(
                domain in url_lower
                for domain in ["wikipedia.org", "academia.edu", "researchgate.net"]
            ):
                source_icon = "📚"
                source_type = "Fonte Acadêmica"
            elif any(
                domain in url_lower
                for domain in ["gartner.com", "forrester.com", "mckinsey.com"]
            ):
                source_icon = "💼"
                source_type = "Fonte Consultoria"
            else:
                source_icon = "🔗"
                source_type = "Fonte Complementar"

            # LIMITAÇÃO: Snippet máximo 400 caracteres
            limited_snippet = (
                result.snippet[:400] + "..."
                if len(result.snippet) > 400
                else result.snippet
            )

            formatted_results.append(
                f"**{source_icon} {source_type} {i}:** {result.title}\n"
                f"**🌐 URL:** {result.url}\n"
                f"**📝 Resumo:** {limited_snippet}\n"
            )

        result_text = f"""
### 🔍 **INFORMAÇÕES RELEVANTES DA WEB**

{formatted_results}

**📋 Instruções para a IA:**
- Avalie a qualidade e confiabilidade das fontes
- Use estas informações como complemento aos dados internos da MTI
- Cite as fontes quando usar informações da web
- Priorize sempre os dados internos da MTI em caso de conflito
"""

        return result_text


def create_web_search_tool() -> WebSearchTool:
    return WebSearchTool()


def search_web_and_format(query: str, num_results: int = None) -> str:
    logger.debug(
        f"search_web_and_format chamado - query: {query[:100]}... - num_results: {num_results}"
    )

    tool = create_web_search_tool()
    logger.debug("WebSearchTool criada")

    results = tool.search(query, num_results or WebSearchConfig.DEFAULT_NUM_RESULTS)
    logger.info(f"Busca executada. Resultados encontrados: {len(results)}")

    formatted_result = tool.format_results_for_context(results)
    logger.debug(f"Resultados formatados. Tamanho: {len(formatted_result)} caracteres")

    return formatted_result


def should_use_web_search(question: str) -> bool:
    return WebSearchConfig.should_use_web_search(question)


def enhance_context_with_web_search(
    original_context: str, original_question: str, web_results_count: int = 4
) -> str:
    if not original_context:
        logger.warning("⚠️ Contexto original vazio - retornando contexto original")
        return original_context

    logger.info(
        f"🚀 INICIANDO BUSCA WEB - Pergunta: {original_question[:100]}... - Contexto original: {len(original_context)} caracteres"
    )

    # Processa links enviados pelo usuário
    user_link_content = process_user_links(original_question)

    tool = WebSearchTool()
    web_results = tool.search(original_question, web_results_count)

    if not web_results and not user_link_content:
        logger.warning(
            "⚠️ Nenhum resultado encontrado na web - mantendo contexto original"
        )
        return original_context

    # Combina resultados da web com links do usuário
    combined_web_content = ""

    if web_results:
        web_content = tool.format_results_for_context(web_results)
        combined_web_content += web_content

    if user_link_content:
        if combined_web_content:
            combined_web_content += "\n\n"
        combined_web_content += f"""
### 🔗 **CONTEÚDO DOS LINKS ENVIADOS PELO USUÁRIO**

{user_link_content}

**📋 Instruções para a IA:**
- Analise o conteúdo dos links enviados pelo usuário
- Use estas informações para complementar sua resposta
- Cite os links quando usar informações deles
- Combine com os dados internos da MTI
"""

    enhanced_context = f"""
{original_context}

{combined_web_content}
"""

    logger.info(f"✅ Contexto com web search: {len(enhanced_context)} caracteres")
    return enhanced_context
