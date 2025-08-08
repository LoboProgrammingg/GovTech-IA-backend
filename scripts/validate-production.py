#!/usr/bin/env python3
import json
import sys
from datetime import datetime
from pathlib import Path

import httpx


def load_env_file():
    """Carrega o arquivo .env manualmente."""
    env_file = Path(__file__).parent.parent / ".env"
    if not env_file.exists():
        print("❌ Arquivo .env não encontrado")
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
    """Valida variáveis críticas de produção."""
    print("🔍 Validando variáveis de ambiente de produção...")

    # Variáveis críticas para produção
    critical_vars = [
        "ENVIRONMENT",
        "KEYCLOAK_URL",
        "KEYCLOAK_REALM",
        "KEYCLOAK_CLIENT_ID",
        "KEYCLOAK_CLIENT_SECRET",
        "KEYCLOAK_AUDIENCE",
        "CORS_ALLOWED_ORIGINS",
        "VITE_KEYCLOAK_URL",
        "VITE_KEYCLOAK_CLIENT_ID",
        "VITE_API_URL",
    ]

    missing_vars = []
    for var in critical_vars:
        if var not in env_vars or not env_vars[var]:
            missing_vars.append(var)
        else:
            # Mascarar valores sensíveis
            value = env_vars[var]
            if "SECRET" in var or "KEY" in var:
                display_value = value[:8] + "..." if len(value) > 8 else "***"
            else:
                display_value = value
            print(f"✅ {var}: {display_value}")

    if missing_vars:
        print(f"❌ Variáveis críticas ausentes: {missing_vars}")
        return False

    return True


def validate_production_environment(env_vars):
    """Valida se está configurado para produção."""
    print("\n🔍 Validando ambiente de produção...")

    environment = env_vars.get("ENVIRONMENT", "")
    if environment != "production":
        print(f"❌ ENVIRONMENT não está configurado como 'production': {environment}")
        return False

    debug = env_vars.get("DEBUG", "true")
    if debug.lower() == "true":
        print("⚠️ DEBUG está habilitado em produção")
        return False

    log_level = env_vars.get("LOG_LEVEL", "DEBUG")
    if log_level == "DEBUG":
        print("⚠️ LOG_LEVEL está em DEBUG em produção")
        return False

    print("✅ Ambiente configurado para produção")
    return True


def validate_production_urls(env_vars):
    """Valida URLs de produção."""
    print("\n🔍 Validando URLs de produção...")

    # Verificar URLs do Keycloak
    keycloak_url = env_vars.get("KEYCLOAK_URL", "")
    if not keycloak_url.startswith("https://login.mt.gov.br"):
        print(f"❌ KEYCLOAK_URL não é de produção: {keycloak_url}")
        return False

    vite_keycloak_url = env_vars.get("VITE_KEYCLOAK_URL", "")
    if not vite_keycloak_url.startswith("https://login.mt.gov.br"):
        print(f"❌ VITE_KEYCLOAK_URL não é de produção: {vite_keycloak_url}")
        return False

    # Verificar URLs de API
    vite_api_url = env_vars.get("VITE_API_URL", "")
    if not vite_api_url.startswith("https://"):
        print(f"❌ VITE_API_URL não usa HTTPS: {vite_api_url}")
        return False

    # Verificar CORS
    cors_origins = env_vars.get("CORS_ALLOWED_ORIGINS", "")
    if "localhost" in cors_origins or "127.0.0.1" in cors_origins:
        print("⚠️ CORS contém localhost - verificar se é necessário")

    print("✅ URLs de produção configuradas corretamente")
    return True


def validate_security_settings(env_vars):
    """Valida configurações de segurança."""
    print("\n🔍 Validando configurações de segurança...")

    ssl_required = env_vars.get("SSL_REQUIRED", "")
    if ssl_required != "all":
        print(f"⚠️ SSL_REQUIRED não está configurado como 'all': {ssl_required}")

    verify_ssl = env_vars.get("VERIFY_SSL", "")
    if verify_ssl.lower() != "true":
        print(f"⚠️ VERIFY_SSL não está habilitado: {verify_ssl}")

    # Verificar se as chaves secretas são fortes
    access_token_secret = env_vars.get("ACCESS_TOKEN_SECRET_KEY", "")
    if len(access_token_secret) < 32:
        print("⚠️ ACCESS_TOKEN_SECRET_KEY pode ser muito curta")

    refresh_token_secret = env_vars.get("REFRESH_TOKEN_SECRET_KEY", "")
    if len(refresh_token_secret) < 32:
        print("⚠️ REFRESH_TOKEN_SECRET_KEY pode ser muito curta")

    print("✅ Configurações de segurança verificadas")
    return True


def validate_production_endpoints(env_vars):
    """Valida endpoints de produção."""
    print("\n🔍 Validando endpoints de produção...")

    try:
        keycloak_url = env_vars.get("KEYCLOAK_URL")
        keycloak_realm = env_vars.get("KEYCLOAK_REALM")

        # Testar endpoint JWKS
        jwks_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/certs"
        )
        print(f"🔍 Testando JWKS: {jwks_url}")

        response = httpx.get(jwks_url, timeout=10.0, verify=True)
        if response.status_code == 200:
            jwks = response.json()
            print(f"✅ JWKS acessível com {len(jwks.get('keys', []))} chaves")
        else:
            print(f"❌ JWKS retornou status {response.status_code}")
            return False

        # Testar endpoint de token
        token_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/token"
        )
        print(f"🔍 Testando endpoint de token: {token_url}")

        response = httpx.post(token_url, timeout=10.0, verify=True)
        if response.status_code in [200, 400, 401]:
            print("✅ Endpoint de token acessível")
        else:
            print(f"❌ Endpoint de token retornou status {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Erro ao testar endpoints: {e}")
        return False

    return True


def generate_production_report(env_vars):
    """Gera relatório de configuração de produção."""
    print("\n📊 Relatório de Configuração de Produção")
    print("=" * 50)

    report = {
        "timestamp": datetime.now().isoformat(),
        "environment": env_vars.get("ENVIRONMENT"),
        "keycloak_url": env_vars.get("KEYCLOAK_URL"),
        "keycloak_realm": env_vars.get("KEYCLOAK_REALM"),
        "client_id": env_vars.get("KEYCLOAK_CLIENT_ID"),
        "cors_origins": env_vars.get("CORS_ALLOWED_ORIGINS"),
        "api_url": env_vars.get("VITE_API_URL"),
        "ssl_required": env_vars.get("SSL_REQUIRED"),
        "debug_enabled": env_vars.get("DEBUG"),
        "log_level": env_vars.get("LOG_LEVEL"),
    }

    print(json.dumps(report, indent=2))

    # Salvar relatório
    report_file = Path(__file__).parent.parent / "production_report.json"
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\n📄 Relatório salvo em: {report_file}")


def main():
    """Função principal de validação."""
    print("🚀 Iniciando validação de configurações de produção...")
    print("=" * 60)

    # Carregar variáveis de ambiente
    env_vars = load_env_file()
    if not env_vars:
        return False

    results = []

    # Executar validações
    results.append(("Variáveis de Ambiente", validate_environment_variables(env_vars)))
    results.append(("Ambiente de Produção", validate_production_environment(env_vars)))
    results.append(("URLs de Produção", validate_production_urls(env_vars)))
    results.append(("Configurações de Segurança", validate_security_settings(env_vars)))
    results.append(("Endpoints de Produção", validate_production_endpoints(env_vars)))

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
        print("🎉 Todas as validações de produção passaram!")
        print("✅ Sistema pronto para deploy em produção")
    else:
        print("⚠️ Algumas validações falharam. Corrija antes do deploy.")

    # Gerar relatório
    generate_production_report(env_vars)

    # Recomendações
    print("\n💡 Recomendações para Produção:")
    print("1. Verifique se o client_id de produção foi solicitado à SEPLAG")
    print("2. Confirme se as URLs de redirecionamento estão configuradas")
    print("3. Teste o fluxo completo de autenticação")
    print("4. Configure monitoramento e alertas")
    print("5. Faça backup das configurações atuais")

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
        sys.exit(1)
