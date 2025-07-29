#!/usr/bin/env python3
"""
Exemplo de uso da funcionalidade de busca na web na IA-MARKDOWN API.

Este script demonstra como usar a nova funcionalidade de busca na web
para enriquecer as respostas da IA com informações atualizadas de sites confiáveis.
"""

import json
from typing import Any, Dict, Optional

import requests


class IAMarkdownClient:
    """Cliente para interagir com a API IA-MARKDOWN."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()

    def test_web_search(
        self, question: str, session_id: str, use_web_search: bool = True
    ) -> Dict[str, Any]:
        """
        Testa a funcionalidade de busca na web.
        """
        try:
            payload = {
                "pergunta": question,
                "session_id": session_id,
                "use_web_search": use_web_search,
            }

            response = self.session.post(
                f"{self.base_url}/chat/test", json=payload, timeout=30
            )

            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Erro HTTP {response.status_code}: {response.text}"}

        except Exception as e:
            return {"error": f"Erro de conexão: {str(e)}"}

    def chat_with_all_vectorstores(
        self, question: str, session_id: str, use_web_search: bool = True
    ) -> Dict[str, Any]:
        """
        Envia uma pergunta para a IA usando todos os vectorstores disponíveis.
        """
        try:
            payload = {
                "pergunta": question,
                "session_id": session_id,
                "use_web_search": use_web_search,
            }

            response = self.session.post(
                f"{self.base_url}/chat/multi", json=payload, timeout=30
            )

            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Erro HTTP {response.status_code}: {response.text}"}

        except Exception as e:
            return {"error": f"Erro de conexão: {str(e)}"}

    def get_web_search_config(self) -> Dict[str, Any]:
        """
        Obtém a configuração da busca na web.
        """
        try:
            response = self.session.get(f"{self.base_url}/tools/web-search/config")
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Erro ao obter configuração: {response.status_code}"}
        except Exception as e:
            return {"error": f"Erro de conexão: {str(e)}"}

    def get_allowed_sites(self) -> Dict[str, Any]:
        """
        Obtém a lista de sites permitidos.
        """
        try:
            response = self.session.get(
                f"{self.base_url}/tools/web-search/allowed-sites"
            )
            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "error": f"Erro ao obter sites permitidos: {response.status_code}"
                }
        except Exception as e:
            return {"error": f"Erro de conexão: {str(e)}"}


def main():
    """Exemplo de uso da funcionalidade de busca na web."""

    # Inicializar cliente
    client = IAMarkdownClient()

    print("🔍 CONFIGURAÇÃO DE BUSCA NA WEB")
    print("=" * 50)

    # Mostrar configuração
    config = client.get_web_search_config()
    if "error" not in config:
        print(f"✅ Provedor: {config.get('provider', 'N/A')}")
        print(f"✅ Número de resultados: {config.get('num_results', 'N/A')}")
        print(f"✅ Timeout: {config.get('timeout', 'N/A')}s")
        print(
            f"✅ API Key configurada: {'Sim' if config.get('serper_api_key') else 'Não'}"
        )
        print(f"✅ Palavras-chave: {len(config.get('keywords', []))}")
        print(f"✅ Sites permitidos: {len(config.get('allowed_sites', []))}")
        print(f"✅ Sites bloqueados: {len(config.get('blocked_sites', []))}")
    else:
        print(f"❌ Erro ao obter configuração: {config['error']}")

    print("\n" + "=" * 50)

    # Mostrar sites permitidos por categoria
    sites = client.get_allowed_sites()
    if "error" not in sites:
        print("📋 SITES PERMITIDOS POR CATEGORIA:")
        for category, site_list in sites.get("categories", {}).items():
            print(f"\n🔹 {category.replace('_', ' ').title()}:")
            for site in site_list:
                print(f"   • {site}")
    else:
        print(f"❌ Erro ao obter sites: {sites['error']}")

    print("\n" + "=" * 50)

    # Exemplos de perguntas que podem se beneficiar da busca na web
    examples = [
        {
            "question": "Quais são as últimas notícias sobre LGPD no Brasil?",
            "description": "Pergunta sobre notícias recentes - deve usar busca na web",
            "expected_sites": ["anpd.gov.br", "gov.br"],
        },
        {
            "question": "Como está a legislação atual sobre proteção de dados?",
            "description": "Pergunta sobre legislação - deve usar busca na web",
            "expected_sites": ["anpd.gov.br", "gov.br"],
        },
        {
            "question": "Quais são as tendências atuais em tecnologia da informação?",
            "description": "Pergunta sobre tendências - deve usar busca na web",
            "expected_sites": ["gov.br/digital", "serpro.gov.br"],
        },
        {
            "question": "Como implementar metodologias ágeis no setor público?",
            "description": "Pergunta sobre metodologias ágeis - deve usar busca na web",
            "expected_sites": ["scrum.org", "agilealliance.org"],
        },
        {
            "question": "Quais são os riscos da UGGOV?",
            "description": "Pergunta sobre dados internos - não precisa de busca na web",
            "expected_sites": [],
        },
    ]

    print("🧪 TESTANDO FUNCIONALIDADE DE BUSCA NA WEB")
    print("=" * 50)

    for i, example in enumerate(examples, 1):
        print(f"\n📝 Exemplo {i}: {example['description']}")
        print(f"❓ Pergunta: {example['question']}")
        print(
            f"🎯 Sites esperados: {', '.join(example['expected_sites']) if example['expected_sites'] else 'Nenhum'}"
        )

        # Testar com busca na web
        print("\n🌐 Com busca na web:")
        result_with_web = client.test_web_search(
            example["question"], f"session_{i}_with_web"
        )

        if "error" not in result_with_web:
            print(
                f"✅ Web search usado: {result_with_web.get('web_search_used', False)}"
            )
            resposta = result_with_web.get("resposta", "")
            print(f"📄 Resposta: {resposta[:300]}...")

            # Verificar se menciona sites permitidos
            if example["expected_sites"]:
                found_sites = []
                for site in example["expected_sites"]:
                    if site in resposta.lower():
                        found_sites.append(site)

                if found_sites:
                    print(f"✅ Sites encontrados na resposta: {', '.join(found_sites)}")
                else:
                    print("⚠️ Nenhum site esperado encontrado na resposta")
        else:
            print(f"❌ Erro: {result_with_web['error']}")

        # Testar sem busca na web
        print("\n📚 Sem busca na web:")
        result_without_web = client.test_web_search(
            example["question"], f"session_{i}_without_web", use_web_search=False
        )

        if "error" not in result_without_web:
            print(
                f"✅ Web search usado: {result_without_web.get('web_search_used', False)}"
            )
            resposta = result_without_web.get("resposta", "")
            print(f"📄 Resposta: {resposta[:300]}...")
        else:
            print(f"❌ Erro: {result_without_web['error']}")

        print("\n" + "-" * 80)

    print("\n" + "=" * 50)
    print("🎯 ENDPOINTS DISPONÍVEIS:")
    print("• POST /chat/test - Teste sem autenticação")
    print("• POST /chat/multi - Chat com todos os vectorstores (requer autenticação)")
    print("• GET /tools/web-search/config - Configuração da busca na web")
    print("• GET /tools/web-search/allowed-sites - Sites permitidos")
    print("• GET /tools/web-search/status - Status da busca na web")


if __name__ == "__main__":
    main()
