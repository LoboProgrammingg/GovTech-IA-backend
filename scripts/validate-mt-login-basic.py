import sys
from pathlib import Path

import httpx


def load_env_file():
    """Carrega o arquivo .env manualmente."""
    env_file = Path(__file__).parent.parent / ".env"
    if not env_file.exists():
        print("❌ Arquivo .env não encontrado")
        print("💡 Execute: cp env.homologation.example .env")
        return {}

    env_vars = {}
    with open(env_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env_vars[key.strip()] = value.strip().strip('"').strip("'")

    return env_vars


def validate_environment_variables(env_vars):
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
        if var not in env_vars or not env_vars[var]:
            missing_vars.append(var)

    if missing_vars:
        print(f"❌ Variáveis de ambiente ausentes: {missing_vars}")
        return False

    print("✅ Variáveis de ambiente configuradas")
    return True


def validate_keycloak_url(env_vars):
    """Valida se a URL do Keycloak está acessível."""
    try:
        keycloak_url = env_vars.get("KEYCLOAK_URL")
        print(f"🔍 Validando URL do Keycloak: {keycloak_url}")

        response = httpx.get(keycloak_url, timeout=10.0, verify=True)
        # Aceitar 200 (OK) e 303 (See Other - redirecionamento) como sucesso
        if response.status_code in [200, 303]:
            print("✅ URL do Keycloak acessível")
            return True
        else:
            print(f"⚠️ URL do Keycloak retornou status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro ao acessar URL do Keycloak: {e}")
        return False


def validate_jwks_endpoint(env_vars):
    """Valida se o endpoint JWKS está acessível."""
    try:
        keycloak_url = env_vars.get("KEYCLOAK_URL")
        keycloak_realm = env_vars.get("KEYCLOAK_REALM")
        jwks_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/certs"
        )

        print(f"🔍 Validando endpoint JWKS: {jwks_url}")

        response = httpx.get(jwks_url, timeout=10.0, verify=True)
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


def validate_token_endpoint(env_vars):
    """Valida se o endpoint de token está acessível."""
    try:
        keycloak_url = env_vars.get("KEYCLOAK_URL")
        keycloak_realm = env_vars.get("KEYCLOAK_REALM")
        client_id = env_vars.get("KEYCLOAK_CLIENT_ID")
        client_secret = env_vars.get("KEYCLOAK_CLIENT_SECRET")

        token_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/token"
        )

        print(f"🔍 Validando endpoint de token: {token_url}")

        # Teste básico de conectividade
        response = httpx.post(
            token_url,
            data={
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
            },
            timeout=10.0,
            verify=True,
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


def generate_test_urls(env_vars):
    """Gera URLs de teste para o MT Login."""
    try:
        keycloak_url = env_vars.get("KEYCLOAK_URL")
        keycloak_realm = env_vars.get("KEYCLOAK_REALM")
        client_id = env_vars.get("KEYCLOAK_CLIENT_ID")

        print("\n🔗 URLs de teste para MT Login:")
        print("=" * 50)

        # URL de autorização
        auth_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/auth"
            f"?client_id={client_id}"
            f"&redirect_uri=http://localhost:3000"
            f"&response_type=code"
        )
        print(f"🔗 URL de Autorização: {auth_url}")

        # URL de token
        token_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/token"
        )
        print(f"🔗 URL de Token: {token_url}")

        # URL de userinfo
        userinfo_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/userinfo"
        )
        print(f"🔗 URL de UserInfo: {userinfo_url}")

        # URL de logout
        logout_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/logout"
        )
        print(f"🔗 URL de Logout: {logout_url}")

    except Exception as e:
        print(f"❌ Erro ao gerar URLs de teste: {e}")


def main():
    """Função principal de validação."""
    print("🚀 Iniciando validação da configuração do MT Login...")
    print("=" * 60)

    # Carregar variáveis de ambiente
    env_vars = load_env_file()
    if not env_vars:
        return False

    results = []

    # Executar validações
    results.append(("Variáveis de Ambiente", validate_environment_variables(env_vars)))
    results.append(("URL do Keycloak", validate_keycloak_url(env_vars)))
    results.append(("Endpoint JWKS", validate_jwks_endpoint(env_vars)))
    results.append(("Endpoint de Token", validate_token_endpoint(env_vars)))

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
    generate_test_urls(env_vars)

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
