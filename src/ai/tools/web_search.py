from dataclasses import dataclass
from typing import List, Optional

import requests

from ..logging_config import get_tools_logger
from .config import WebSearchConfig

logger = get_tools_logger()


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

    def _process_query_for_search(self, query: str) -> str:
        """
        Processa a query para extrair termos mais específicos para busca.
        """
        term_mapping = {
            "uggov": "Unidade de Gestão de Governança MTI",
            "dafi": "Diretoria de Administração e Finanças MTI", 
            "mti": "Empresa Mato-grossense de tecnologia da informação",
            "governança": "governança pública tecnologia",
            "gestão": "gestão pública tecnologia",
            "lgpd": "LGPD Lei Geral de Proteção de Dados",
            "iso": "ISO 27001 segurança da informação",
            "cobit": "COBIT governança TI",
            "itil": "ITIL gestão serviços TI",
            "agile": "metodologia ágil gestão projetos",
            "scrum": "Scrum metodologia ágil",
        }
        
        query_lower = query.lower()
        
        processed_query = query
        for term, replacement in term_mapping.items():
            if term in query_lower:
                processed_query = processed_query.replace(term, replacement)
                processed_query = processed_query.replace(term.upper(), replacement)
                processed_query = processed_query.replace(term.title(), replacement)
                break
        
        if processed_query == query:
            common_words = [
                "quero", "que", "você", "me", "retorne", "insights", "valiosos", 
                "sobre", "busque", "na", "web", "informações", "relevantes",
                "por", "favor", "ajude", "explique", "analise", "compare"
            ]
            
            words = query.split()
            relevant_words = [word for word in words if word.lower() not in common_words]
            
            if relevant_words:
                processed_query = " ".join(relevant_words[:5])
        
        if "mti" not in processed_query.lower() and "ministério" not in processed_query.lower():
            processed_query += " MTI"
        
        logger.debug(f"Query processada: '{query}' -> '{processed_query}'")
        return processed_query

    def _filter_results_by_allowed_sites(
        self, results: List[WebSearchResult]
    ) -> List[WebSearchResult]:
        """
        Retorna todos os resultados sem filtro - IA livre para escolher.
        """
        logger.debug(f"IA livre para escolher - {len(results)} resultados disponíveis")
        return results

    def search_google_serper(
        self, query: str, num_results: int = 5
    ) -> List[WebSearchResult]:
        """
        Busca usando Serper API (Google Search).
        Requer API key do Serper.dev
        """
        if not self.api_key:
            logger.warning("SERPER_API_KEY não configurada. Pulando busca na web.")
            return []

        try:
            processed_query = self._process_query_for_search(query)
            logger.info(f"Iniciando busca Serper - Query original: {query[:100]}...")
            logger.info(f"Query processada: {processed_query}")

            url = "https://google.serper.dev/search"
            payload = {"q": processed_query, "num": num_results, "gl": "br", "hl": "pt"}

            response = self.session.post(
                url, json=payload, headers={"X-API-KEY": self.api_key}
            )
            response.raise_for_status()

            data = response.json()
            results = []

            if "organic" in data:
                for item in data["organic"][:num_results]:
                    result = WebSearchResult(
                        title=item.get("title", ""),
                        url=item.get("link", ""),
                        snippet=item.get("snippet", ""),
                        source="serper",
                    )
                    results.append(result)

            logger.info(
                f"Busca Serper concluída - {len(results)} resultados encontrados"
            )
            return results

        except Exception as e:
            logger.error(f"Erro na busca Serper: {e}")
            return []

    def search_duckduckgo(
        self, query: str, num_results: int = 5
    ) -> List[WebSearchResult]:
        """
        Busca usando DuckDuckGo (gratuito, sem API key).
        """
        try:
            processed_query = self._process_query_for_search(query)
            logger.info(f"Busca DuckDuckGo - Query original: {query[:100]}...")
            logger.info(f"Query processada: {processed_query}")

            url = "https://api.duckduckgo.com/"
            params = {
                "q": processed_query,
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
            logger.warning(f"Provedor '{provider}' não reconhecido. Usando DuckDuckGo.")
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
    Enriquece o contexto com informações da web.

    Args:
        original_context: Contexto original
        question: Pergunta do usuário
        use_web_search: Se deve usar busca na web
        web_results_count: Número de resultados da web

    Returns:
        Contexto enriquecido com informações da web
    """
    if not use_web_search:
        return original_context

    logger.info(
        f"Iniciando busca na web para enriquecer contexto - Pergunta: {question[:100]}... - Contexto original: {len(original_context)} caracteres"
    )

    detailed_process = []
    detailed_process.append("🌐 **PROCESSO DE BUSCA NA WEB**")
    detailed_process.append("=" * 50)

    detailed_process.append(f"\n📝 **PASSO 1: ANÁLISE DA PERGUNTA**")
    detailed_process.append(f"Pergunta: '{question}'")
    detailed_process.append("Análise: Identificando termos de busca relevantes...")

    detailed_process.append(f"\n🔍 **PASSO 2: PREPARAÇÃO DA BUSCA**")
    detailed_process.append("Configurando parâmetros de busca...")
    detailed_process.append(f"- Número de resultados: {web_results_count or 3}")
    detailed_process.append("- Provedor: Automático (Serper -> DuckDuckGo)")
    detailed_process.append("- Região: Brasil")
    detailed_process.append("- Idioma: Português")

    try:
        tool = create_web_search_tool()
        detailed_process.append(f"\n✅ **PASSO 3: EXECUTANDO BUSCA**")
        detailed_process.append("Conectando com provedores de busca...")

        results = tool.search(question, num_results=web_results_count or 3)

        if results:
            detailed_process.append(f"\n📊 **PASSO 4: RESULTADOS ENCONTRADOS**")
            detailed_process.append(f"Total de resultados: {len(results)}")

            for i, result in enumerate(results, 1):
                detailed_process.append(f"\n**Resultado {i}:**")
                detailed_process.append(f"- Título: {result.title}")
                detailed_process.append(f"- URL: {result.url}")
                detailed_process.append(f"- Fonte: {result.source}")
                detailed_process.append(f"- Snippet: {result.snippet[:100]}...")

            detailed_process.append(f"\n📝 **PASSO 5: FORMATAÇÃO DOS RESULTADOS**")
            detailed_process.append(
                "Convertendo resultados para formato de contexto..."
            )

            formatted_results = tool.format_results_for_context(results)

            detailed_process.append(f"\n✅ **PASSO 6: CONTEXTO ENRIQUECIDO**")
            detailed_process.append(
                "Combinando contexto original com informações da web..."
            )
            detailed_process.append(
                f"- Contexto original: {len(original_context)} caracteres"
            )
            detailed_process.append(
                f"- Informações da web: {len(formatted_results)} caracteres"
            )

            enhanced_context = f"{original_context}\n\n🌐 **INFORMAÇÕES ATUALIZADAS DA WEB:**\n{formatted_results}"

            detailed_process.append(f"\n🎯 **RESULTADO FINAL**")
            detailed_process.append(
                f"Contexto enriquecido com {len(results)} fontes da web."
            )
            detailed_process.append("Informações atualizadas integradas ao contexto.")

        else:
            detailed_process.append(f"\n⚠️ **PASSO 4: NENHUM RESULTADO ENCONTRADO**")
            detailed_process.append("Nenhum resultado relevante encontrado na web.")
            detailed_process.append("Mantendo apenas o contexto original.")

            enhanced_context = original_context

    except Exception as e:
        detailed_process.append(f"\n❌ **ERRO NA BUSCA**")
        detailed_process.append(f"Erro: {str(e)}")
        detailed_process.append("Mantendo apenas o contexto original.")

        enhanced_context = original_context

    detailed_process_text = "\n".join(detailed_process)

    final_context = f"""
{detailed_process_text}

---

{enhanced_context}
"""

    logger.info("Busca na web concluída - Contexto enriquecido")
    return final_context
