#!/usr/bin/env python3
"""
Script simples para validar a configuração do MT Login
Versão simplificada para Windows
"""

import os
import sys
from pathlib import Path

import httpx

# Configurar path para o projeto
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Tentar importar as configurações
try:
    from src.core.config import get_settings
    from src.core.logging_config import get_config_logger
except ImportError:
    print("❌ Erro: Não foi possível importar as configurações")
    print("💡 Certifique-se de que:")
    print("   1. O arquivo .env está configurado")
    print("   2. As dependências estão instaladas")
    print("   3. Você está no diretório raiz do projeto")
    sys.exit(1)

logger = get_config_logger()


def validate_environment_variables():
    """Valida se as variáveis de ambiente estão configuradas."""
    print("🔍 Validando variáveis de ambiente...")

    required_vars = [
        "KEYCLOAK_URL",
        "KEYCLOAK_REALM",
        "KEYCLOAK_CLIENT_ID",
        "KEYCLOAK_CLIENT_SECRET",
        "KEYCLOAK_AUDIENCE",
    ]

    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        print(f"❌ Variáveis de ambiente ausentes: {missing_vars}")
        return False

    print("✅ Variáveis de ambiente configuradas")
    return True


def validate_keycloak_url():
    """Valida se a URL do Keycloak está acessível."""
    try:
        settings = get_settings()
        print(f"🔍 Validando URL do Keycloak: {settings.keycloak_url}")

        response = httpx.get(
            settings.keycloak_url, verify=settings.keycloak_verify_ssl, timeout=10.0
        )
        if response.status_code == 200:
            print("✅ URL do Keycloak acessível")
            return True
        else:
            print(f"⚠️ URL do Keycloak retornou status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro ao acessar URL do Keycloak: {e}")
        return False


def validate_jwks_endpoint():
    """Valida se o endpoint JWKS está acessível."""
    try:
        settings = get_settings()
        jwks_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/certs"

        print(f"🔍 Validando endpoint JWKS: {jwks_url}")

        response = httpx.get(
            jwks_url, verify=settings.keycloak_verify_ssl, timeout=10.0
        )
        if response.status_code == 200:
            jwks = response.json()
            if "keys" in jwks and len(jwks["keys"]) > 0:
                print(f"✅ JWKS acessível com {len(jwks['keys'])} chaves")
                return True
            else:
                print("⚠️ JWKS não contém chaves válidas")
                return False
        else:
            print(f"⚠️ Endpoint JWKS retornou status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro ao acessar JWKS: {e}")
        return False


def validate_token_endpoint():
    """Valida se o endpoint de token está acessível."""
    try:
        settings = get_settings()
        token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"

        print(f"🔍 Validando endpoint de token: {token_url}")

        # Teste básico de conectividade
        response = httpx.post(
            token_url,
            data={
                "grant_type": "client_credentials",
                "client_id": settings.keycloak_client_id,
                "client_secret": settings.keycloak_client_secret,
            },
            verify=settings.keycloak_verify_ssl,
            timeout=10.0,
        )

        if response.status_code in [200, 400, 401]:
            # 200 = sucesso, 400/401 = erro esperado para credenciais inválidas
            print("✅ Endpoint de token acessível")
            return True
        else:
            print(
                f"⚠️ Endpoint de token retornou status inesperado: {response.status_code}"
            )
            return False
    except Exception as e:
        print(f"❌ Erro ao acessar endpoint de token: {e}")
        return False


def generate_test_urls():
    """Gera URLs de teste para o MT Login."""
    try:
        settings = get_settings()

        print("\n🔗 URLs de teste para MT Login:")
        print("=" * 50)

        # URL de autorização
        auth_url = (
            f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/auth"
            f"?client_id={settings.keycloak_client_id}"
            f"&redirect_uri=http://localhost:3000"
            f"&response_type=code"
        )
        print(f"🔗 URL de Autorização: {auth_url}")

        # URL de token
        token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"
        print(f"🔗 URL de Token: {token_url}")

        # URL de userinfo
        userinfo_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/userinfo"
        print(f"🔗 URL de UserInfo: {userinfo_url}")

        # URL de logout
        logout_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/logout"
        print(f"🔗 URL de Logout: {logout_url}")

    except Exception as e:
        print(f"❌ Erro ao gerar URLs de teste: {e}")


def main():
    """Função principal de validação."""
    print("🚀 Iniciando validação da configuração do MT Login...")
    print("=" * 60)

    results = []

    # Executar validações
    results.append(("Variáveis de Ambiente", validate_environment_variables()))
    results.append(("URL do Keycloak", validate_keycloak_url()))
    results.append(("Endpoint JWKS", validate_jwks_endpoint()))
    results.append(("Endpoint de Token", validate_token_endpoint()))

    # Exibir resultados
    print("\n📊 Resultados da Validação:")
    print("=" * 50)

    all_passed = True
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False

    print("=" * 50)

    if all_passed:
        print("🎉 Todas as validações passaram!")
    else:
        print("⚠️ Algumas validações falharam. Verifique as configurações.")

    # Gerar URLs de teste
    generate_test_urls()

    # Recomendações
    print("\n💡 Recomendações:")
    print("1. Teste o login com um usuário válido do MT Login")
    print("2. Verifique se o client_id está ativo no Keycloak")
    print("3. Confirme se as URLs de redirecionamento estão configuradas")
    print("4. Para produção, solicite um client_id específico à SEPLAG")

    return all_passed


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⏹️ Validação interrompida pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro durante a validação: {e}")
        print("💡 Verifique se o arquivo .env está configurado corretamente")
        sys.exit(1)
