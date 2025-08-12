#!/usr/bin/env python3
"""
Script para setup automático das configurações do pipeline.
Este script é executado automaticamente no startup da aplicação.
"""

import asyncio
import sys
from pathlib import Path

# Adiciona o diretório raiz ao path
sys.path.append(str(Path(__file__).parent.parent))


async def setup_pipeline_automatically():
    """Setup automático das configurações do pipeline."""
    print("🔄 Setup automático das configurações do pipeline...")

    try:
        from src.ai.pipeline.config_manager import initialize_configs

        # Executa inicialização automática
        await initialize_configs()
        print("✅ Setup automático concluído com sucesso!")

    except Exception as e:
        print(f"⚠️ Erro no setup automático: {e}")
        print("ℹ️ A aplicação continuará com configurações padrão")


def run_setup():
    """Executa o setup de forma síncrona."""
    try:
        asyncio.run(setup_pipeline_automatically())
    except Exception as e:
        print(f"❌ Erro fatal no setup: {e}")


if __name__ == "__main__":
    run_setup()
