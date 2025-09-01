from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class PipelineConfig(Base):
    """Modelo para configurações do pipeline de IA."""

    __tablename__ = "pipeline_configs"

    id = Column(Integer, primary_key=True, index=True)
    pipeline_type = Column(String(100), nullable=False, index=True, unique=True)
    model = Column(String(100), nullable=False)
    temperature = Column(Integer, nullable=False)  # Multiplicado por 100 para precisão
    max_output_tokens = Column(Integer, nullable=False)
    thinking_budget = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(100), nullable=True)
    updated_by = Column(String(100), nullable=True)


class PromptConfig(Base):
    """Modelo para configurações de prompts."""

    __tablename__ = "prompt_configs"
    id = Column(Integer, primary_key=True, index=True)
    prompt_type = Column(String(100), nullable=False, index=True, unique=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=False)
    version = Column(String(20), nullable=False, default="1.0.0")
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)
    metadata_json = Column(Text, nullable=True)  # JSON string para metadados
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(100), nullable=True)
    updated_by = Column(String(100), nullable=True)


class ConversationSession(Base):
    """Modelo para sessões de conversa."""

    __tablename__ = "conversation_sessions"

    session_id = Column(String(255), primary_key=True, index=True)
    user_id = Column(String(255), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_activity = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    session_metadata = Column(JSON, nullable=True)

    messages = relationship("ConversationMessage", back_populates="session", cascade="all, delete-orphan")
    summaries = relationship("ConversationSummary", back_populates="session", cascade="all, delete-orphan")
    entities = relationship("ConversationEntity", back_populates="session", cascade="all, delete-orphan")


class ConversationMessage(Base):
    """Modelo para mensagens de conversa."""

    __tablename__ = "conversation_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), ForeignKey("conversation_sessions.session_id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(50), nullable=False, index=True)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    message_order = Column(Integer, nullable=False)
    message_metadata = Column(JSON, nullable=True)
    is_summarized = Column(Boolean, default=False, nullable=False)

    session = relationship("ConversationSession", back_populates="messages")


class ConversationSummary(Base):
    """Modelo para resumos de conversa."""

    __tablename__ = "conversation_summaries"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), ForeignKey("conversation_sessions.session_id", ondelete="CASCADE"), nullable=False, index=True)
    summary_text = Column(Text, nullable=False)
    entities = Column(JSON, nullable=True)
    context = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    message_count = Column(Integer, nullable=False)
    is_current = Column(Boolean, default=True, nullable=False)

    session = relationship("ConversationSession", back_populates="summaries")


class ConversationEntity(Base):
    """Modelo para entidades extraídas das conversas."""

    __tablename__ = "conversation_entities"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), ForeignKey("conversation_sessions.session_id", ondelete="CASCADE"), nullable=False, index=True)
    entity_name = Column(String(255), nullable=False, index=True)
    entity_type = Column(String(100), nullable=False, index=True)
    first_mentioned = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_mentioned = Column(DateTime, default=datetime.utcnow, nullable=False)
    mention_count = Column(Integer, default=1, nullable=False)
    context = Column(JSON, nullable=True)

    session = relationship("ConversationSession", back_populates="entities")
