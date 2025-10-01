import os
import sys
from pathlib import Path
from logging.config import fileConfig

from sqlalchemy import create_engine, pool
from alembic import context
from dotenv import load_dotenv

# --- LÓGICA CORRIGIDA PARA CARREGAR O .ENV DE FORMA ROBUSTA ---

# Encontra o caminho absoluto para a pasta raiz do projeto ('backend')
# Path(__file__) é o caminho para este arquivo (env.py)
# .parent é a pasta 'alembic', .parent.parent é a pasta 'backend'
backend_root = Path(__file__).resolve().parent.parent

# Constrói o caminho completo para o arquivo .env na raiz do 'backend'
env_path = backend_root / ".env"

# Carrega o arquivo .env a partir do caminho exato que encontramos
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
    print(f"✅ Variáveis de ambiente carregadas de: {env_path}")
else:
    print(f"⚠️  Aviso: Arquivo .env não encontrado em {env_path}. Tentando carregar do ambiente do sistema.")

# --- O RESTO DO SEU CÓDIGO PERMANECE O MESMO ---

# Adicionar o caminho do 'src' para que o Python encontre os módulos da aplicação
sys.path.append(str(backend_root / "src"))

# Agora que as variáveis estão carregadas, podemos importar a configuração
from src.api.models import Base
from src.core.config import get_settings

# Configuração padrão do Alembic
config = context.config

# Interpreta o arquivo alembic.ini (se não estiver já configurado)
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
settings = get_settings()


def get_database_url():
    """Converte a URL async para sync para o Alembic."""
    url = settings.database_url
    if url.startswith("postgresql+asyncpg://"):
        url = url.replace("postgresql+asyncpg://", "postgresql://")
    return url


def run_migrations_offline() -> None:
    """Executa as migrações em modo 'offline'."""
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Executa as migrações em modo 'online'."""
    connectable = create_engine(get_database_url(), poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()