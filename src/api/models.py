from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base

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
