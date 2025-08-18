"""conversation storage

Revision ID: 002_conversation_storage
Revises: 001_initial_schema
Create Date: 2025-08-16 15:20:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "002_conversation_storage"
down_revision: Union[str, Sequence[str], None] = "001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Criar tabela de sessões de conversa
    op.create_table(
        "conversation_sessions",
        sa.Column("session_id", sa.String(255), nullable=False),
        sa.Column("user_id", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("last_activity", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("session_metadata", sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint("session_id"),
    )
    op.create_index(op.f("ix_conversation_sessions_session_id"), "conversation_sessions", ["session_id"], unique=True)
    op.create_index(op.f("ix_conversation_sessions_user_id"), "conversation_sessions", ["user_id"], unique=False)
    op.create_index(op.f("ix_conversation_sessions_created_at"), "conversation_sessions", ["created_at"], unique=False)
    op.create_index(op.f("ix_conversation_sessions_last_activity"), "conversation_sessions", ["last_activity"], unique=False)

    # Criar tabela de mensagens
    op.create_table(
        "conversation_messages",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("session_id", sa.String(255), nullable=False),
        sa.Column("role", sa.String(50), nullable=False),  # 'user', 'assistant', 'system'
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("message_order", sa.Integer(), nullable=False),
        sa.Column("message_metadata", sa.JSON(), nullable=True),  # Para entidades extraídas, contexto, etc.
        sa.Column("is_summarized", sa.Boolean(), nullable=False, server_default="false"),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["session_id"], ["conversation_sessions.session_id"], ondelete="CASCADE"),
    )
    op.create_index(op.f("ix_conversation_messages_id"), "conversation_messages", ["id"], unique=False)
    op.create_index(op.f("ix_conversation_messages_session_id"), "conversation_messages", ["session_id"], unique=False)
    op.create_index(op.f("ix_conversation_messages_timestamp"), "conversation_messages", ["timestamp"], unique=False)
    op.create_index(op.f("ix_conversation_messages_role"), "conversation_messages", ["role"], unique=False)

    # Criar tabela de resumos de conversa
    op.create_table(
        "conversation_summaries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("session_id", sa.String(255), nullable=False),
        sa.Column("summary_text", sa.Text(), nullable=False),
        sa.Column("entities", sa.JSON(), nullable=True),  # Entidades extraídas
        sa.Column("context", sa.JSON(), nullable=True),   # Contexto estruturado
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("message_count", sa.Integer(), nullable=False),
        sa.Column("is_current", sa.Boolean(), nullable=False, server_default="true"),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["session_id"], ["conversation_sessions.session_id"], ondelete="CASCADE"),
    )
    op.create_index(op.f("ix_conversation_summaries_id"), "conversation_summaries", ["id"], unique=False)
    op.create_index(op.f("ix_conversation_summaries_session_id"), "conversation_summaries", ["session_id"], unique=False)
    op.create_index(op.f("ix_conversation_summaries_created_at"), "conversation_summaries", ["created_at"], unique=False)

    # Criar tabela de entidades extraídas
    op.create_table(
        "conversation_entities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("session_id", sa.String(255), nullable=False),
        sa.Column("entity_name", sa.String(255), nullable=False),
        sa.Column("entity_type", sa.String(100), nullable=False),  # 'unidade', 'diretor', 'risco', etc.
        sa.Column("first_mentioned", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("last_mentioned", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("mention_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("context", sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["session_id"], ["conversation_sessions.session_id"], ondelete="CASCADE"),
    )
    op.create_index(op.f("ix_conversation_entities_id"), "conversation_entities", ["id"], unique=False)
    op.create_index(op.f("ix_conversation_entities_session_id"), "conversation_entities", ["session_id"], unique=False)
    op.create_index(op.f("ix_conversation_entities_entity_name"), "conversation_entities", ["entity_name"], unique=False)
    op.create_index(op.f("ix_conversation_entities_entity_type"), "conversation_entities", ["entity_type"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_conversation_entities_entity_type"), table_name="conversation_entities")
    op.drop_index(op.f("ix_conversation_entities_entity_name"), table_name="conversation_entities")
    op.drop_index(op.f("ix_conversation_entities_session_id"), table_name="conversation_entities")
    op.drop_index(op.f("ix_conversation_entities_id"), table_name="conversation_entities")
    op.drop_table("conversation_entities")
    
    op.drop_index(op.f("ix_conversation_summaries_created_at"), table_name="conversation_summaries")
    op.drop_index(op.f("ix_conversation_summaries_session_id"), table_name="conversation_summaries")
    op.drop_index(op.f("ix_conversation_summaries_id"), table_name="conversation_summaries")
    op.drop_table("conversation_summaries")
    
    op.drop_index(op.f("ix_conversation_messages_role"), table_name="conversation_messages")
    op.drop_index(op.f("ix_conversation_messages_timestamp"), table_name="conversation_messages")
    op.drop_index(op.f("ix_conversation_messages_session_id"), table_name="conversation_messages")
    op.drop_index(op.f("ix_conversation_messages_id"), table_name="conversation_messages")
    op.drop_table("conversation_messages")
    
    op.drop_index(op.f("ix_conversation_sessions_last_activity"), table_name="conversation_sessions")
    op.drop_index(op.f("ix_conversation_sessions_created_at"), table_name="conversation_sessions")
    op.drop_index(op.f("ix_conversation_sessions_user_id"), table_name="conversation_sessions")
    op.drop_index(op.f("ix_conversation_sessions_session_id"), table_name="conversation_sessions")
    op.drop_table("conversation_sessions") 