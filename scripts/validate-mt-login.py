#!/usr/bin/env python3
"""
Script para validar a configuração do MT Login
"""

import os
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.core.config import get_settings
from src.core.logging_config import get_config_logger

logger = get_config_logger()


def validate_environment_variables():
    """Valida se as variáveis de ambiente estão configuradas."""
    logger.info("🔍 Validando variáveis de ambiente...")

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
        logger.error(f"❌ Variáveis de ambiente ausentes: {missing_vars}")
        return False

    logger.info("✅ Variáveis de ambiente configuradas")
    return True


def validate_keycloak_url():
    """Valida se a URL do Keycloak está acessível."""
    settings = get_settings()
    logger.info(f"🔍 Validando URL do Keycloak: {settings.keycloak_url}")

    try:
        response = httpx.get(settings.keycloak_url, verify=settings.keycloak_verify_ssl)
        if response.status_code == 200:
            logger.info("✅ URL do Keycloak acessível")
            return True
        else:
            logger.warning(f"⚠️ URL do Keycloak retornou status {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ Erro ao acessar URL do Keycloak: {e}")
        return False


def validate_jwks_endpoint():
    """Valida se o endpoint JWKS está acessível."""
    settings = get_settings()
    jwks_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/certs"

    logger.info(f"🔍 Validando endpoint JWKS: {jwks_url}")

    try:
        response = httpx.get(jwks_url, verify=settings.keycloak_verify_ssl)
        if response.status_code == 200:
            jwks = response.json()
            if "keys" in jwks and len(jwks["keys"]) > 0:
                logger.info(f"✅ JWKS acessível com {len(jwks['keys'])} chaves")
                return True
            else:
                logger.warning("⚠️ JWKS não contém chaves válidas")
                return False
        else:
            logger.warning(f"⚠️ Endpoint JWKS retornou status {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ Erro ao acessar JWKS: {e}")
        return False


def validate_client_configuration():
    """Valida se o client está configurado corretamente."""
    settings = get_settings()
    f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/clients"

    logger.info(f"🔍 Validando configuração do client: {settings.keycloak_client_id}")

    # Nota: Esta validação requer acesso administrativo ao Keycloak
    # Em ambiente de produção, isso seria feito via API administrativa
    logger.info("ℹ️ Validação de client requer acesso administrativo")
    logger.info(f"ℹ️ Client ID configurado: {settings.keycloak_client_id}")

    return True


def validate_token_endpoint():
    """Valida se o endpoint de token está acessível."""
    settings = get_settings()
    token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"

    logger.info(f"🔍 Validando endpoint de token: {token_url}")

    try:
        # Teste básico de conectividade
        response = httpx.post(
            token_url,
            data={
                "grant_type": "client_credentials",
                "client_id": settings.keycloak_client_id,
                "client_secret": settings.keycloak_client_secret,
            },
            verify=settings.keycloak_verify_ssl,
        )

        if response.status_code in [200, 400, 401]:
            # 200 = sucesso, 400/401 = erro esperado para credenciais inválidas
            logger.info("✅ Endpoint de token acessível")
            return True
        else:
            logger.warning(
                f"⚠️ Endpoint de token retornou status inesperado: {response.status_code}"
            )
            return False
    except Exception as e:
        logger.error(f"❌ Erro ao acessar endpoint de token: {e}")
        return False


def validate_userinfo_endpoint():
    """Valida se o endpoint userinfo está acessível."""
    settings = get_settings()
    userinfo_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/userinfo"

    logger.info(f"🔍 Validando endpoint userinfo: {userinfo_url}")

    try:
        # Teste básico de conectividade (sem token)
        response = httpx.post(
            userinfo_url,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            verify=settings.keycloak_verify_ssl,
        )

        if response.status_code in [401, 400]:
            # 401 = erro esperado sem token
            logger.info("✅ Endpoint userinfo acessível")
            return True
        else:
            logger.warning(
                f"⚠️ Endpoint userinfo retornou status inesperado: {response.status_code}"
            )
            return False
    except Exception as e:
        logger.error(f"❌ Erro ao acessar endpoint userinfo: {e}")
        return False


def validate_cors_configuration():
    """Valida se as configurações CORS estão corretas."""
    settings = get_settings()
    logger.info("🔍 Validando configuração CORS...")

    cors_origins = settings.cors_allowed_origins.split(",")
    logger.info(f"ℹ️ CORS origins configurados: {cors_origins}")

    # Validar se pelo menos localhost está configurado para desenvolvimento
    if "http://localhost:3000" not in cors_origins:
        logger.warning("⚠️ localhost:3000 não está nas origens CORS permitidas")

    return True


def generate_test_urls():
    """Gera URLs de teste para o MT Login."""
    settings = get_settings()

    logger.info("🔗 URLs de teste para MT Login:")

    # URL de autorização
    auth_url = (
        f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/auth"
        f"?client_id={settings.keycloak_client_id}"
        f"&redirect_uri=http://localhost:3000"
        f"&response_type=code"
    )
    logger.info(f"🔗 URL de Autorização: {auth_url}")

    # URL de token
    token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"
    logger.info(f"🔗 URL de Token: {token_url}")

    # URL de userinfo
    userinfo_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/userinfo"
    logger.info(f"🔗 URL de UserInfo: {userinfo_url}")

    # URL de logout
    logout_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/logout"
    logger.info(f"🔗 URL de Logout: {logout_url}")


def main():
    """Função principal de validação."""
    logger.info("🚀 Iniciando validação da configuração do MT Login...")

    results = []

    # Executar validações
    results.append(("Variáveis de Ambiente", validate_environment_variables()))
    results.append(("URL do Keycloak", validate_keycloak_url()))
    results.append(("Endpoint JWKS", validate_jwks_endpoint()))
    results.append(("Configuração do Client", validate_client_configuration()))
    results.append(("Endpoint de Token", validate_token_endpoint()))
    results.append(("Endpoint UserInfo", validate_userinfo_endpoint()))
    results.append(("Configuração CORS", validate_cors_configuration()))

    # Exibir resultados
    logger.info("\n📊 Resultados da Validação:")
    logger.info("=" * 50)

    all_passed = True
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        logger.info(f"{test_name}: {status}")
        if not result:
            all_passed = False

    logger.info("=" * 50)

    if all_passed:
        logger.info("🎉 Todas as validações passaram!")
    else:
        logger.warning("⚠️ Algumas validações falharam. Verifique as configurações.")

    # Gerar URLs de teste
    logger.info("\n" + "=" * 50)
    generate_test_urls()

    # Recomendações
    logger.info("\n💡 Recomendações:")
    logger.info("1. Teste o login com um usuário válido do MT Login")
    logger.info("2. Verifique se o client_id está ativo no Keycloak")
    logger.info("3. Confirme se as URLs de redirecionamento estão configuradas")
    logger.info("4. Para produção, solicite um client_id específico à SEPLAG")

    return all_passed


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("⏹️ Validação interrompida pelo usuário")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Erro durante a validação: {e}")
        sys.exit(1)
