from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain.prompts import PromptTemplate

from . import config_manager
from .default_configs import DEFAULT_RETRIEVER_CONFIGS
from .section import Section

prompt_template = PromptTemplate(
    input_variables=["section", "question", "connections"],
    template="""\
    Você está lidando com informações relacionadas à seção: {section}.

    Pergunta: {question}

    Conexões relevantes com outros documentos:
    {connections}

    Por favor, forneça uma resposta clara e bem detalhada com base nos dados disponíveis.
    """,
)


def create_optimized_retriever(
    vectorstore_getter,
    search_type="mmr",
    k=15,
    fetch_k=40,
    rerank_top_n=10,
    use_reranker=True,
):
    """
    Cria uma instância de retriever otimizada para reduzir consumo de tokens.
    """
    vectorstore = vectorstore_getter()
    if vectorstore is None:
        print(
            f"⚠️ Falha ao obter vectorstore para {vectorstore_getter.__name__}. O retriever pode não funcionar."
        )
        return None

    # Retriever otimizado com MMR para diversidade e relevância
    base_retriever = vectorstore.as_retriever(
        search_type=search_type, 
        search_kwargs={
            "k": k, 
            "fetch_k": fetch_k,
            "lambda_mult": 0.8  # Aumenta relevância sobre diversidade
        }
    )

    print(
        f"✅ Retriever otimizado criado para {vectorstore_getter.__name__} com k={k}, fetch_k={fetch_k}."
    )
    
    return base_retriever


def create_retriever(
    vectorstore_getter,
    search_type="mmr",
    k=15,
    fetch_k=40,
    rerank_top_n=10,
    use_reranker=True,
):
    """
    Cria uma instância de retriever (com ou sem reranker) com base nos parâmetros fornecidos.
    """
    return create_optimized_retriever(
        vectorstore_getter, search_type, k, fetch_k, rerank_top_n, use_reranker
    )


_retriever_cache = {}


def get_retriever(section: Section):
    """
    Obtém uma instância de retriever para a seção especificada, usando a configuração atual.
    Utiliza um cache para evitar a recriação em chamadas subsequentes, a menos que a config mude.
    """
    if section not in _retriever_cache:
        config_data = config_manager.get_configuration(section)
        if not config_data:
            print(f"❌ Configuração de retriever não encontrada para a seção: {section}")
            return None

        if section not in DEFAULT_RETRIEVER_CONFIGS:
            print(f"❌ Getter de vectorstore não encontrado para a seção: {section}")
            return None

        getter = DEFAULT_RETRIEVER_CONFIGS[section][0]
        retriever_instance = create_retriever(getter, **config_data)
        if retriever_instance is None:
            print(f"⚠️ Não foi possível criar o retriever para a seção: {section}")
            return None

        _retriever_cache[section] = retriever_instance

    return _retriever_cache[section]


def fetch_connections_optimized(question: str):
    """
    Busca conexões relevantes de forma otimizada, limitando o número de seções consultadas.
    """
    connections = []
    relevant_sections = []
    
    # Identifica seções mais relevantes baseado na pergunta
    question_lower = question.lower()
    
    # Limita a busca a no máximo 3 seções mais relevantes
    if any(word in question_lower for word in ['om', 'oportunidade', 'melhoria']):
        relevant_sections.extend([Section.OMS])
    
    if any(word in question_lower for word in ['regimento', 'atribuição', 'competência']):
        relevant_sections.append(Section.REGIMENTO_INTERNO)
    
    if any(word in question_lower for word in ['pta', 'plano', 'trabalho']):
        relevant_sections.append(Section.PTA)
    
    if any(word in question_lower for word in ['padrão', 'processo']):
        relevant_sections.append(Section.PADROES)
    
    if any(word in question_lower for word in ['risco']):
        relevant_sections.append(Section.RISCOS)
    
    # Se não identificou seções específicas, busca apenas nas principais
    if not relevant_sections:
        relevant_sections = [Section.REGIMENTO_INTERNO, Section.PTA, Section.OMS]
    
    # Limita a 3 seções para reduzir tokens
    relevant_sections = relevant_sections[:3]
    
    for section_member in relevant_sections:
        retriever = get_retriever(section_member)
        if retriever:
            try:
                relevant_docs = retriever.invoke(question)
                if relevant_docs:
                    connections.append(
                        f"Dados relacionados encontrados no vectorstore '{section_member.value}'."
                    )
            except Exception as e:
                print(
                    f"⚠️ Erro ao buscar documentos relevantes para '{section_member.value}': {e}"
                )

    return (
        connections
        if connections
        else [
            "Nenhuma conexão com outros documentos foi identificada como relevante para esta pergunta."
        ]
    )


def fetch_connections(question: str):
    """
    Busca conexões relevantes entre diferentes seções usando estratégia de busca inteligente.
    """
    return fetch_connections_optimized(question)


def answer_with_connections(section_name: str, question: str, llm_model):
    try:
        section = Section[section_name.upper()]
    except KeyError:
        valid_sections = ", ".join([s.name for s in Section])
        return f"Seção desconhecida: '{section_name}'. Forneça uma seção válida entre: {valid_sections}."

    retriever = get_retriever(section)
    if not retriever:
        return f"Não foi possível carregar o retriever para a seção '{section_name}'."

    connections = fetch_connections(question)
    connections_text = "\n".join(connections)

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm_model,
        retriever=retriever,
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt_template},
        return_source_documents=True,
    )

    result = qa_chain.invoke(
        {
            "query": question,
            "section": section.value,
            "connections": connections_text,
        }
    )

    return result["result"]


def get_retriever_for_section(section: Section):
    if section not in DEFAULT_RETRIEVER_CONFIGS:
        return None

    vectorstore_getter, config = DEFAULT_RETRIEVER_CONFIGS[section]
    return create_retriever(vectorstore_getter, **config)
