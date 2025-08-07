-- Script de inicialização do banco de dados PostgreSQL com pgvector
-- Este script é executado automaticamente quando o container PostgreSQL é criado

-- Criar a extensão pgvector se não existir
CREATE EXTENSION IF NOT EXISTS vector;

-- Verificar se a extensão foi criada corretamente
SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';

-- Criar tabela de controle de versão do banco (opcional)
CREATE TABLE IF NOT EXISTS db_version (
    id SERIAL PRIMARY KEY,
    version VARCHAR(50) NOT NULL,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);

-- Inserir versão atual
INSERT INTO db_version (version, description) 
VALUES ('1.0.0', 'Initial setup with pgvector extension')
ON CONFLICT DO NOTHING;

-- Verificar configuração
SELECT 'Database initialized successfully with pgvector extension' as status; 