#!/usr/bin/env python3
"""
Script para consolidar os dois arquivos principais da API.
Este script analisa main_api.py e api/main.py e sugere a melhor abordagem.
"""

import os
import sys
from pathlib import Path


def analyze_files():
    """Analisa os dois arquivos principais da API."""
    main_api_path = Path("main_api.py")
    api_main_path = Path("api/main.py")

    print("🔍 Analisando arquivos principais da API...")

    if not main_api_path.exists():
        print("❌ main_api.py não encontrado")
        return False

    if not api_main_path.exists():
        print("❌ api/main.py não encontrado")
        return False

    # Ler conteúdo dos arquivos
    with open(main_api_path, "r", encoding="utf-8") as f:
        main_api_content = f.read()

    with open(api_main_path, "r", encoding="utf-8") as f:
        api_main_content = f.read()

    print(f"📊 Tamanho dos arquivos:")
    print(f"   main_api.py: {len(main_api_content)} caracteres")
    print(f"   api/main.py: {len(api_main_content)} caracteres")

    # Análise básica
    main_api_lines = main_api_content.split("\n")
    api_main_lines = api_main_content.split("\n")

    print(f"📝 Linhas de código:")
    print(f"   main_api.py: {len(main_api_lines)} linhas")
    print(f"   api/main.py: {len(api_main_lines)} linhas")

    # Verificar endpoints
    main_api_endpoints = [line for line in main_api_lines if "@app." in line]
    api_main_endpoints = [line for line in api_main_lines if "@app." in line]

    print(f"🔗 Endpoints:")
    print(f"   main_api.py: {len(main_api_endpoints)} endpoints")
    print(f"   api/main.py: {len(api_main_endpoints)} endpoints")

    return True


def suggest_consolidation():
    """Sugere a melhor abordagem para consolidar os arquivos."""
    print("\n💡 SUGESTÃO DE CONSOLIDAÇÃO:")
    print("=" * 50)
    print("1. Manter api/main.py como o arquivo principal da API")
    print("2. Mover a funcionalidade específica do main_api.py para api/main.py")
    print("3. Atualizar scripts e documentação para usar api/main.py")
    print("4. Remover main_api.py após a consolidação")
    print("\n📋 AÇÕES NECESSÁRIAS:")
    print("1. Verificar se há endpoints únicos em main_api.py")
    print("2. Integrar configurações específicas")
    print("3. Atualizar scripts de desenvolvimento")
    print("4. Atualizar Dockerfile e docker-compose.yml")
    print("5. Atualizar documentação")


def main():
    """Função principal do script."""
    print("🚀 Script de Consolidação da API")
    print("=" * 40)

    if not analyze_files():
        print("❌ Análise falhou. Verifique se os arquivos existem.")
        sys.exit(1)

    suggest_consolidation()

    print("\n✅ Análise concluída!")
    print("Execute 'make consolidate-api' para aplicar as mudanças.")


if __name__ == "__main__":
    main()
