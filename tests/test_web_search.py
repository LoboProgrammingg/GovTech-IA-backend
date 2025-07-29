"""
Testes para a funcionalidade de busca na web.
"""

from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

from src.ai.tools.config import WebSearchConfig
from src.ai.tools.web_search import (
    WebSearchResult,
    WebSearchTool,
    enhance_context_with_web_search,
    should_use_web_search,
)


class TestWebSearchTool:
    """Testes para a classe WebSearchTool."""

    def test_web_search_tool_initialization(self):
        """Testa a inicialização da ferramenta de busca na web."""
        tool = WebSearchTool()
        assert tool is not None
        assert hasattr(tool, "session")
        assert hasattr(tool, "config")

    @patch("src.ai.tools.web_search.requests.Session")
    def test_search_google_serper_with_api_key(self, mock_session):
        """Testa busca usando Serper API com API key configurada."""
        # Mock da resposta da API
        mock_response = Mock()
        mock_response.json.return_value = {
            "organic": [
                {
                    "title": "Teste de Título",
                    "link": "https://example.com",
                    "snippet": "Snippet de teste",
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_session.return_value.post.return_value = mock_response

        # Mock da API key
        with patch.dict("os.environ", {"SERPER_API_KEY": "test-key"}):
            tool = WebSearchTool()
            results = tool.search_google_serper("teste", 1)

            assert len(results) == 1
            assert results[0].title == "Teste de Título"
            assert results[0].url == "https://example.com"
            assert results[0].source == "google_serper"

    @patch("src.ai.tools.web_search.requests.Session")
    def test_search_google_serper_without_api_key(self, mock_session):
        """Testa busca usando Serper API sem API key."""
        tool = WebSearchTool(api_key=None)
        results = tool.search_google_serper("teste", 1)

        assert len(results) == 0

    @patch("src.ai.tools.web_search.requests.Session")
    def test_search_duckduckgo(self, mock_session):
        """Testa busca usando DuckDuckGo."""
        # Mock da resposta da API
        mock_response = Mock()
        mock_response.json.return_value = {
            "Abstract": "Resumo de teste",
            "AbstractSource": "Fonte de teste",
            "AbstractURL": "https://example.com",
            "RelatedTopics": [
                {"Text": "Tópico relacionado", "FirstURL": "https://related.com"}
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_session.return_value.get.return_value = mock_response

        tool = WebSearchTool()
        results = tool.search_duckduckgo("teste", 2)

        assert len(results) >= 1
        assert any(result.source == "duckduckgo" for result in results)

    def test_format_results_for_context(self):
        """Testa a formatação dos resultados para contexto."""
        tool = WebSearchTool()
        results = [
            WebSearchResult(
                title="Título 1",
                url="https://example1.com",
                snippet="Snippet 1",
                source="test",
            ),
            WebSearchResult(
                title="Título 2",
                url="https://example2.com",
                snippet="Snippet 2",
                source="test",
            ),
        ]

        formatted = tool.format_results_for_context(results)

        assert "Título 1" in formatted
        assert "Título 2" in formatted
        assert "https://example1.com" in formatted
        assert "https://example2.com" in formatted
        assert "Snippet 1" in formatted
        assert "Snippet 2" in formatted


class TestWebSearchFunctions:
    """Testes para as funções utilitárias de busca na web."""

    def test_should_use_web_search_with_keywords(self):
        """Testa se a função identifica corretamente palavras-chave."""
        # Palavras-chave que devem ativar busca na web
        keywords = [
            "Quais são as últimas notícias sobre LGPD?",
            "Como está a legislação atual?",
            "Quais são as tendências atuais em TI?",
            "Há alguma novidade recente sobre proteção de dados?",
            "Como está o mercado de tecnologia hoje?",
            "Quais são as inovações atuais em IA?",
        ]

        for question in keywords:
            assert should_use_web_search(question) == True

    def test_should_use_web_search_without_keywords(self):
        """Testa se a função não ativa busca na web para perguntas sem palavras-chave."""
        # Perguntas que não devem ativar busca na web
        questions = [
            "Quais são os riscos da UGGOV?",
            "Como funciona o processo de gestão de riscos?",
            "Quais são as competências da unidade?",
            "Como está estruturado o organograma?",
            "Quais são os indicadores de desempenho?",
        ]

        for question in questions:
            assert should_use_web_search(question) == False

    def test_enhance_context_with_web_search_disabled(self):
        """Testa enriquecimento de contexto com busca na web desabilitada."""
        original_context = "Contexto original da IA."
        question = "Pergunta sobre dados internos."

        enhanced = enhance_context_with_web_search(
            original_context, question, use_web_search=False
        )

        assert enhanced == original_context

    @patch("src.ai.tools.web_search.search_web_and_format")
    def test_enhance_context_with_web_search_enabled(self, mock_search):
        """Testa enriquecimento de contexto com busca na web habilitada."""
        mock_search.return_value = "Informações da web encontradas."

        original_context = "Contexto original da IA."
        question = "Quais são as últimas notícias sobre LGPD?"

        enhanced = enhance_context_with_web_search(
            original_context, question, use_web_search=True
        )

        assert "Contexto original da IA." in enhanced
        assert "Informações Adicionais da Web" in enhanced
        assert "Informações da web encontradas." in enhanced


class TestWebSearchConfig:
    """Testes para as configurações de busca na web."""

    def test_web_search_config_defaults(self):
        """Testa as configurações padrão."""
        config = WebSearchConfig.get_config()

        assert "num_results" in config
        assert "provider" in config
        assert "timeout" in config
        assert "serper_api_key" in config
        assert "keywords" in config

    def test_web_search_keywords(self):
        """Testa se as palavras-chave estão definidas."""
        keywords = WebSearchConfig.WEB_SEARCH_KEYWORDS

        assert len(keywords) > 0
        assert "atual" in keywords
        assert "recente" in keywords
        assert "notícia" in keywords
        assert "legislação" in keywords

    def test_providers_available(self):
        """Testa se os provedores estão definidos."""
        providers = WebSearchConfig.PROVIDERS

        assert "serper" in providers
        assert "duckduckgo" in providers
        assert "auto" in providers


class TestWebSearchAPI:
    """Testes para os endpoints da API de busca na web."""

    def test_chat_with_web_search(self, client: TestClient):
        """Testa o endpoint de chat com busca na web."""
        payload = {
            "pergunta": "Quais são as últimas notícias sobre LGPD?",
            "session_id": "test-session",
            "use_web_search": True,
        }

        response = client.post("/chat/test", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert "resposta" in data
        assert "session_id" in data
        assert "web_search_used" in data
        assert data["web_search_used"] == True

    def test_chat_without_web_search(self, client: TestClient):
        """Testa o endpoint de chat sem busca na web."""
        payload = {
            "pergunta": "Quais são os riscos da UGGOV?",
            "session_id": "test-session",
            "use_web_search": False,
        }

        response = client.post("/chat/test", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert "resposta" in data
        assert "session_id" in data
        assert "web_search_used" in data
        assert data["web_search_used"] == False


if __name__ == "__main__":
    pytest.main([__file__])
