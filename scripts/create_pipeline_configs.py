#!/usr/bin/env python3
"""
Script para criar configurações iniciais do pipeline.
Este script deve ser executado após a migração do banco de dados.
"""

import sys
from pathlib import Path

# Adiciona o diretório raiz ao path
sys.path.append(str(Path(__file__).parent.parent))


async def create_initial_configs():
    """Cria configurações iniciais no banco de dados."""
    print("🔄 Criando configurações iniciais do pipeline...")

    try:
        from sqlalchemy import select

        from src.ai.pipeline.config_manager import get_configurations
        from src.api.database import get_db_session
        from src.api.models import PipelineConfig

        async with get_db_session() as db:
            # Obtém configurações padrão
            default_configs = get_configurations()

            for pipeline_type, config in default_configs.items():
                # Verifica se já existe
                result = await db.execute(
                    select(PipelineConfig).where(
                        PipelineConfig.pipeline_type == pipeline_type
                    )
                )
                existing = result.scalar_one_or_none()

                if not existing:
                    # Cria nova configuração
                    new_config = PipelineConfig(
                        pipeline_type=pipeline_type,
                        model=config.get("model", "gemini-2.5-pro"),
                        temperature=int(config.get("temperature", 0.2) * 100),
                        max_output_tokens=config.get("max_output_tokens", 65536),
                        thinking_budget=config.get("thinking_budget", 2000),
                        created_by="system",
                    )
                    db.add(new_config)
                    print(f"✅ Configuração criada: {pipeline_type}")
                else:
                    print(f"ℹ️ Configuração já existe: {pipeline_type}")

            await db.commit()
            print("✅ Configurações iniciais criadas com sucesso!")

    except Exception as e:
        print(f"❌ Erro ao criar configurações iniciais: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


def main():
    """Função principal."""
    print("🚀 Criando configurações iniciais do pipeline...")
    print("=" * 50)

    import asyncio

    asyncio.run(create_initial_configs())

    print()
    print("🎉 Setup concluído com sucesso!")
    print("📋 Endpoints disponíveis:")
    print("   - GET    /api/v1/pipeline-configs/")
    print("   - GET    /api/v1/pipeline-configs/{pipeline_type}")
    print("   - POST   /api/v1/pipeline-configs/")
    print("   - PUT    /api/v1/pipeline-configs/{pipeline_type}")
    print("   - DELETE /api/v1/pipeline-configs/{pipeline_type}")
    print("   - POST   /api/v1/pipeline-configs/sync")
    print("   - POST   /api/v1/pipeline-configs/reset")


if __name__ == "__main__":
    main()
