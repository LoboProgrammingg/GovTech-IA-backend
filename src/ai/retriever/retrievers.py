from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain.prompts import PromptTemplate

from ..logging_config import get_retriever_logger
from . import config_manager
from .default_configs import DEFAULT_RETRIEVER_CONFIGS
from .section import Section

logger = get_retriever_logger()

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
    fetch_k=65,
    rerank_top_n=10,
    use_reranker=True,
):
    """
    Cria uma instância de retriever otimizada para reduzir consumo de tokens.
    """
    logger.debug(f"Criando retriever otimizado para {vectorstore_getter}")

    if not callable(vectorstore_getter):
        logger.error(
            f"❌ vectorstore_getter não é uma função: {type(vectorstore_getter)}"
        )
        return None

    try:
        vectorstore = vectorstore_getter()
        if vectorstore is None:
            logger.warning(
                f"⚠️ Vectorstore retornou None para {vectorstore_getter.__name__}. Collection pode não existir ou estar vazia."
            )
            # Retorna um retriever que sempre retorna lista vazia em vez de None
            return create_empty_retriever()

        # Verifica se o vectorstore tem documentos
        try:
            test_docs = vectorstore.similarity_search("test", k=1)
            if not test_docs:
                logger.warning(
                    f"⚠️ Vectorstore {vectorstore_getter.__name__} não tem documentos. Retornando retriever vazio."
                )
                return create_empty_retriever()
        except Exception as e:
            logger.warning(
                f"⚠️ Erro ao testar vectorstore {vectorstore_getter.__name__}: {e}. Retornando retriever vazio."
            )
            return create_empty_retriever()

        base_retriever = vectorstore.as_retriever(
            search_type=search_type,
            search_kwargs={
                "k": k,
                "fetch_k": fetch_k,
                "lambda_mult": 0.8,
            },
        )

        logger.info(
            f"✅ Retriever otimizado criado para {vectorstore_getter.__name__} com k={k}, fetch_k={fetch_k}"
        )
        return base_retriever
    except Exception as e:
        logger.error(f"❌ Erro ao criar retriever para {vectorstore_getter}: {e}")
        return create_empty_retriever()


def create_empty_retriever():
    """
    Cria um retriever que sempre retorna uma lista vazia.
    Isso evita erros quando um vectorstore não existe ou está vazio.
    """

    class EmptyRetriever:
        def invoke(self, query):
            logger.debug(
                f"EmptyRetriever: retornando lista vazia para query: {query[:50]}..."
            )
            return []

        def get_relevant_documents(self, query):
            return self.invoke(query)

    return EmptyRetriever()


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
    logger.debug(f"Obtendo retriever para seção: {section}")

    if section not in _retriever_cache:
        logger.info(
            f"Retriever não encontrado em cache para seção: {section}, criando novo..."
        )

        config_data = config_manager.get_configuration(section)
        if not config_data:
            logger.error(
                f"Configuração de retriever não encontrada para a seção: {section}"
            )
            return None

        if section not in DEFAULT_RETRIEVER_CONFIGS:
            logger.error(
                f"Getter de vectorstore não encontrado para a seção: {section}"
            )
            return None

        getter = DEFAULT_RETRIEVER_CONFIGS[section][0]
        retriever_instance = create_retriever(getter, **config_data)
        if retriever_instance is None:
            logger.error(f"Não foi possível criar o retriever para a seção: {section}")
            return None

        _retriever_cache[section] = retriever_instance
        logger.info(f"Retriever criado e armazenado em cache para seção: {section}")
    else:
        logger.debug(f"Retriever encontrado em cache para seção: {section}")

    return _retriever_cache[section]


def fetch_connections_optimized(question: str):
    """
    Busca conexões relevantes de forma otimizada, limitando o número de seções consultadas.
    """
    connections = []
    relevant_sections = []

    question_lower = question.lower()

    if any(word in question_lower for word in ["om", "oportunidade", "melhoria"]):
        relevant_sections.extend([Section.OMS])

    if any(
        word in question_lower for word in ["regimento", "atribuição", "competência"]
    ):
        relevant_sections.append(Section.REGIMENTO_INTERNO)

    if any(word in question_lower for word in ["pta", "plano", "trabalho"]):
        relevant_sections.append(Section.PTA)

    if any(word in question_lower for word in ["padrão", "processo"]):
        relevant_sections.append(Section.PADROES)

    if any(word in question_lower for word in ["risco"]):
        relevant_sections.append(Section.RISCOS)

    if not relevant_sections:
        relevant_sections = [Section.REGIMENTO_INTERNO, Section.PTA, Section.OMS]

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
                logger.error(
                    f"Erro ao buscar documentos relevantes para '{section_member.value}': {e}"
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
    logger.debug(f"🔍 Obtendo retriever para seção: {section.value}")

    if section not in DEFAULT_RETRIEVER_CONFIGS:
        logger.error(
            f"❌ Seção {section.value} não encontrada em DEFAULT_RETRIEVER_CONFIGS"
        )
        return None

    vectorstore_getter, default_config = DEFAULT_RETRIEVER_CONFIGS[section]
    logger.debug(f"✅ Configuração encontrada para {section.value}")
    logger.debug(
        f"🔍 vectorstore_getter: {vectorstore_getter} (tipo: {type(vectorstore_getter)})"
    )
    logger.debug(f"🔍 default_config: {default_config}")

    try:
        config_data = config_manager.get_config(section.name)
        if config_data:
            logger.debug(
                f"✅ Usando configuração do config_manager para {section.value}"
            )
            final_config = {**default_config, **config_data}
        else:
            logger.debug(f"✅ Usando configuração padrão para {section.value}")
            final_config = default_config

        logger.debug(f"🔍 final_config: {final_config}")

        retriever = create_retriever(vectorstore_getter, **final_config)
        if retriever:
            logger.info(f"✅ Retriever criado com sucesso para {section.value}")
        else:
            logger.error(f"❌ Falha ao criar retriever para {section.value}")
        return retriever
    except Exception as e:
        logger.error(f"❌ Erro ao criar retriever para {section.value}: {e}")
        logger.error(f"❌ vectorstore_getter: {vectorstore_getter}")
        logger.error(f"❌ Tipo: {type(vectorstore_getter)}")
        return None
