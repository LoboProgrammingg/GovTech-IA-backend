#!/usr/bin/env python3
"""
Script para consolidar os arquivos da API automaticamente.
Este script move a funcionalidade do main_api.py para api/main.py e atualiza as configurações.
"""

import os
import shutil
import sys
from pathlib import Path


def backup_main_api():
    """Faz backup do main_api.py."""
    if Path("main_api.py").exists():
        shutil.copy("main_api.py", "main_api.py.backup")
        print("✅ Backup criado: main_api.py.backup")
        return True
    return False


def analyze_main_api_endpoints():
    """Analisa os endpoints únicos no main_api.py."""
    if not Path("main_api.py").exists():
        return []

    with open("main_api.py", "r", encoding="utf-8") as f:
        content = f.read()

    # Encontrar endpoints únicos
    unique_endpoints = []
    lines = content.split("\n")

    for line in lines:
        if "@app." in line and "chat/multi" in line:
            unique_endpoints.append(line.strip())

    return unique_endpoints


def check_api_main_endpoints():
    """Verifica se o endpoint /chat/multi já existe em api/main.py."""
    if not Path("api/main.py").exists():
        return False

    with open("api/main.py", "r", encoding="utf-8") as f:
        content = f.read()

    return "/chat/multi" in content


def update_dockerfile():
    """Atualiza o Dockerfile para usar api/main.py."""
    dockerfile_path = Path("Dockerfile")
    if not dockerfile_path.exists():
        print("⚠️  Dockerfile não encontrado")
        return

    with open(dockerfile_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Verificar se já está usando api.main:app
    if "api.main:app" in content:
        print("✅ Dockerfile já está configurado para usar api.main:app")
        return

    # Substituir se estiver usando main_api:app
    if "main_api:app" in content:
        content = content.replace("main_api:app", "api.main:app")
        with open(dockerfile_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("✅ Dockerfile atualizado para usar api.main:app")


def update_docker_compose():
    """Atualiza o docker-compose.yml se necessário."""
    compose_path = Path("docker-compose.yml")
    if not compose_path.exists():
        print("⚠️  docker-compose.yml não encontrado")
        return

    with open(compose_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Verificar se já está usando api.main:app
    if "api.main:app" in content:
        print("✅ docker-compose.yml já está configurado para usar api.main:app")
        return

    # Substituir se estiver usando main_api:app
    if "main_api:app" in content:
        content = content.replace("main_api:app", "api.main:app")
        with open(compose_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("✅ docker-compose.yml atualizado para usar api.main:app")


def remove_main_api():
    """Remove o main_api.py após a consolidação."""
    if Path("main_api.py").exists():
        os.remove("main_api.py")
        print("✅ main_api.py removido")
    else:
        print("⚠️  main_api.py não encontrado para remoção")


def main():
    """Função principal do script."""
    print("🚀 Script de Consolidação Automática da API")
    print("=" * 50)

    # 1. Fazer backup
    print("\n1. Fazendo backup...")
    backup_main_api()

    # 2. Analisar endpoints únicos
    print("\n2. Analisando endpoints únicos...")
    unique_endpoints = analyze_main_api_endpoints()
    if unique_endpoints:
        print(f"   Endpoints únicos encontrados: {len(unique_endpoints)}")
        for endpoint in unique_endpoints:
            print(f"   - {endpoint}")
    else:
        print("   Nenhum endpoint único encontrado")

    # 3. Verificar se api/main.py já tem o endpoint
    print("\n3. Verificando api/main.py...")
    if check_api_main_endpoints():
        print("   ✅ api/main.py já contém o endpoint /chat/multi")
    else:
        print("   ⚠️  api/main.py não contém o endpoint /chat/multi")
        print("   💡 Considere adicionar manualmente se necessário")

    # 4. Atualizar Dockerfile
    print("\n4. Atualizando Dockerfile...")
    update_dockerfile()

    # 5. Atualizar docker-compose.yml
    print("\n5. Atualizando docker-compose.yml...")
    update_docker_compose()

    # 6. Perguntar se deve remover main_api.py
    print("\n6. Remoção do main_api.py...")
    response = input("   Deseja remover o main_api.py? (s/N): ").strip().lower()
    if response in ["s", "sim", "y", "yes"]:
        remove_main_api()
    else:
        print("   ⏭️  main_api.py mantido (você pode removê-lo manualmente depois)")

    print("\n✅ Consolidação concluída!")
    print("\n📋 Próximos passos:")
    print("1. Teste a aplicação: ./scripts/dev.sh dev")
    print("2. Execute os testes: ./scripts/dev.sh test")
    print("3. Verifique se tudo está funcionando corretamente")
    print("4. Remova main_api.py.backup se tudo estiver OK")


if __name__ == "__main__":
    main()
