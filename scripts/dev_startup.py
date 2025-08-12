#!/usr/bin/env python3
"""
Script de inicialização para desenvolvimento local.
"""

import asyncio
import sys
import time
from pathlib import Path

# Adicionar o diretório src ao path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from sqlalchemy import text

from src.api.database import get_db_session


async def wait_for_database():
    """Aguarda o banco de dados estar disponível."""
    print("⏳ Aguardando banco de dados...")

    max_attempts = 30
    attempt = 0

    while attempt < max_attempts:
        try:
            async with get_db_session() as session:
                await session.execute(text("SELECT 1"))
                print("✅ Banco de dados disponível!")
                return True
        except Exception as e:
            attempt += 1
            print(f"⏳ Tentativa {attempt}/{max_attempts} - Banco não disponível: {e}")
            if attempt < max_attempts:
                time.sleep(2)

    print("❌ Timeout aguardando banco de dados")
    return False


async def run_migrations():
    """Executa migrações do Alembic."""
    print("🔄 Executando migrações...")

    try:
        import subprocess

        result = subprocess.run(
            ["poetry", "run", "alembic", "upgrade", "head"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )

        if result.returncode == 0:
            print("✅ Migrações executadas com sucesso!")
            return True
        else:
            print(f"⚠️ Erro nas migrações: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Erro ao executar migrações: {e}")
        return False


async def setup_pipeline_configs():
    """Configura configurações do pipeline."""
    print("🔄 Configurando pipeline...")

    try:
        import subprocess

        result = subprocess.run(
            ["poetry", "run", "python", "scripts/setup_pipeline_automatically.py"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )

        if result.returncode == 0:
            print("✅ Pipeline configurado com sucesso!")
            return True
        else:
            print(f"⚠️ Erro na configuração do pipeline: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Erro ao configurar pipeline: {e}")
        return False


async def setup_prompt_configs():
    """Configura prompts iniciais."""
    print("📝 Configurando prompts...")

    try:
        import subprocess

        result = subprocess.run(
            ["poetry", "run", "python", "scripts/setup_prompt_configs.py"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )

        if result.returncode == 0:
            print("✅ Prompts configurados com sucesso!")
            return True
        else:
            print(f"⚠️ Erro na configuração dos prompts: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Erro ao configurar prompts: {e}")
        return False


async def main():
    """Função principal."""
    print("🚀 Inicializando ambiente de desenvolvimento...")
    print("=" * 50)

    # Aguardar banco
    if not await wait_for_database():
        print("❌ Falha na inicialização do banco de dados")
        sys.exit(1)

    # Executar migrações
    if not await run_migrations():
        print("⚠️ Falha nas migrações, continuando...")

    # Configurar pipeline
    if not await setup_pipeline_configs():
        print("⚠️ Falha na configuração do pipeline, continuando...")

    # Configurar prompts
    if not await setup_prompt_configs():
        print("⚠️ Falha na configuração dos prompts, continuando...")

    print("=" * 50)
    print("🎉 Ambiente de desenvolvimento inicializado!")
    print("💡 Execute: poetry run uvicorn src.api.main:app --reload")


if __name__ == "__main__":
    asyncio.run(main())
