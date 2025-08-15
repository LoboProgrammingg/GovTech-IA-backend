"""initial schema

Revision ID: 001_initial_schema
Revises: 
Create Date: 2025-08-15 13:30:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "001_initial_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Criar tabela pipeline_configs
    op.create_table(
        "pipeline_configs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("pipeline_type", sa.String(), nullable=False),
        sa.Column("model", sa.String(), nullable=False),
        sa.Column("temperature", sa.Integer(), nullable=False),
        sa.Column("max_output_tokens", sa.Integer(), nullable=False),
        sa.Column("thinking_budget", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by", sa.String(), nullable=True),
        sa.Column("updated_by", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_pipeline_configs_id"), "pipeline_configs", ["id"], unique=False)
    op.create_index(op.f("ix_pipeline_configs_pipeline_type"), "pipeline_configs", ["pipeline_type"], unique=True)

    # Criar tabela prompt_configs
    op.create_table(
        "prompt_configs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("prompt_type", sa.String(), nullable=False),
        sa.Column("prompt_template", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by", sa.String(), nullable=True),
        sa.Column("updated_by", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_prompt_configs_id"), "prompt_configs", ["id"], unique=False)
    op.create_index(op.f("ix_prompt_configs_prompt_type"), "prompt_configs", ["prompt_type"], unique=True)

    # Inserir configuração padrão do pipeline
    op.execute("""
        INSERT INTO pipeline_configs (
            pipeline_type, model, temperature, max_output_tokens, 
            thinking_budget, is_active, created_by
        ) VALUES (
            'multi_vectorstore', 'gemini-2.5-pro', 20, 65536, 
            2000, true, 'system'
        )
    """)

    # Inserir configuração padrão de prompt
    op.execute("""
        INSERT INTO prompt_configs (
            prompt_type, prompt_template, is_active, created_by
        ) VALUES (
            'default', 'Você é um assistente útil. Responda de forma clara e concisa.', 
            true, 'system'
        )
    """)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_prompt_configs_prompt_type"), table_name="prompt_configs")
    op.drop_index(op.f("ix_prompt_configs_id"), table_name="prompt_configs")
    op.drop_table("prompt_configs")
    op.drop_index(op.f("ix_pipeline_configs_pipeline_type"), table_name="pipeline_configs")
    op.drop_index(op.f("ix_pipeline_configs_id"), table_name="pipeline_configs")
    op.drop_table("pipeline_configs")
