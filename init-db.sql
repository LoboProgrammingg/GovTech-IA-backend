CREATE EXTENSION IF NOT EXISTS vector;

SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';

CREATE TABLE IF NOT EXISTS db_version (
    id SERIAL PRIMARY KEY,
    version VARCHAR(50) NOT NULL,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);

INSERT INTO db_version (version, description) 
VALUES ('1.0.0', 'Initial setup with pgvector extension')
ON CONFLICT DO NOTHING;

CREATE TABLE IF NOT EXISTS conversation_sessions (
    session_id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_activity TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    session_metadata JSONB
);

CREATE TABLE IF NOT EXISTS conversation_messages (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    message_order INTEGER NOT NULL,
    message_metadata JSONB,
    is_summarized BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (session_id) REFERENCES conversation_sessions(session_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS conversation_summaries (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    summary_text TEXT NOT NULL,
    entities JSONB,
    context JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    message_count INTEGER NOT NULL,
    is_current BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (session_id) REFERENCES conversation_sessions(session_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS conversation_entities (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    entity_name VARCHAR(255) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    first_mentioned TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_mentioned TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    mention_count INTEGER DEFAULT 1,
    context JSONB,
    FOREIGN KEY (session_id) REFERENCES conversation_sessions(session_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_conversation_sessions_user_id ON conversation_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_conversation_sessions_created_at ON conversation_sessions(created_at);
CREATE INDEX IF NOT EXISTS idx_conversation_sessions_last_activity ON conversation_sessions(last_activity);
CREATE INDEX IF NOT EXISTS idx_conversation_messages_session_id ON conversation_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_conversation_messages_timestamp ON conversation_messages(timestamp);
CREATE INDEX IF NOT EXISTS idx_conversation_messages_role ON conversation_messages(role);
CREATE INDEX IF NOT EXISTS idx_conversation_summaries_session_id ON conversation_summaries(session_id);
CREATE INDEX IF NOT EXISTS idx_conversation_entities_session_id ON conversation_entities(session_id);
CREATE INDEX IF NOT EXISTS idx_conversation_entities_entity_name ON conversation_entities(entity_name);
CREATE INDEX IF NOT EXISTS idx_conversation_entities_entity_type ON conversation_entities(entity_type);

-- Criar tabela pipeline_configs
CREATE TABLE IF NOT EXISTS pipeline_configs (
    id SERIAL PRIMARY KEY,
    pipeline_type VARCHAR(100) NOT NULL UNIQUE,
    model VARCHAR(100) NOT NULL,
    temperature INTEGER NOT NULL,
    max_output_tokens INTEGER NOT NULL,
    thinking_budget INTEGER NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE,
    created_by VARCHAR(100),
    updated_by VARCHAR(100)
);

-- Criar índices para pipeline_configs
CREATE INDEX IF NOT EXISTS ix_pipeline_configs_id ON pipeline_configs (id);
CREATE INDEX IF NOT EXISTS ix_pipeline_configs_pipeline_type ON pipeline_configs (pipeline_type);

-- Inserir configuração padrão do pipeline
INSERT INTO pipeline_configs (
    pipeline_type, model, temperature, max_output_tokens, 
    thinking_budget, is_active, created_by
) VALUES (
    'multi_vectorstore', 'gemini-2.5-pro', 20, 65536, 
    2000, true, 'system'
) ON CONFLICT (pipeline_type) DO NOTHING;

-- Criar tabela prompt_configs
CREATE TABLE IF NOT EXISTS prompt_configs (
    id SERIAL PRIMARY KEY,
    prompt_type VARCHAR(100) NOT NULL UNIQUE,
    prompt_template TEXT NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
    updated_at TIMESTAMP WITH TIME ZONE,
    created_by VARCHAR(100),
    updated_by VARCHAR(100)
);

-- Criar índices para prompt_configs
CREATE INDEX IF NOT EXISTS ix_prompt_configs_id ON prompt_configs (id);
CREATE INDEX IF NOT EXISTS ix_prompt_configs_prompt_type ON prompt_configs (prompt_type);

-- Inserir configuração padrão de prompt
INSERT INTO prompt_configs (
    prompt_type, prompt_template, is_active, created_by
) VALUES (
    'default', 'Você é um assistente útil. Responda de forma clara e concisa.', 
    true, 'system'
) ON CONFLICT (prompt_type) DO NOTHING;

SELECT 'Database initialized successfully with pgvector extension, conversation tables, and pipeline configurations' as status; 