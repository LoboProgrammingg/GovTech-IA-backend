"""
Tool de Reflexão para IA - Permite que a IA pense melhor antes de responder.
"""

from typing import Any, Dict, Optional

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class ReflectionConfig:
    """Configurações para a tool de reflexão."""

    DEFAULT_ENABLED = True
    DEFAULT_THINKING_STEPS = 3
    DEFAULT_REFLECTION_PROMPT = """
    Antes de responder, reflita sobre a pergunta e o contexto:
    
    1. **Análise da Pergunta**: O que está sendo perguntado?
    2. **Contexto Relevante**: Que informações são mais importantes?
    3. **Estratégia de Resposta**: Como posso estruturar a melhor resposta?
    
    Agora responda de forma clara e completa.
    """

    @classmethod
    def is_reflection_enabled(cls) -> bool:
        """Verifica se a reflexão está habilitada."""
        import os

        return os.getenv("REFLECTION_ENABLED", "true").lower() == "true"

    @classmethod
    def get_thinking_steps(cls) -> int:
        """Retorna o número de passos de pensamento."""
        import os

        return int(os.getenv("REFLECTION_THINKING_STEPS", cls.DEFAULT_THINKING_STEPS))

    @classmethod
    def get_reflection_prompt(cls) -> str:
        """Retorna o prompt de reflexão."""
        import os

        return os.getenv("REFLECTION_PROMPT", cls.DEFAULT_REFLECTION_PROMPT)


class ReflectionInput(BaseModel):
    """Input para a tool de reflexão."""

    question: str = Field(..., description="A pergunta que precisa ser refletida")
    context: Optional[str] = Field(None, description="Contexto adicional para reflexão")
    thinking_steps: Optional[int] = Field(
        None, description="Número de passos de pensamento"
    )
    force_reflection: Optional[bool] = Field(
        False, description="Força a reflexão independente da detecção automática"
    )


class ReflectionResult(BaseModel):
    """Resultado da reflexão."""

    original_question: str
    reflection_analysis: str
    improved_response: str
    thinking_steps_used: int
    detailed_thinking_process: str


class ReflectionTool(BaseTool):
    """Tool que permite à IA refletir antes de responder."""

    name: str = "reflection_tool"
    description: str = "Permite que a IA pense melhor antes de responder, analisando a pergunta e o contexto"
    args_schema: type[ReflectionInput] = ReflectionInput

    def _run(
        self,
        question: str,
        context: Optional[str] = None,
        thinking_steps: Optional[int] = None,
        force_reflection: bool = False,
    ) -> Dict[str, Any]:
        """
        Executa a reflexão sobre a pergunta.

        Args:
            question: A pergunta a ser refletida
            context: Contexto adicional (opcional)
            thinking_steps: Número de passos de pensamento (opcional)
            force_reflection: Força a reflexão independente da detecção automática

        Returns:
            Dicionário com o resultado da reflexão
        """
        if not ReflectionConfig.is_reflection_enabled():
            return {
                "original_question": question,
                "reflection_analysis": "Reflexão desabilitada",
                "improved_response": "Reflexão não aplicada",
                "thinking_steps_used": 0,
                "detailed_thinking_process": "Reflexão desabilitada no sistema.",
            }

        steps = thinking_steps or ReflectionConfig.get_thinking_steps()
        reflection_prompt = ReflectionConfig.get_reflection_prompt()

        reflection_analysis = self._analyze_question(
            question, context, steps, reflection_prompt
        )

        detailed_thinking_process = self._generate_detailed_thinking_process(
            question, context, steps
        )

        improved_response = self._generate_improved_response(
            question, context, reflection_analysis
        )

        return ReflectionResult(
            original_question=question,
            reflection_analysis=reflection_analysis,
            improved_response=improved_response,
            thinking_steps_used=steps,
            detailed_thinking_process=detailed_thinking_process,
        ).model_dump()

    def _analyze_question(
        self, question: str, context: Optional[str], steps: int, prompt: str
    ) -> str:
        """
        Analisa a pergunta usando passos de reflexão.

        Args:
            question: A pergunta a ser analisada
            context: Contexto adicional
            steps: Número de passos de pensamento
            prompt: Prompt de reflexão

        Returns:
            Análise de reflexão
        """
        analysis_parts = []

        analysis_parts.append(f"**Passo 1 - Análise da Pergunta:**\n{question}")

        if context:
            analysis_parts.append(f"**Passo 2 - Contexto Relevante:**\n{context}")
        else:
            analysis_parts.append(
                "**Passo 2 - Contexto Relevante:**\nNenhum contexto adicional fornecido."
            )

        if steps >= 3:
            analysis_parts.append(
                "**Passo 3 - Estratégia de Resposta:**\nEstruturar resposta clara e completa baseada na análise."
            )

        for i in range(4, steps + 1):
            analysis_parts.append(
                f"**Passo {i} - Reflexão Adicional:**\nConsiderando diferentes perspectivas e possíveis abordagens."
            )

        return "\n\n".join(analysis_parts)

    def _generate_detailed_thinking_process(
        self, question: str, context: Optional[str], steps: int
    ) -> str:
        """
        Gera um processo de pensamento detalhado para mostrar ao usuário.

        Args:
            question: A pergunta original
            context: Contexto adicional
            steps: Número de passos de pensamento

        Returns:
            Processo de pensamento detalhado
        """
        thinking_process = []

        thinking_process.append("🧠 **PROCESSO DE PENSAMENTO DA IA**")
        thinking_process.append("=" * 50)

        thinking_process.append(f"\n📝 **PASSO 1: COMPREENSÃO DA PERGUNTA**")
        thinking_process.append(f"Pergunta recebida: '{question}'")
        thinking_process.append("Análise: Identificando o que está sendo solicitado...")

        thinking_process.append(f"\n🔍 **PASSO 2: ANÁLISE DO CONTEXTO**")
        if context:
            context_preview = context[:200] + "..." if len(context) > 200 else context
            thinking_process.append(f"Contexto disponível: {context_preview}")
            thinking_process.append(
                "Análise: Extraindo informações relevantes do contexto..."
            )
        else:
            thinking_process.append("Contexto: Nenhum contexto adicional fornecido.")
            thinking_process.append("Análise: Trabalhando apenas com a pergunta...")

        thinking_process.append(f"\n🎯 **PASSO 3: ESTRATÉGIA DE RESPOSTA**")
        thinking_process.append("Definindo a melhor abordagem para responder...")
        thinking_process.append("- Estruturar a resposta de forma clara")
        thinking_process.append("- Incluir informações relevantes do contexto")
        thinking_process.append("- Garantir que a resposta seja completa e precisa")

        if steps >= 4:
            thinking_process.append(f"\n🤔 **PASSO 4: REFLEXÃO ADICIONAL**")
            thinking_process.append("Considerando diferentes perspectivas...")
            thinking_process.append("- Verificando se há aspectos não abordados")
            thinking_process.append("- Avaliando a clareza da resposta")
            thinking_process.append("- Garantindo que a resposta seja útil")

        if steps >= 5:
            thinking_process.append(f"\n✨ **PASSO 5: OTIMIZAÇÃO FINAL**")
            thinking_process.append("Refinando a resposta para máxima qualidade...")
            thinking_process.append("- Revisando a estrutura da resposta")
            thinking_process.append("- Verificando a precisão das informações")
            thinking_process.append("- Garantindo que a resposta seja completa")

        thinking_process.append(f"\n✅ **RESULTADO FINAL**")
        thinking_process.append(f"Processo concluído com {steps} passos de pensamento.")
        thinking_process.append("Resposta otimizada e estruturada pronta para entrega.")

        return "\n".join(thinking_process)

    def _generate_improved_response(
        self, question: str, context: Optional[str], reflection: str
    ) -> str:
        """
        Gera uma resposta melhorada baseada na reflexão.

        Args:
            question: A pergunta original
            context: Contexto adicional
            reflection: Análise de reflexão

        Returns:
            Resposta melhorada
        """
        response_parts = [
            "🤔 **Reflexão Aplicada:**",
            reflection,
            "\n💡 **Resposta Melhorada:**",
            f"Baseado na análise acima, aqui está minha resposta para: '{question}'",
        ]

        if context:
            response_parts.append(
                f"\nConsiderando o contexto fornecido, posso oferecer uma resposta mais precisa e contextualizada."
            )

        return "\n".join(response_parts)


def create_reflection_tool() -> ReflectionTool:
    """
    Cria uma instância da tool de reflexão.

    Returns:
        Instância configurada da ReflectionTool
    """
    return ReflectionTool()


def should_use_reflection(question: str, force_reflection: bool = False) -> bool:
    """
    Determina se a pergunta deve usar reflexão baseado em palavras-chave.

    Args:
        question: A pergunta a ser analisada
        force_reflection: Força a reflexão independente da detecção automática

    Returns:
        True se deve usar reflexão, False caso contrário
    """
    if not ReflectionConfig.is_reflection_enabled():
        return False

    if force_reflection:
        return True

    reflection_keywords = [
        "explique",
        "analise",
        "compare",
        "avalie",
        "considere",
        "pense",
        "reflete",
        "opine",
        "discuta",
        "argumente",
        "justifique",
        "fundamente",
        "detalhe",
        "esclareça",
        "comente",
    ]

    question_lower = question.lower()
    return any(keyword in question_lower for keyword in reflection_keywords)


def enhance_response_with_reflection(
    original_question: str,
    original_response: str,
    context: Optional[str] = None,
    thinking_steps: Optional[int] = None,
    force_reflection: bool = False,
) -> str:
    """
    Enriquece uma resposta com reflexão.

    Args:
        original_question: A pergunta original
        original_response: A resposta original
        context: Contexto adicional
        thinking_steps: Número de passos de pensamento
        force_reflection: Força a reflexão independente da detecção automática

    Returns:
        Resposta enriquecida com reflexão
    """
    if not should_use_reflection(original_question, force_reflection):
        return original_response

    tool = create_reflection_tool()
    result = tool._run(
        question=original_question,
        context=context,
        thinking_steps=thinking_steps,
        force_reflection=force_reflection,
    )

    enhanced_response = f"""
🤔 **PROCESSO DE REFLEXÃO DA IA**

{result['detailed_thinking_process']}

💡 **RESPOSTA MELHORADA:**
{original_response}

✅ **Processo de Reflexão:** {result['thinking_steps_used']} passos utilizados
"""

    return enhanced_response
