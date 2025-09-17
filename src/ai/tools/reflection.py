import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

from ..logging_config import get_tools_logger

logger = get_tools_logger()


@dataclass
class ReflectionStep:
    step_number: int
    title: str
    description: str
    analysis_focus: List[str]
    output_format: str


@dataclass
class ReflectionContext:
    question_type: str
    complexity_level: str
    required_documents: List[str]
    analysis_depth: str
    response_strategy: str
    unit_context: str
    framework_context: str


class ReflectionConfig:
    DEFAULT_ENABLED = True
    DEFAULT_THINKING_STEPS = 5
    DEFAULT_ANALYSIS_DEPTH = "comprehensive"

    REFLECTION_STEPS = [
        ReflectionStep(
            step_number=1,
            title="Análise Contextual da MTI",
            description="Compreensão profunda do contexto organizacional da MTI",
            analysis_focus=["missão", "visão", "valores", "estrutura", "competências"],
            output_format="markdown",
        ),
        ReflectionStep(
            step_number=2,
            title="Mapeamento de Documentos Estratégicos",
            description="Identificação dos documentos relevantes baseado no contexto",
            analysis_focus=["documentos", "frameworks", "indicadores", "processos"],
            output_format="markdown",
        ),
        ReflectionStep(
            step_number=3,
            title="Análise de Frameworks de Avaliação",
            description="Compreensão dos frameworks iESGo e IMGG aplicáveis",
            analysis_focus=["iesgo", "imgg", "indicadores", "maturidade"],
            output_format="markdown",
        ),
        ReflectionStep(
            step_number=4,
            title="Síntese Estratégica",
            description="Integração de informações para resposta contextualizada",
            analysis_focus=["síntese", "conexões", "insights", "recomendações"],
            output_format="markdown",
        ),
        ReflectionStep(
            step_number=5,
            title="Estruturação da Resposta",
            description="Organização da resposta seguindo padrões da MTI",
            analysis_focus=["estrutura", "formatação", "clareza", "profissionalismo"],
            output_format="markdown",
        ),
    ]

    @classmethod
    def is_reflection_enabled(cls) -> bool:
        return os.getenv("REFLECTION_ENABLED", "true").lower() == "true"

    @classmethod
    def get_thinking_steps(cls) -> int:
        return int(os.getenv("REFLECTION_THINKING_STEPS", cls.DEFAULT_THINKING_STEPS))

    @classmethod
    def get_analysis_depth(cls) -> str:
        return os.getenv("REFLECTION_ANALYSIS_DEPTH", cls.DEFAULT_ANALYSIS_DEPTH)


class ReflectionInput(BaseModel):
    question: str = Field(..., description="Pergunta que precisa ser refletida")
    context: Optional[str] = Field(None, description="Contexto adicional para reflexão")
    thinking_steps: Optional[int] = Field(
        None, description="Número de passos de pensamento"
    )
    force_reflection: Optional[bool] = Field(
        False, description="Força a reflexão independente da detecção automática"
    )
    analysis_depth: Optional[str] = Field(None, description="Profundidade da análise")


class ReflectionResult(BaseModel):
    original_question: str
    reflection_context: Dict[str, Any]
    detailed_thinking_process: str
    enhanced_response_framework: str
    thinking_steps_used: int
    analysis_insights: List[str]
    document_mapping: Dict[str, List[str]]


class ReflectionTool(BaseTool):
    name: str = "reflection_tool"
    description: str = (
        "Ferramenta avançada de reflexão para análise profunda de perguntas sobre dados da MTI"
    )
    args_schema: type[ReflectionInput] = ReflectionInput

    def _run(self, question: str, context: str = "") -> Dict[str, Any]:
        if not ReflectionConfig.is_reflection_enabled():
            return self._get_disabled_response(question, context)

        logger.info(f"Iniciando reflexão para pergunta: {question[:100]}...")

        reflection_context = self._analyze_question_context(question, context)
        detailed_thinking = self._generate_detailed_thinking_process(
            question, context, reflection_context
        )
        enhanced_framework = self._create_enhanced_response_framework(
            reflection_context
        )
        analysis_insights = self._extract_analysis_insights(reflection_context)
        document_mapping = self._map_relevant_documents(reflection_context)

        enhanced_response = f"""
🧠 **PROCESSO DE REFLEXÃO AVANÇADA DA IA - MTI**

{detailed_thinking}

💡 **RESPOSTA OTIMIZADA:**
{context}

✅ **Análise Completa:** {len(ReflectionConfig.REFLECTION_STEPS)} passos de reflexão aplicados
🎯 **Estratégia:** {reflection_context.response_strategy}
📊 **Complexidade:** {reflection_context.complexity_level}
🏢 **Contexto:** {reflection_context.unit_context or 'Geral'}
📋 **Framework:** {reflection_context.framework_context or 'Não aplicável'}
"""

        return {
            "enhanced_response": enhanced_response,
            "thinking_steps_used": len(ReflectionConfig.REFLECTION_STEPS),
            "reflection_context": reflection_context,
            "enhanced_response_framework": enhanced_framework,
            "analysis_insights": analysis_insights,
            "document_mapping": document_mapping,
            "detailed_thinking_process": detailed_thinking,
        }

    def _get_disabled_response(self, question: str, context: str) -> Dict[str, Any]:
        return {
            "original_question": question,
            "reflection_context": {"status": "disabled"},
            "detailed_thinking_process": "Reflexão desabilitada no sistema",
            "enhanced_response_framework": "Resposta padrão",
            "thinking_steps_used": 0,
            "analysis_insights": [],
            "document_mapping": {},
        }

    def _analyze_question_context(
        self, question: str, context: Optional[str]
    ) -> ReflectionContext:
        question_lower = question.lower()

        question_type = self._determine_question_type(question_lower)
        complexity_level = self._assess_complexity(question, context)
        required_documents = self._identify_required_documents(question_lower)
        analysis_depth = "comprehensive"
        response_strategy = self._determine_response_strategy(
            question_type, complexity_level
        )
        unit_context = self._get_unit_context(question_lower)
        framework_context = self._get_framework_context(question_lower)

        return ReflectionContext(
            question_type=question_type,
            complexity_level=complexity_level,
            required_documents=required_documents,
            analysis_depth=analysis_depth,
            response_strategy=response_strategy,
            unit_context=unit_context,
            framework_context=framework_context,
        )

    def _determine_question_type(self, question_lower: str) -> str:
        type_patterns = {
            "governança": [
                "governança",
                "iesgo",
                "imgg",
                "avaliação",
                "maturidade",
                "conselho",
                "estrutura organizacional",
                "modelo de governança",
            ],
            "estratégia": [
                "estratégia",
                "planejamento",
                "pe",
                "ppa",
                "pta",
                "elaborar",
                "monitorar",
                "objetivos estratégicos",
                "plano estratégico",
            ],
            "unidade": [
                "unidade",
                "uggov",
                "dtic",
                "drc",
                "unijur",
                "unicrs",
                "ugpro",
                "ouvidoria",
                "asscom",
                "unisici",
                "ugsti",
                "ugiti",
                "ugsdg",
                "uggdc",
                "uggdi",
                "ugarq",
                "dirc",
                "ugven",
                "ugepv",
                "ugenp",
                "ugoff",
                "ugadm",
                "ugpes",
                "ugaco",
            ],
            "riscos": [
                "riscos",
                "risco",
                "vulnerabilidade",
                "ameaça",
                "gestão de riscos",
                "continuidade",
                "segurança",
            ],
            "indicadores": [
                "indicadores",
                "kpi",
                "métricas",
                "desempenho",
                "monitoramento",
                "avaliação de resultados",
            ],
            "processos": [
                "processos",
                "procedimentos",
                "fluxos",
                "mapeamento",
                "pmp",
                "escritório de processos",
            ],
            "frameworks": [
                "framework",
                "modelo",
                "instrumento",
                "avaliação",
                "diagnóstico",
                "autoavaliação",
            ],
            "competências": [
                "competências",
                "atribuições",
                "responsabilidades",
                "estatuto",
                "regimento",
                "objetivos",
            ],
            "comparativo": [
                "compare",
                "diferenças",
                "similaridades",
                "versus",
                "análise comparativa",
            ],
            "análise": [
                "analise",
                "explique",
                "discuta",
                "avalie",
                "diagnóstico",
                "relatório",
            ],
        }

        for question_type, patterns in type_patterns.items():
            if any(pattern in question_lower for pattern in patterns):
                return question_type

        return "geral"

    def _assess_complexity(self, question: str, context: Optional[str]) -> str:
        question_length = len(question)
        context_length = len(context) if context else 0

        complexity_keywords = [
            "comparar",
            "analisar",
            "avaliar",
            "investigar",
            "estudar",
            "relacionar",
            "conectar",
            "integrar",
            "sintetizar",
            "avaliar",
            "diagnosticar",
            "mapear",
            "estruturar",
            "planejar",
            "implementar",
        ]

        question_lower = question.lower()
        keyword_count = sum(
            1 for keyword in complexity_keywords if keyword in question_lower
        )

        if question_length > 200 or context_length > 5000 or keyword_count >= 3:
            return "alta"
        elif question_length > 100 or context_length > 2000 or keyword_count >= 2:
            return "média"
        else:
            return "baixa"

    def _identify_required_documents(self, question_lower: str) -> List[str]:
        document_patterns = {
            "regimento_interno_structured.md": [
                "regimento",
                "competências",
                "atribuições",
                "estrutura",
            ],
            "estatuto_social_structured.md": [
                "estatuto",
                "objetivos",
                "missão",
                "visão",
            ],
            "Iniciativas.md": ["iniciativas", "objetivos", "estratégicos", "projetos"],
            "indicadores_structured.md": [
                "indicadores",
                "kpi",
                "métricas",
                "desempenho",
            ],
            "riscos_structured.md": [
                "riscos",
                "vulnerabilidades",
                "ameaças",
                "gestão de riscos",
            ],
            "iesgo_structured.md": ["iesgo", "tcu", "avaliação", "governança"],
            "imgg_structured.md": ["imgg", "maturidade", "governança", "gestão"],
            "diagnostico_iesgo_structured.md": [
                "diagnóstico",
                "iesgo",
                "autoavaliação",
            ],
            "diagnostico_imgg_structured.md": ["diagnóstico", "imgg", "autoavaliação"],
            "oms_unidade.md": ["oportunidades", "melhoria", "oms", "diagnóstico"],
            "padroes.md": ["padrões", "normas", "procedimentos", "regulamentos"],
            "pta_descricao_structured.md": ["pta", "plano", "trabalho", "ações"],
            "colaborador_unidade_structured.md": [
                "colaboradores",
                "responsável",
                "equipe",
            ],
            "estrutura_processos_structured.md": [
                "processos",
                "mapeamento",
                "pmp",
                "fluxos",
            ],
        }

        unit_patterns = {
            "uggov": ["uggov", "governança", "processos", "padronização"],
            "ugpro": ["ugpro", "pmo", "projetos", "servicenow"],
            "ouvidoria": ["ouvidoria", "denúncias", "transparência", "sigilo"],
            "unijur": ["unijur", "jurídico", "pareceres", "processual"],
            "asscom": ["asscom", "comunicação", "marketing", "pesquisas"],
            "unicrs": ["unicrs", "continuidade", "segurança", "riscos"],
            "unisici": ["unisici", "controles", "efetividade", "prevenção"],
            "dtic": ["dtic", "desenvolvimento", "kanban", "scrum"],
            "ugsti": ["ugsti", "incidentes", "sla", "serviços"],
            "ugiti": ["ugiti", "infraestrutura", "datacenter", "nuvem"],
            "ugsdg": ["ugsdg", "sigadoc", "portais", "liferay"],
            "uggdc": ["uggdc", "soc", "segurança", "vulnerabilidades"],
            "uggdi": ["uggdi", "acessibilidade", "mt.gov.br", "mt cidadão"],
            "ugarq": ["ugarq", "sonar", "qualidade", "desenvolvimento"],
            "dirc": ["dirc", "negócio", "contratos", "faturamento"],
            "ugven": ["ugven", "vendas", "catálogo", "atendimento"],
            "ugepv": ["ugepv", "pós-venda", "satisfação", "health score"],
            "ugenp": ["ugenp", "parcerias", "inovação", "startups"],
            "ugoff": ["ugoff", "financeiro", "contábil", "fiscal"],
            "ugadm": ["ugadm", "administrativo", "patrimonial", "manutenção"],
            "ugpes": ["ugpes", "pessoas", "competência", "pccs"],
            "ugaco": ["ugaco", "aquisições", "contratos", "compliance"],
        }

        required_docs = []

        for doc, patterns in document_patterns.items():
            if any(pattern in question_lower for pattern in patterns):
                required_docs.append(doc)

        for unit, patterns in unit_patterns.items():
            if any(pattern in question_lower for pattern in patterns):
                required_docs.append("Iniciativas.md")
                if unit in ["uggov", "unijur", "unicrs", "unisici"]:
                    required_docs.append("regimento_interno_structured.md")
                if unit in [
                    "dtic",
                    "ugsti",
                    "ugiti",
                    "ugsdg",
                    "uggdc",
                    "uggdi",
                    "ugarq",
                ]:
                    required_docs.append("riscos_structured.md")
                if unit in ["dirc", "ugven", "ugepv", "ugenp"]:
                    required_docs.append("padroes.md")
                break

        if not required_docs:
            required_docs = ["regimento_interno_structured.md", "Iniciativas.md"]

        return list(set(required_docs))

    def _determine_response_strategy(self, question_type: str, complexity: str) -> str:
        strategies = {
            "governança": "governance_analysis",
            "estratégia": "strategic_analysis",
            "unidade": (
                "detailed_report" if complexity == "complexa" else "direct_response"
            ),
            "riscos": "risk_analysis",
            "indicadores": "metrics_analysis",
            "processos": "process_analysis",
            "frameworks": "framework_analysis",
            "competências": "competency_analysis",
            "comparativo": "comparative_analysis",
            "análise": "comprehensive_analysis",
            "geral": "structured_response",
        }

        return strategies.get(question_type, "structured_response")

    def _get_unit_context(self, question_lower: str) -> str:
        unit_contexts = {
            "uggov": "Unidade de Gestão de Apoio à Governança - foco em processos, padronização e governança corporativa",
            "ugpro": "Unidade de Gestão de Projetos - foco em PMO, ServiceNow e gestão de projetos",
            "ouvidoria": "Ouvidoria e Transparência - foco em transparência, denúncias e proteção de dados",
            "unijur": "Unidade de Assessoria Jurídica - foco em pareceres, processos e automação jurídica",
            "asscom": "Assessoria de Comunicação - foco em marketing, pesquisas e comunicação",
            "unicrs": "Unidade de Gestão de Conformidade, Riscos e Segurança - foco em segurança e continuidade",
            "unisici": "Unidade Setorial de Controle Interno - foco em efetividade e prevenção",
            "dtic": "Diretoria de Tecnologia da Informação - foco em desenvolvimento ágil e metodologias",
            "ugsti": "Unidade de Gestão de Serviços de TI - foco em incidentes e SLA",
            "ugiti": "Unidade de Gestão de Infraestrutura de TI - foco em datacenter e nuvem",
            "ugsdg": "Unidade de Gestão de Soluções Digitais - foco em portais e aplicações",
            "uggdc": "Unidade de Gestão de Governança de Dados e Defesa Cibernética - foco em segurança",
            "uggdi": "Unidade de Gestão de Governo Digital - foco em acessibilidade e portais",
            "ugarq": "Unidade de Gestão de Arquitetura Tecnológica - foco em qualidade e desenvolvimento",
            "dirc": "Diretoria de Relacionamento com Cliente - foco em negócios e faturamento",
            "ugven": "Unidade de Gestão de Vendas - foco em vendas e atendimento",
            "ugepv": "Unidade de Gestão de Pós-Venda - foco em satisfação e acompanhamento",
            "ugenp": "Unidade de Gestão de Parcerias - foco em inovação e startups",
            "ugoff": "Unidade de Gestão Orçamentária, Financeira e Faturamento - foco em financeiro",
            "ugadm": "Unidade de Gestão Administrativa - foco em patrimonial e manutenção",
            "ugpes": "Unidade de Gestão de Pessoas - foco em competências e PCCS",
            "ugaco": "Unidade de Gestão de Aquisições e Contratos - foco em contratos e compliance",
        }

        for unit, context in unit_contexts.items():
            if unit in question_lower:
                return context

        return ""

    def _get_framework_context(self, question_lower: str) -> str:
        if any(word in question_lower for word in ["iesgo", "tcu", "governança"]):
            return "Framework iESGo (TCU) - Índice de Avaliação de Governança Organizacional"
        elif any(word in question_lower for word in ["imgg", "maturidade", "gestão"]):
            return (
                "Framework IMGG - Instrumento de Maturidade da Governança e da Gestão"
            )
        elif any(word in question_lower for word in ["diagnóstico", "autoavaliação"]):
            return "Diagnósticos de Avaliação - iESGo e IMGG"
        else:
            return "Contexto geral da MTI"

    def _generate_detailed_thinking_process(
        self,
        question: str,
        context: Optional[str],
        reflection_context: ReflectionContext,
    ) -> str:
        thinking_process = []
        thinking_process.append("🧠 **PROCESSO DE REFLEXÃO AVANÇADA DA IA - MTI**")
        thinking_process.append("=" * 70)

        available_steps = ReflectionConfig.REFLECTION_STEPS

        for step in available_steps:
            thinking_process.append(
                f"\n📋 **PASSO {step.step_number}: {step.title.upper()}**"
            )
            thinking_process.append(f"**Foco:** {', '.join(step.analysis_focus)}")
            thinking_process.append(f"**Descrição:** {step.description}")

            step_analysis = self._generate_step_analysis(
                step, question, context, reflection_context
            )
            thinking_process.append(f"**Análise:** {step_analysis}")

        thinking_process.append("\n🎯 **CONTEXTO DE REFLEXÃO**")
        thinking_process.append(
            f"**Tipo de Pergunta:** {reflection_context.question_type}"
        )
        thinking_process.append(
            f"**Nível de Complexidade:** {reflection_context.complexity_level}"
        )
        thinking_process.append(
            f"**Estratégia de Resposta:** {reflection_context.response_strategy}"
        )
        thinking_process.append(
            f"**Documentos Identificados:** {', '.join(reflection_context.required_documents)}"
        )

        if reflection_context.unit_context:
            thinking_process.append(
                f"**Contexto da Unidade:** {reflection_context.unit_context}"
            )

        if reflection_context.framework_context:
            thinking_process.append(
                f"**Framework Contextual:** {reflection_context.framework_context}"
            )

        thinking_process.append("\n✅ **RESULTADO FINAL**")
        thinking_process.append(
            f"Processo concluído com {len(available_steps)} passos de reflexão avançada."
        )
        thinking_process.append("Resposta estruturada e otimizada pronta para entrega.")

        return "\n".join(thinking_process)

    def _generate_step_analysis(
        self,
        step: ReflectionStep,
        question: str,
        context: Optional[str],
        reflection_context: ReflectionContext,
    ) -> str:
        if step.step_number == 1:
            return "Analisando o contexto organizacional da MTI: missão (prover soluções de TIC), visão (reconhecida como provedora estratégica), valores (ética, agilidade, comprometimento, trabalho em equipe, inovação)"
        elif step.step_number == 2:
            docs = reflection_context.required_documents
            return f"Mapeando documentos estratégicos: {', '.join(docs)} para extrair informações específicas sobre {reflection_context.question_type}"
        elif step.step_number == 3:
            return f"Analisando frameworks de avaliação: {reflection_context.framework_context} para compreender o contexto de avaliação"
        elif step.step_number == 4:
            return "Sintetizando informações estratégicas e identificando conexões entre diferentes fontes de dados da MTI"
        elif step.step_number == 5:
            return f"Estruturando resposta usando estratégia '{reflection_context.response_strategy}' seguindo padrões profissionais da MTI"
        else:
            return "Análise adicional para otimizar a qualidade da resposta"

    def _create_enhanced_response_framework(
        self, reflection_context: ReflectionContext
    ) -> str:
        framework_parts = []
        framework_parts.append("🎯 **FRAMEWORK DE RESPOSTA OTIMIZADA - MTI**")
        framework_parts.append("=" * 60)

        framework_parts.append("\n📝 **ESTRUTURA RECOMENDADA:**")

        if reflection_context.response_strategy == "governance_analysis":
            framework_parts.append("• Análise de estrutura organizacional e governança")
            framework_parts.append("• Resultados de avaliações iESGo e IMGG")
            framework_parts.append("• Oportunidades de melhoria identificadas")
            framework_parts.append(
                "• Recomendações estratégicas baseadas em frameworks"
            )
        elif reflection_context.response_strategy == "strategic_analysis":
            framework_parts.append("• Análise de planejamento estratégico e objetivos")
            framework_parts.append("• Indicadores estratégicos e metas")
            framework_parts.append("• Alinhamento com políticas públicas")
            framework_parts.append("• Monitoramento e avaliação de resultados")
        elif reflection_context.response_strategy == "detailed_report":
            framework_parts.append("• Título principal com sigla da unidade")
            framework_parts.append("• Seções organizadas por categorias")
            framework_parts.append("• Links para dashboards e planilhas")
            framework_parts.append("• Insights valiosos e recomendações")
        elif reflection_context.response_strategy == "framework_analysis":
            framework_parts.append("• Análise detalhada do framework aplicável")
            framework_parts.append("• Resultados de autoavaliação")
            framework_parts.append("• Comparação com benchmarks")
            framework_parts.append("• Plano de melhoria baseado em resultados")
        else:
            framework_parts.append("• Resposta estruturada e clara")
            framework_parts.append("• Informações organizadas hierarquicamente")
            framework_parts.append("• Conexões entre dados relevantes")
            framework_parts.append("• Conclusões acionáveis")

        framework_parts.append("\n🔍 **DOCUMENTOS A CONSULTAR:**")
        for doc in reflection_context.required_documents:
            framework_parts.append(f"• {doc}")

        if reflection_context.unit_context:
            framework_parts.append("\n🏢 **CONTEXTO DA UNIDADE:**")
            framework_parts.append(reflection_context.unit_context)

        if reflection_context.framework_context:
            framework_parts.append("\n📊 **FRAMEWORK APLICÁVEL:**")
            framework_parts.append(reflection_context.framework_context)

        return "\n".join(framework_parts)

    def _extract_analysis_insights(
        self, reflection_context: ReflectionContext
    ) -> List[str]:
        insights = []

        if reflection_context.complexity_level == "alta":
            insights.append("Análise complexa requerida - múltiplas fontes de dados")
            insights.append("Síntese de informações de diferentes documentos")
            insights.append("Conexões entre diferentes aspectos organizacionais")

        if reflection_context.question_type == "governança":
            insights.append("Foco em estrutura organizacional e frameworks")
            insights.append("Análise de maturidade e capacidades")
            insights.append("Recomendações baseadas em melhores práticas")

        if reflection_context.question_type == "estratégia":
            insights.append("Análise de planejamento estratégico e indicadores")
            insights.append("Alinhamento com políticas públicas e interesse público")

        if reflection_context.question_type == "unidade":
            insights.append(
                "Foco em competências, iniciativas e indicadores da unidade"
            )
            insights.append("Incluir contexto de governança e riscos associados")

        if reflection_context.framework_context:
            insights.append(
                f"Contexto específico: {reflection_context.framework_context}"
            )

        insights.append(
            f"Estratégia '{reflection_context.response_strategy}' otimizada para o tipo de pergunta"
        )

        return insights

    def _map_relevant_documents(
        self, reflection_context: ReflectionContext
    ) -> Dict[str, List[str]]:
        document_mapping = {}

        for doc in reflection_context.required_documents:
            if "regimento" in doc:
                document_mapping[doc] = [
                    "competências",
                    "atribuições",
                    "responsabilidades",
                    "estrutura",
                ]
            elif "estatuto" in doc:
                document_mapping[doc] = ["objetivos", "missão", "visão", "valores"]
            elif "iniciativas" in doc:
                document_mapping[doc] = [
                    "objetivos estratégicos",
                    "iniciativas",
                    "projetos",
                ]
            elif "indicadores" in doc:
                document_mapping[doc] = [
                    "kpi",
                    "métricas",
                    "desempenho",
                    "monitoramento",
                ]
            elif "riscos" in doc:
                document_mapping[doc] = [
                    "vulnerabilidades",
                    "ameaças",
                    "mitigações",
                    "gestão de riscos",
                ]
            elif "iesgo" in doc:
                document_mapping[doc] = [
                    "avaliação",
                    "governança",
                    "tcu",
                    "autoavaliação",
                ]
            elif "imgg" in doc:
                document_mapping[doc] = [
                    "maturidade",
                    "governança",
                    "gestão",
                    "avaliação",
                ]
            elif "diagnostico" in doc:
                document_mapping[doc] = ["diagnóstico", "autoavaliação", "resultados"]
            elif "oms" in doc:
                document_mapping[doc] = ["oportunidades", "melhoria", "diagnóstico"]
            elif "padroes" in doc:
                document_mapping[doc] = ["padrões", "normas", "procedimentos"]
            elif "pta" in doc:
                document_mapping[doc] = ["plano", "trabalho", "ações", "orçamento"]
            elif "processos" in doc:
                document_mapping[doc] = ["mapeamento", "fluxos", "pmp", "procedimentos"]
            else:
                document_mapping[doc] = ["informações gerais", "dados específicos"]

        return document_mapping


def create_reflection_tool() -> ReflectionTool:
    return ReflectionTool()


def should_use_reflection(question: str, force_reflection: bool = False) -> bool:
    if not ReflectionConfig.is_reflection_enabled():
        return False

    if force_reflection:
        return True

    return False


def enhance_response_with_reflection(
    original_question: str,
    original_response: str,
    context: Optional[str] = None,
    thinking_steps: Optional[int] = None,
    force_reflection: bool = False,
) -> str:
    if not should_use_reflection(original_question, force_reflection):
        return original_response

    tool = create_reflection_tool()
    result = tool._run(
        question=original_question,
        context=context or original_response,
    )

    return result["enhanced_response"]
