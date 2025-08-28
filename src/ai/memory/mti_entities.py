"""
Configuração de entidades da MTI (Empresa Mato-grossense de Tecnologia da Informação)
Extraído dos documentos de planejamento estratégico e diagnóstico.
"""

# Unidades da MTI
MTI_UNITS = [
    'UGGOV',    # Unidade de Gestão Governamental
    'UGPRO',    # Unidade de Gestão de Projetos
    'OUVIDORIA', # Ouvidoria
    'UNIJUR',   # Unidade Jurídica
    'ASSCOM',   # Assessoria de Comunicação
    'UNICRS',   # Unidade de Controle e Riscos
    'UNISECI',  # Unidade de Segurança da Informação
    'DTIC',     # Diretoria de Tecnologia da Informação e Comunicação
    'UGSTI',    # Unidade de Gestão de Sistemas de TI
    'UGITI',    # Unidade de Gestão de Infraestrutura de TI
    'UGSDG',    # Unidade de Gestão de Software e Desenvolvimento
    'UGGDC',    # Unidade de Gestão de Dados e Conectividade
    'UGGDI',    # Unidade de Gestão de Dados e Integração
    'UGARQ',    # Unidade de Gestão de Arquivos
    'DIRC',     # Diretoria de Relacionamento com Cliente
    'UGVEN',    # Unidade de Gestão de Vendas
    'UGEPV',    # Unidade de Gestão de Projetos de Vendas
    'UGENP',    # Unidade de Gestão de Negócios e Projetos
    'UGOFF',    # Unidade de Gestão de Ofertas
    'UGADM',    # Unidade de Gestão Administrativa
    'UGPES',    # Unidade de Gestão de Pessoal
    'UGACO'     # Unidade de Gestão de Acompanhamento
]

# Diretorias da MTI
MTI_DIRECTORATES = [
    'GADP',     # Gestão de Apoio à Diretoria Presidencial
    'DTIC',     # Diretoria de Tecnologia da Informação e Comunicação
    'DIRC',     # Diretoria de Relacionamento com Cliente
    'DAFI',     # Diretoria Administrativa Financeira
    'DIREX'     # Diretoria Executiva
]

# Categorias de Riscos da MTI
MTI_RISK_CATEGORIES = [
    'ESTRATÉGICO',
    'OPERACIONAL',
    'FINANCEIRO',
    'REPUTACIONAL',
    'CONFORMIDADE',
    'INTEGRIDADE',
    'CONFORMIDADE - INTEGRIDADE'
]

# Tipos de Iniciativas da MTI
MTI_INITIATIVE_TYPES = [
    'IMGG_',           # Iniciativas IMGG
    'iESGo_',          # Iniciativas iESGo
    'Risco Estratégico_' # Iniciativas de Risco Estratégico
]

# Sistemas e Plataformas da MTI
MTI_SYSTEMS = [
    'ServiceNow',
    'Portal PMO',
    'Portal do Cliente',
    'Portal de Jornada',
    'MTI Conectado',
    'Sistema de Indicadores'
]

# Processos da MTI
MTI_PROCESSES = [
    'PMP',                    # Processo Mapeado
    'Processo Crítico',
    'Processo Finalístico',
    'Gestão de Projetos',
    'Gestão de Riscos',
    'Gestão de Indicadores'
]

# Objetivos Estratégicos da MTI
MTI_STRATEGIC_OBJECTIVES = [
    'Objetivo 1: Elevar o nível de satisfação do cliente e de imagem institucional',
    'Objetivo 2: Elevar o faturamento',
    'Objetivo 3: Aperfeiçoar a Governança Corporativa',
    'Objetivo 4: Modernizar a infraestrutura de TIC',
    'Objetivo 5: Garantir adequação à Proteção de Dados'
]

# Perspectivas do Planejamento Estratégico
MTI_PERSPECTIVES = [
    'Cliente',
    'Processos Internos',
    'Aprendizado e Crescimento',
    'Financeira'
]

# Mapeamento de Unidades por Diretoria
UNIT_DIRECTORATE_MAPPING = {
    'UGGOV': 'GADP',
    'UGPRO': 'GADP',
    'OUVIDORIA': 'GADP',
    'UNIJUR': 'GADP',
    'ASSCOM': 'GADP',
    'UNICRS': 'GADP',
    'UNISECI': 'GADP',
    'DTIC': 'DTIC',
    'UGSTI': 'DTIC',
    'UGITI': 'DTIC',
    'UGSDG': 'DTIC',
    'UGGDC': 'DTIC',
    'UGGDI': 'DTIC',
    'UGARQ': 'DTIC',
    'DIRC': 'DIRC',
    'UGVEN': 'DIRC',
    'UGEPV': 'DIRC',
    'UGENP': 'DIRC',
    'UGOFF': 'DAFI',
    'UGADM': 'DAFI',
    'UGPES': 'DAFI',
    'UGACO': 'DAFI'
}

# Palavras-chave importantes para contexto
MTI_KEYWORDS = [
    'MTI', 'Empresa Mato-grossense de Tecnologia da Informação',
    'Planejamento Estratégico', 'PE',
    'Plano Anual', 'PTA',
    'Relatório da Ação Governamental', 'RAG',
    'Carta de Serviços ao Cidadão',
    'Código de Conduta e Integridade',
    'Lei Geral de Proteção de Dados', 'LGPD',
    'Lei de Acesso à Informação', 'LAI',
    'Pesquisa de Satisfação',
    'Transparência',
    'Governança Corporativa',
    'Gestão de Riscos',
    'Gestão de Projetos',
    'Gestão de Indicadores',
    'Modernização',
    'Digitalização',
    'Eficiência',
    'Qualidade',
    'Inovação'
] 