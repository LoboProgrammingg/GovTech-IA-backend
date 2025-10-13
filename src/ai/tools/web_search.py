import os
import re
from dataclasses import dataclass
from typing import List, Optional

import requests
from bs4 import BeautifulSoup
from cachetools import TTLCache
from dotenv import load_dotenv
from tavily import TavilyClient

# NOVO: Importações para o Google Drive
from langchain_community.document_loaders import GoogleDriveLoader

from ..logging_config import get_tools_logger
from .config import WebSearchConfig

load_dotenv()
logger = get_tools_logger()

url_content_cache = TTLCache(maxsize=128, ttl=3600)


def extract_urls_from_text(text: str) -> List[str]:
    """Extrai URLs do texto usando regex."""
    url_pattern = r"https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?"
    return re.findall(url_pattern, text)


def fetch_google_drive_content(url: str) -> Optional[str]:
    """
    Busca o conteúdo de uma URL do Google Drive (arquivo или pasta) usando LangChain.
    Primeiro, tenta a autenticação via GOOGLE_APPLICATION_CREDENTIALS.
    Se falhar, usa um arquivo de fallback em 'config/ai/agent-leitor-drive.json'.
    """
    if url in url_content_cache:
        logger.info(f"CACHE HIT (Google Drive): Retornando do cache para {url}")
        return url_content_cache[url]

    logger.info(f"CACHE MISS (Google Drive): Acessando conteúdo de {url}")
    try:
        match = re.search(r'/(?:folders|file/d)/([a-zA-Z0-9_-]+)', url)
        
        if not match:
            logger.error(f"❌ Não foi possível extrair um ID de arquivo/pasta da URL: {url}")
            return "Formato de URL do Google Drive inválido. Use o link completo do arquivo ou da pasta."
        
        target_id = match.group(1)
        logger.info(f"🔎 ID extraído da URL: {target_id}")
                
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        if credentials_path:
            logger.info("✅ Credenciais encontradas via variável de ambiente 'GOOGLE_APPLICATION_CREDENTIALS'.")
        else:
            logger.warning("⚠️ Variável 'GOOGLE_APPLICATION_CREDENTIALS' não encontrada. Tentando fallback...")
            fallback_path = "config/ai/agent-leitor-drive.json"
            
            if os.path.exists(fallback_path):
                credentials_path = fallback_path
                logger.info(f"✅ Credencial de fallback encontrada e carregada de: {credentials_path}")
            else:
                logger.error("❌ Credenciais não encontradas na variável de ambiente nem no caminho de fallback.")
                return "Erro de configuração: As credenciais do Google não foram encontradas no ambiente."

        is_folder = "folders" in url
        if is_folder:
            logger.info(f"🔗 Detectado link de PASTA. A busca será recursiva.")
            loader = GoogleDriveLoader(
                folder_id=target_id,
                recursive=True,
                service_account_key=credentials_path 
            )
        else:
            logger.info(f"📄 Detectado link de ARQUIVO. A busca será direta (não recursiva).")
            loader = GoogleDriveLoader(
                document_ids=[target_id],
                recursive=False,
                service_account_key=credentials_path
            )

        logger.info(f"Carregando documentos do Drive com ID: {target_id}...")
        docs = loader.load()

        if not docs:
            logger.warning(f"⚠️ Nenhum documento encontrado ou acessível em {url}. Verifique o compartilhamento.")
            return "Nenhum conteúdo encontrado. Verifique se o link está correto e se foi compartilhado com o e-mail da conta de serviço."

        content_parts = []
        for doc in docs:
            source_name = doc.metadata.get("source", "Origem desconhecida").split('/')[-1]
            content_parts.append(f"--- INÍCIO DO DOCUMENTO: {source_name} ---\n\n{doc.page_content}")
        
        content = "\n\n--- FIM DO DOCUMENTO ---\n\n".join(content_parts)
        
        limited_content = content[:20000] 
        url_content_cache[url] = limited_content
        logger.info(f"✅ Conteúdo de {len(docs)} arquivo(s) do Google Drive carregado com sucesso.")
        return limited_content

    except Exception as e:
        logger.error(f"❌ Erro ao buscar conteúdo do Google Drive {url}: {e}", exc_info=True)
        url_content_cache[url] = None
        return f"Não foi possível acessar o conteúdo do Google Drive. Verifique as permissões de compartilhamento e a validade das credenciais. Detalhe do Erro: {e}"


def fetch_url_content(url: str, timeout: int = 10) -> Optional[str]:
    """Busca o conteúdo de uma URL pública, com cache."""
    if url in url_content_cache:
        logger.info(f"CACHE HIT (URL Content): Retornando do cache para {url}")
        return url_content_cache[url]

    logger.info(f"CACHE MISS (URL Content): Baixando conteúdo de {url}")
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, "html.parser")
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.decompose()
            
        text = soup.get_text(separator=" ", strip=True)
        content = text[:5000]
        url_content_cache[url] = content
        return content
        
    except Exception as e:
        logger.error(f"❌ Erro ao buscar conteúdo da URL {url}: {e}")
        url_content_cache[url] = None
        return None


def process_user_links(question: str) -> str:
    """
    Processa links na pergunta do usuário, roteando para o handler apropriado
    (Google Drive ou Web Padrão).
    """
    urls = extract_urls_from_text(question)
    if not urls:
        return ""
    
    logger.info(f"🔗 Links encontrados na pergunta: {urls}")
    link_contents = []
    
    for url in urls:
        content = None
        if "drive.google.com" in url:
            logger.info(f"Detectado link do Google Drive. Usando o loader apropriado: {url}")
            content = fetch_google_drive_content(url)
        else:
            logger.info(f"Detectado link da web padrão. Usando o fetcher padrão: {url}")
            content = fetch_url_content(url)
            
        if content:
            link_contents.append(f"**Conteúdo de {url}:**\n{content}")
        else:
            link_contents.append(f"**Link {url}:** Não foi possível acessar o conteúdo")
            
    return "\n\n".join(link_contents) if link_contents else ""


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
        self.api_key = os.getenv("TAVILY_API_KEY", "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")
        self.tavily_cache = TTLCache(maxsize=100, ttl=3600)

        if not self.api_key:
            logger.error("TAVILY_API_KEY não encontrada no ambiente.")
            self.client = None
        else:
            self.client = TavilyClient(api_key=self.api_key)

    def search_with_tavily(self, query: str, num_results: int = 8) -> List[WebSearchResult]:
        """Executa uma busca síncrona otimizada usando a API do Tavily com cache."""
        if not self.client:
            logger.warning("Cliente Tavily não inicializado. Pulando busca.")
            return []

        if query in self.tavily_cache:
            logger.debug(f"✅ Resultado encontrado no cache (Tavily): {query[:50]}...")
            return self.tavily_cache[query][:num_results]

        try:
            logger.info(f"CACHE MISS (Tavily): Buscando com API: {query[:100]}...")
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
                self.tavily_cache[query] = results

            return results
        except Exception as e:
            logger.error(f"❌ Erro inesperado na busca Tavily: {e}")
            return []

    async def async_search_with_tavily(self, query: str, num_results: int = 8) -> List[WebSearchResult]:
        """Executa uma busca assíncrona otimizada usando a API do Tavily com cache."""
        if not self.client:
            logger.warning("Cliente Tavily não inicializado. Pulando busca.")
            return []

        if query in self.tavily_cache:
            logger.debug(f"✅ Resultado encontrado no cache (Tavily ASYNC): {query[:50]}...")
            return self.tavily_cache[query][:num_results]

        try:
            logger.info(f"CACHE MISS (Tavily ASYNC): Buscando com API: {query[:100]}...")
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
                self.tavily_cache[query] = results

            return results
        except Exception as e:
            logger.error(f"❌ Erro inesperado na busca ASYNC Tavily: {e}")
            return []

    def search(self, query: str, num_results: int = None, provider: str = None) -> List[WebSearchResult]:
        """Método principal de busca síncrona, focado em Tavily."""
        num_results = num_results or self.config.get("num_results", 8)
        return self.search_with_tavily(query, num_results)

    def format_results_for_context(self, results: List[WebSearchResult], num_results_to_format: int = 8) -> str:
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

        for i, result in enumerate(results[:num_results_to_format], 1):
            source_icon = "🔗"
            source_type = "Fonte"
            url_lower = result.url.lower()
            if any(domain in url_lower for domain in ["gov.br", "tcu.gov.br", "mti.mt.gov.br"]):
                source_icon = "🏛️"
                source_type = "Fonte Oficial"
            elif any(domain in url_lower for domain in ["iso.org", "cobit.org", "pmi.org", "gartner.com"]):
                source_icon = "📋"
                source_type = "Fonte Especializada"

            limited_content = (result.snippet[:2000] + "..." if len(result.snippet) > 2000 else result.snippet)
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


def search_web_and_format(query: str, num_results: int = 8) -> str:
    """Função de alto nível síncrona que busca na web e formata o resultado."""
    tool = create_web_search_tool()
    results = tool.search(query, num_results)
    return tool.format_results_for_context(results, num_results_to_format=num_results)


async def async_search_web_and_format(query: str, num_results: int = 8) -> str:
    """Função de alto nível assíncrona que busca na web e formata o resultado."""
    tool = create_web_search_tool()
    results = await tool.async_search_with_tavily(query, num_results)
    return tool.format_results_for_context(results, num_results_to_format=num_results)


def should_use_web_search(question: str) -> bool:
    """Determina se a busca web deve ser acionada para uma dada pergunta."""
    lower_question = question.lower()
    search_keywords = [
        "pesquise na web", "busque na web", "procure na web", "pesquisa web",
        "busca web", "web search", "pesquise sobre", "busque por",
        "encontre na internet", "google", "tavily",
    ]
    if any(keyword in lower_question for keyword in search_keywords):
        logger.info("✅ Ativação da busca web por palavra-chave explícita.")
        return True
    if "http://" in lower_question or "https://" in lower_question:
        logger.info("✅ Ativação da busca web pela presença de um link.")
        return True
    logger.info("ℹ️ Nenhuma palavra-chave de busca web ou link encontrado. Usando apenas contexto interno.")
    return False


def enhance_context_with_web_search(original_context: str, original_question: str, web_results_count: int = 8) -> str:
    """
    Enriquece o contexto com conteúdo de links e busca web, combinando todas as
    fontes e priorizando o link do usuário para evitar alucinações.
    """
    logger.info(f"🚀 INICIANDO ENRIQUECIMENTO DE CONTEXTO - Pergunta: {original_question[:100]}...")
    
    user_link_content = process_user_links(original_question)
    web_content = search_web_and_format(original_question, web_results_count)
    
    has_web_content = web_content != "Nenhuma informação relevante encontrada na web para esta consulta."

    if not user_link_content and not has_web_content:
        logger.warning("⚠️ Nenhum resultado encontrado no link ou na web - mantendo contexto original")
        return original_context

    if user_link_content:
        logger.info("✅ Conteúdo de link de usuário detectado. Combinando com busca web e priorizando.")
        
        final_web_content = ""
        if has_web_content:
            final_web_content = f"""
---
### 🌐 **Resultados da Busca Web (Contexto Adicional)**
{web_content}"""

        prioritized_context = f"""
### ❗ **PRIORIDADE MÁXIMA: FOCO NO CONTEÚDO DO LINK** ❗
**Instrução para a IA:** A sua resposta DEVE ser baseada principalmente no conteúdo extraído do link fornecido pelo usuário. Utilize os resultados da busca web e as informações internas como complemento.

{user_link_content}
{final_web_content}
---
### 📚 Informações Adicionais (Contexto Interno do RAG)
{original_context}
"""
        logger.info(f"✅ Contexto priorizado e combinado criado. Tamanho: {len(prioritized_context)} caracteres.")
        return prioritized_context
    
    else:
        logger.info("ℹ️ Nenhum link de usuário encontrado. Anexando busca web padrão.")
        enhanced_context = f"{original_context}\n\n{web_content}"
        logger.info(f"✅ Contexto com busca web padrão: {len(enhanced_context)} caracteres")
        return enhanced_context
