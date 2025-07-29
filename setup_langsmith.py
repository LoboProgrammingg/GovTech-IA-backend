#!/usr/bin/env python3
"""
Script para configurar o LangSmith para análise de traces
"""

import json
import os

import requests


def setup_langsmith():
    """
    Configura o LangSmith para análise de traces
    """
    print("🔧 Configurando LangSmith para análise...")

    # Configurações do LangSmith
    langsmith_config = {
        "LANGSMITH_TRACING": "true",
        "LANGSMITH_ENDPOINT": "https://api.smith.langchain.com",
        "LANGSMITH_API_KEY": "ls_...",  # SUBSTITUA PELA SUA API KEY
        "LANGSMITH_PROJECT": "ia-markdown-analysis",
    }

    print("📋 Configurações do LangSmith:")
    for key, value in langsmith_config.items():
        print(f"   {key}: {value}")

    print("\n⚠️  IMPORTANTE:")
    print("1. Substitua 'ls_...' pela sua API Key real do LangSmith")
    print("2. Execute este script antes de testar a API")
    print("3. Acesse https://smith.langchain.com para ver os traces")

    # Criar arquivo .env com as configurações
    env_content = f"""
# LangSmith Configuration
LANGSMITH_TRACING={langsmith_config['LANGSMITH_TRACING']}
LANGSMITH_ENDPOINT={langsmith_config['LANGSMITH_ENDPOINT']}
LANGSMITH_API_KEY={langsmith_config['LANGSMITH_API_KEY']}
LANGSMITH_PROJECT={langsmith_config['LANGSMITH_PROJECT']}

# Outras configurações necessárias
ACCESS_TOKEN_SECRET_KEY=your_access_token_secret_key_here
REFRESH_TOKEN_SECRET_KEY=your_refresh_token_secret_key_here
SECRET_KEY=your_super_secret_key_change_in_production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=10080

DATABASE_URL=postgresql+asyncpg://api_user:api_ia_mti@localhost:5433/ia_vector_db

GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
VERTEXAI_PROJECT=your_vertexai_project_here
VERTEXAI_LOCATION=us-central1
VERTEXAI_CREDENTIALS=path/to/credentials.json

KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=ia-markdown
KEYCLOAK_CLIENT_ID=ia-markdown-client
KEYCLOAK_CLIENT_SECRET=Frsj9gm2iQX6zyqkv32dnWhtLxnzYbEe
KEYCLOAK_AUDIENCE=ia-markdown

REDIS_URL=redis://:redis_password@localhost:6379/0
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080
ENVIRONMENT=development
LOG_LEVEL=INFO
"""

    try:
        with open(".env", "w") as f:
            f.write(env_content.strip())
        print("\n✅ Arquivo .env criado com sucesso!")
        print("📝 Edite o arquivo .env e substitua 'ls_...' pela sua API Key real")
    except Exception as e:
        print(f"❌ Erro ao criar arquivo .env: {e}")


def test_langsmith_connection():
    """
    Testa a conexão com o LangSmith
    """
    print("\n🔍 Testando conexão com LangSmith...")

    # Verificar se as variáveis estão configuradas
    api_key = os.getenv("LANGSMITH_API_KEY")
    if not api_key or api_key == "ls_...":
        print("❌ API Key do LangSmith não configurada!")
        print("   Edite o arquivo .env e substitua 'ls_...' pela sua API Key real")
        return False

    try:
        # Testar conexão com LangSmith
        headers = {"Authorization": f"Bearer {api_key}"}
        response = requests.get(
            "https://api.smith.langchain.com/projects", headers=headers
        )

        if response.status_code == 200:
            print("✅ Conexão com LangSmith estabelecida!")
            projects = response.json()
            print(f"📊 Projetos disponíveis: {len(projects)}")
            return True
        else:
            print(f"❌ Erro na conexão: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Erro ao conectar com LangSmith: {e}")
        return False


if __name__ == "__main__":
    setup_langsmith()
    test_langsmith_connection()

    print("\n🎯 Próximos passos:")
    print("1. Edite o arquivo .env e adicione sua API Key do LangSmith")
    print("2. Reinicie a API para carregar as novas configurações")
    print("3. Execute o teste da API")
    print("4. Acesse https://smith.langchain.com para ver os traces")
