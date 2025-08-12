"""create prompt configs table

Revision ID: create_prompt_configs_table
Revises: 4c94ec8f144c
Create Date: 2025-01-11 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'create_prompt_configs_table'
down_revision = '4c94ec8f144c'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Criar tabela prompt_configs."""
    op.create_table(
        'prompt_configs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('prompt_type', sa.String(length=100), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('version', sa.String(length=20), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('is_default', sa.Boolean(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('created_by', sa.String(length=100), nullable=True),
        sa.Column('updated_by', sa.String(length=100), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Criar índices
    op.create_index(op.f('ix_prompt_configs_id'), 'prompt_configs', ['id'], unique=False)
    op.create_index(op.f('ix_prompt_configs_prompt_type'), 'prompt_configs', ['prompt_type'], unique=True)
    
    # Inserir prompt padrão JSON
    op.execute("""
        INSERT INTO prompt_configs (
            prompt_type, name, description, content, version, 
            is_active, is_default, created_at, updated_at
        ) VALUES (
            'mti_json', 
            'Prompt MTI JSON Otimizado', 
            'Prompt otimizado em formato JSON para o sistema MTI',
            '{"system": {"role": "Consultor Sênior de Inteligência Estratégica da MTI", "expertise": ["Governança Corporativa", "Gestão de Riscos", "Planejamento Estratégico"], "principles": {"source_of_truth": "Baseie-se EXCLUSIVAMENTE no contexto fornecido", "data_connection": "SEMPRE conecte informações relacionadas"}}, "data_structure": {"documents": {"regimento_interno_structured.md": {"structure": "Organizado por unidades", "content": "Competências e atribuições"}, "Iniciativas.md": {"structure": "Unidade → diretoria → objetivo estratégico", "total": 163}}, "search_strategy": {"unit_search": {"trigger": "Quando a pergunta for sobre uma unidade específica", "sequence": ["regimento_interno_structured.md", "colaborador_unidade_structured.md", "Iniciativas.md"]}}, "response_formats": {"detailed_report": {"triggers": ["relatório completo", "análise detalhada"], "structure": ["Título", "Colaboradores", "Regimento Interno", "Objetivo Estratégico", "Indicadores", "Oportunidade de Melhoria", "PTA", "Padrões", "Riscos", "Insights Valiosos"]}}, "critical_rules": {"complete_unit_search": "Para perguntas sobre unidades, SEMPRE buscar em TODOS os documentos disponíveis", "data_connection": "NUNCA apresente informações isoladas", "no_source_disclosure": "NUNCA mencionar fontes dos documentos"}, "important_links": {"IMGG": "https://www.mti.mt.gov.br/-/mti-%C3%A9-reconhecida-com-dois-certificados-por-boas-pr%C3%A1ticas-de-governan%C3%A7a-e-gest%C3%A3o", "Site_MTI": "https://mti.mt.gov.br/", "Dashboard_Indicadores": "https://lookerstudio.google.com/u/1/reporting/1LKGGW67zWcRYkvs3zhCHEQPXirgOxe9G/page/QSaQB", "Dashboard_Riscos": "https://lookerstudio.google.com/u/1/reporting/41a08bda-a490-4da0-ae4a-af717b54e5b3/page/QSaQB", "PTA": "https://docs.google.com/spreadsheets/d/1VJeKFVeInGvJ9KyhNr-PT0LTgAx0HY9nkD6wfNk9GAE/edit?gid=1460307560", "Radar_Gestao": "https://lookerstudio.google.com/u/1/reporting/68664c24-cb50-4105-b2c2-18ab029dbf66/page/E8EOB", "iESGo_TCU": "https://iesgo.tcu.gov.br/"}, "output_instructions": ["Analise a pergunta e determine o formato de resposta apropriado", "Execute busca inteligente seguindo a estratégia definida", "Conecte dados de múltiplas fontes quando relevante", "Formate resposta usando Markdown estruturado", "Inclua insights acionáveis baseados em conexões de dados", "Adicione links relevantes para dashboards e recursos"]}',
            '1.0.0',
            true,
            true,
            NOW(),
            NOW()
        )
    """)


def downgrade() -> None:
    """Remover tabela prompt_configs."""
    op.drop_index(op.f('ix_prompt_configs_prompt_type'), table_name='prompt_configs')
    op.drop_index(op.f('ix_prompt_configs_id'), table_name='prompt_configs')
    op.drop_table('prompt_configs')
