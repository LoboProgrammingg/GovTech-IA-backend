#!/usr/bin/env python3
"""
Script para backup antes da migração para produção
Execute este script antes de alterar as configurações
"""
import json
import os
import shutil
from datetime import datetime
from pathlib import Path


def create_backup_directory():
    """Cria diretório de backup com timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path(f"backup_production_{timestamp}")
    backup_dir.mkdir(exist_ok=True)

    print(f"📁 Criando backup em: {backup_dir}")
    return backup_dir


def backup_config_files(backup_dir):
    """Faz backup dos arquivos de configuração."""
    print("\n📋 Fazendo backup dos arquivos de configuração...")

    # Arquivos para backup
    config_files = [
        ".env",
        "env.homologation.example",
        "env.production.example",
        "docker/backend/docker-compose.yml",
        "docker/frontend/docker-compose.yml",
        "src/core/config.py",
        "frontend/src/lib/keycloak.ts",
        "frontend/src/contexts/AuthContext.tsx",
        "frontend/src/App.tsx",
        "frontend/src/pages/HomePage.tsx",
    ]

    backed_up_files = []
    for file_path in config_files:
        source_path = Path(file_path)
        if source_path.exists():
            # Criar estrutura de diretórios no backup
            backup_path = backup_dir / file_path
            backup_path.parent.mkdir(parents=True, exist_ok=True)

            # Copiar arquivo
            shutil.copy2(source_path, backup_path)
            backed_up_files.append(file_path)
            print(f"✅ Backup: {file_path}")
        else:
            print(f"⚠️ Arquivo não encontrado: {file_path}")

    return backed_up_files


def backup_docker_images(backup_dir):
    """Faz backup das imagens Docker."""
    print("\n🐳 Fazendo backup das imagens Docker...")

    try:
        # Listar imagens
        import subprocess

        result = subprocess.run(
            ["docker", "images", "--format", "json"], capture_output=True, text=True
        )

        if result.returncode == 0:
            images_info = []
            for line in result.stdout.strip().split("\n"):
                if line:
                    try:
                        image_info = json.loads(line)
                        images_info.append(image_info)
                    except json.JSONDecodeError:
                        continue

            # Salvar informações das imagens
            images_file = backup_dir / "docker_images.json"
            with open(images_file, "w") as f:
                json.dump(images_info, f, indent=2)

            print(f"✅ Informações das imagens salvas em: {images_file}")
            return len(images_info)
        else:
            print("⚠️ Não foi possível listar imagens Docker")
            return 0

    except Exception as e:
        print(f"⚠️ Erro ao fazer backup das imagens Docker: {e}")
        return 0


def backup_environment_info(backup_dir):
    """Faz backup das informações do ambiente atual."""
    print("\n🔍 Fazendo backup das informações do ambiente...")

    env_info = {
        "timestamp": datetime.now().isoformat(),
        "python_version": sys.version,
        "current_directory": str(Path.cwd()),
        "environment_variables": {},
    }

    # Capturar variáveis de ambiente relevantes
    relevant_vars = [
        "ENVIRONMENT",
        "DEBUG",
        "LOG_LEVEL",
        "KEYCLOAK_URL",
        "KEYCLOAK_REALM",
        "KEYCLOAK_CLIENT_ID",
        "NODE_ENV",
    ]

    for var in relevant_vars:
        value = os.getenv(var)
        if value:
            # Mascarar valores sensíveis
            if "SECRET" in var or "KEY" in var or "PASSWORD" in var:
                env_info["environment_variables"][var] = (
                    value[:8] + "..." if len(value) > 8 else "***"
                )
            else:
                env_info["environment_variables"][var] = value

    # Salvar informações do ambiente
    env_file = backup_dir / "environment_info.json"
    with open(env_file, "w") as f:
        json.dump(env_info, f, indent=2)

    print(f"✅ Informações do ambiente salvas em: {env_file}")


def create_restore_script(backup_dir, backed_up_files):
    """Cria script de restauração."""
    print("\n🔄 Criando script de restauração...")

    restore_script = f"""#!/bin/bash
# Script de restauração do backup {backup_dir.name}
# Execute este script para restaurar as configurações

echo "🔄 Iniciando restauração do backup {backup_dir.name}..."

# Restaurar arquivos de configuração
"""

    for file_path in backed_up_files:
        restore_script += f'cp "{backup_dir.name}/{file_path}" "{file_path}"\n'

    restore_script += """
echo "✅ Restauração concluída!"
echo "💡 Reinicie os containers para aplicar as mudanças:"
echo "   docker-compose -f docker/backend/docker-compose.yml down"
echo "   docker-compose -f docker/frontend/docker-compose.yml down"
echo "   docker-compose -f docker/backend/docker-compose.yml up -d"
echo "   docker-compose -f docker/frontend/docker-compose.yml up -d"
"""

    # Salvar script de restauração
    restore_file = backup_dir / "restore.sh"
    with open(restore_file, "w") as f:
        f.write(restore_script)

    # Tornar executável (Linux/Mac)
    try:
        os.chmod(restore_file, 0o755)
    except:
        pass

    print(f"✅ Script de restauração criado: {restore_file}")


def create_restore_powershell(backup_dir, backed_up_files):
    """Cria script de restauração PowerShell para Windows."""
    print("\n🔄 Criando script de restauração PowerShell...")

    restore_script = f"""# Script de restauração do backup {backup_dir.name} (PowerShell)
# Execute este script para restaurar as configurações

Write-Host "🔄 Iniciando restauração do backup {backup_dir.name}..." -ForegroundColor Green

# Restaurar arquivos de configuração
"""

    for file_path in backed_up_files:
        restore_script += (
            f'Copy-Item "{backup_dir.name}/{file_path}" "{file_path}" -Force\n'
        )

    restore_script += """
Write-Host "✅ Restauração concluída!" -ForegroundColor Green
Write-Host "💡 Reinicie os containers para aplicar as mudanças:" -ForegroundColor Cyan
Write-Host "   docker-compose -f docker/backend/docker-compose.yml down" -ForegroundColor White
Write-Host "   docker-compose -f docker/frontend/docker-compose.yml down" -ForegroundColor White
Write-Host "   docker-compose -f docker/backend/docker-compose.yml up -d" -ForegroundColor White
Write-Host "   docker-compose -f docker/frontend/docker-compose.yml up -d" -ForegroundColor White
"""

    # Salvar script de restauração PowerShell
    restore_file = backup_dir / "restore.ps1"
    with open(restore_file, "w") as f:
        f.write(restore_script)

    print(f"✅ Script de restauração PowerShell criado: {restore_file}")


def create_backup_report(backup_dir, backed_up_files, images_count):
    """Cria relatório do backup."""
    print("\n📊 Criando relatório do backup...")

    report = {
        "backup_info": {
            "timestamp": datetime.now().isoformat(),
            "backup_directory": str(backup_dir),
            "total_files": len(backed_up_files),
            "docker_images": images_count,
        },
        "backed_up_files": backed_up_files,
        "instructions": {
            "restore_linux_mac": f"Execute: ./{backup_dir}/restore.sh",
            "restore_windows": f"Execute: .\\{backup_dir}\\restore.ps1",
            "manual_restore": "Copie manualmente os arquivos da pasta de backup para suas localizações originais",
        },
    }

    # Salvar relatório
    report_file = backup_dir / "backup_report.json"
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)

    print(f"✅ Relatório do backup salvo em: {report_file}")


def main():
    """Função principal de backup."""
    print("🚀 Iniciando backup antes da migração para produção...")
    print("=" * 60)

    # Criar diretório de backup
    backup_dir = create_backup_directory()

    # Fazer backup dos arquivos de configuração
    backed_up_files = backup_config_files(backup_dir)

    # Fazer backup das imagens Docker
    images_count = backup_docker_images(backup_dir)

    # Fazer backup das informações do ambiente
    backup_environment_info(backup_dir)

    # Criar scripts de restauração
    create_restore_script(backup_dir, backed_up_files)
    create_restore_powershell(backup_dir, backed_up_files)

    # Criar relatório
    create_backup_report(backup_dir, backed_up_files, images_count)

    # Resumo final
    print("\n📋 Resumo do Backup:")
    print("=" * 50)
    print(f"📁 Diretório: {backup_dir}")
    print(f"📄 Arquivos: {len(backed_up_files)}")
    print(f"🐳 Imagens Docker: {images_count}")
    print(f"🔄 Scripts de restauração: restore.sh, restore.ps1")
    print(f"📊 Relatório: backup_report.json")

    print("\n💡 Próximos Passos:")
    print("1. Configure o arquivo .env para produção")
    print("2. Execute: python scripts/validate-production.py")
    print("3. Se necessário, restaure com: ./backup_production_*/restore.sh")

    print(f"\n✅ Backup concluído com sucesso em: {backup_dir}")


if __name__ == "__main__":
    import sys

    try:
        main()
    except KeyboardInterrupt:
        print("\n⏹️ Backup interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro durante o backup: {e}")
        sys.exit(1)
