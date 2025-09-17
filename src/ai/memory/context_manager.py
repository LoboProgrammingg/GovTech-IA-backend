import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from ..logging_config import get_memory_logger
from .mti_entities import (
    MTI_DIRECTORATES,
    MTI_INITIATIVE_TYPES,
    MTI_PROCESSES,
    MTI_RISK_CATEGORIES,
    MTI_SYSTEMS,
    MTI_UNITS,
    UNIT_DIRECTORATE_MAPPING,
)

logger = get_memory_logger()


@dataclass
class Entity:
    """Representa uma entidade mencionada na conversa."""

    name: str
    type: str  # 'unidade', 'risco', 'iniciativa', 'objetivo', 'indicador', etc.
    first_mention: str
    last_mention: str
    context: str
    attributes: Dict[str, str] = field(default_factory=dict)
    mention_count: int = 1


@dataclass
class Reference:
    """Representa uma referência anafórica."""

    reference: str  # "essa unidade", "os riscos", etc.
    target_entity: str
    confidence: float
    context: str


class ContextManager:
    """Gerencia contexto e entidades da conversa."""

    def __init__(self):
        self.entities: Dict[str, Entity] = {}
        self.references: List[Reference] = []
        self.current_topic: Optional[str] = None
        self.conversation_summary: Optional[str] = None
        self.last_entities: List[str] = []

        self.entity_patterns = {
            "unidade": [
                r"\b(" + "|".join(MTI_UNITS) + r")\b",
                r"\b(Unidade|Secretaria|Departamento|Diretoria)\s+(?:de\s+)?([A-Za-zÀ-ÿ\s]+)\b",
                r"\b([A-Z]{2,10})\b(?=\s+(?:de|da|do|das|dos))",
            ],
            "diretoria": [
                r"\b(" + "|".join(MTI_DIRECTORATES) + r")\b",
                r"\b(Diretoria|Direção)\s+(?:de\s+)?([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(Diretoria\s+Executiva|Diretoria\s+Administrativa|Diretoria\s+de\s+Tecnologia|Diretoria\s+de\s+Relacionamento)\b",
            ],
            "risco": [
                r"\b(risco|riscos)\s+(?:de|da|do|para|relacionado\s+a)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(risco|riscos)\s+(" + "|".join(MTI_RISK_CATEGORIES) + r")\b",
                r"\b([A-Za-zÀ-ÿ\s]+)\s+(?:é\s+um\s+)?risco\b",
                r"\b(Risco\s+Estratégico|Risco\s+Operacional|Risco\s+de\s+Conformidade|Risco\s+de\s+Integridade)\b",
            ],
            "iniciativa": [
                r"\b(iniciativa|iniciativas)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(projeto|projetos)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(programa|programas)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(" + "|".join(MTI_INITIATIVE_TYPES) + r")\w+\b",
            ],
            "objetivo": [
                r"\b(objetivo|objetivos)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(meta|metas)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(Objetivo\s+Estratégico|Objetivo\s+\d+)\b",
            ],
            "indicador": [
                r"\b(indicador|indicadores)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(KPI|KPIs)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(índice|índices)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
            ],
            "processo": [
                r"\b(processo|processos)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(" + "|".join(MTI_PROCESSES) + r")\b",
                r"\b(processo\s+crítico|processo\s+finalístico)\b",
            ],
            "servico": [
                r"\b(serviço|serviços)\s+(?:de|da|do|para)\s+([A-Za-zÀ-ÿ\s]+)\b",
                r"\b(" + "|".join(MTI_SYSTEMS) + r")\b",
                r"\b(serviço\s+ao\s+cidadão|atendimento)\b",
            ],
        }

        # Padrões para referências anafóricas (atualizados para contexto MTI)
        self.reference_patterns = [
            r"\b(essa|esse|este|esta)\s+(unidade|secretaria|departamento|diretoria)\b",
            r"\b(essa|esse|este|esta)\s+(iniciativa|projeto|programa)\b",
            r"\b(essa|esse|este|esta)\s+(unidade|entidade|organização)\b",
            r"\b(os|as)\s+(riscos|indicadores|objetivos|metas|processos)\b",
            r"\b(essa|esse|este|esta)\s+(área|seção|parte)\b",
            r"\b(essa|esse|este|esta)\s+(situação|contexto|cenário)\b",
            r"\b(essa|esse|este|esta)\s+(questão|problema|desafio)\b",
            r"\b(essa|esse|este|esta)\s+(diretoria|direção)\b",
            r"\b(os|as)\s+(serviços|atendimentos)\b",
            r"\b(essa|esse|este|esta)\s+(tecnologia|sistema|plataforma)\b",
        ]

    def process_message(self, message: Dict) -> Dict:
        """Processa uma mensagem para extrair entidades e contexto."""
        content = message.get("content", "")
        role = message.get("role", "user")

        # Extrai entidades da mensagem
        entities_found = self._extract_entities(content)

        # Extrai referências anafóricas
        references_found = self._extract_references(content)

        # Resolve referências
        resolved_content = self._resolve_references(content, references_found)

        # Atualiza contexto
        self._update_context(role, content, entities_found, references_found)

        # Retorna mensagem processada
        processed_message = message.copy()
        processed_message["content"] = resolved_content
        processed_message["entities"] = entities_found
        processed_message["references"] = references_found
        processed_message["processed_at"] = datetime.now().isoformat()

        return processed_message

    def _extract_entities(self, text: str) -> List[Dict]:
        """Extrai entidades do texto usando padrões regex."""
        entities = []

        for entity_type, patterns in self.entity_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    entity_name = match.group(1) if match.groups() else match.group(0)
                    entity_name = entity_name.strip()

                    if entity_name and len(entity_name) > 2:
                        entity_key = (
                            f"{entity_type}_{entity_name.lower().replace(' ', '_')}"
                        )

                        if entity_key not in self.entities:
                            self.entities[entity_key] = Entity(
                                name=entity_name,
                                type=entity_type,
                                first_mention=text[:100],
                                last_mention=text,
                                context=text,
                                mention_count=1,
                            )
                        else:
                            # Atualiza entidade existente
                            self.entities[entity_key].last_mention = text
                            self.entities[entity_key].mention_count += 1

                        entities.append(
                            {
                                "name": entity_name,
                                "type": entity_type,
                                "key": entity_key,
                                "position": match.start(),
                            }
                        )

        return entities

    def _extract_references(self, text: str) -> List[Dict]:
        """Extrai referências anafóricas do texto."""
        references = []

        for pattern in self.reference_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                reference_text = match.group(0)
                reference_type = match.group(2) if match.groups() else "geral"

                # Tenta resolver a referência
                target_entity = self._resolve_reference(
                    reference_text, reference_type, text
                )

                references.append(
                    {
                        "reference": reference_text,
                        "type": reference_type,
                        "target_entity": target_entity,
                        "confidence": 0.8 if target_entity else 0.3,
                        "position": match.start(),
                    }
                )

        return references

    def _resolve_reference(
        self, reference: str, ref_type: str, context: str
    ) -> Optional[str]:
        """Resolve uma referência anafórica para uma entidade específica."""
        # Busca por entidades recentes do tipo apropriado
        recent_entities = []

        for entity_key, entity in self.entities.items():
            if entity.mention_count > 0:
                # Calcula relevância baseada no tipo e recência
                relevance = 0

                # Mapeamento específico da MTI
                if ref_type in ["unidade", "secretaria", "departamento", "diretoria"]:
                    if entity.type == "unidade":
                        relevance += 3
                    elif entity.type == "diretoria":
                        relevance += 2
                    # Bônus se a unidade pertence à diretoria mencionada
                    if (
                        entity.type == "unidade"
                        and entity.name in UNIT_DIRECTORATE_MAPPING
                    ):
                        relevance += 1
                elif (
                    ref_type in ["iniciativa", "projeto", "programa"]
                    and entity.type == "iniciativa"
                ):
                    relevance += 3
                elif ref_type in [
                    "riscos",
                    "indicadores",
                    "objetivos",
                    "metas",
                ] and entity.type in ["risco", "indicador", "objetivo"]:
                    relevance += 3
                elif ref_type in ["processos"] and entity.type == "processo":
                    relevance += 3
                elif (
                    ref_type in ["serviços", "atendimentos"]
                    and entity.type == "servico"
                ):
                    relevance += 3

                # Bônus para entidades mencionadas recentemente
                if entity_key in self.last_entities:
                    relevance += 2

                # Bônus para entidades da MTI
                if entity.name in MTI_UNITS or entity.name in MTI_DIRECTORATES:
                    relevance += 1

                recent_entities.append((entity_key, entity, relevance))

        # Ordena por relevância e retorna a mais relevante
        if recent_entities:
            recent_entities.sort(key=lambda x: x[2], reverse=True)
            return recent_entities[0][1].name

        return None

    def _resolve_references(self, text: str, references: List[Dict]) -> str:
        """Resolve referências no texto substituindo por entidades específicas."""
        resolved_text = text

        # Ordena referências por posição (da direita para esquerda para não afetar índices)
        references.sort(key=lambda x: x["position"], reverse=True)

        for ref in references:
            if ref["target_entity"]:
                # Substitui referência por entidade específica
                original_ref = ref["reference"]
                replacement = f"{ref['target_entity']} ({original_ref})"
                resolved_text = (
                    resolved_text[: ref["position"]]
                    + replacement
                    + resolved_text[ref["position"] + len(original_ref) :]
                )

        return resolved_text

    def _update_context(
        self, role: str, content: str, entities: List[Dict], references: List[Dict]
    ):
        """Atualiza o contexto da conversa."""
        # Atualiza entidades mencionadas recentemente
        self.last_entities = [entity["key"] for entity in entities]

        # Atualiza tópico atual baseado na última mensagem
        if role == "user":
            self.current_topic = self._extract_topic(content)

        # Adiciona referências à lista
        for ref in references:
            self.references.append(
                Reference(
                    reference=ref["reference"],
                    target_entity=ref["target_entity"] or "desconhecido",
                    confidence=ref["confidence"],
                    context=content,
                )
            )

    def _extract_topic(self, text: str) -> Optional[str]:
        """Extrai o tópico principal da mensagem."""
        # Palavras-chave para identificar tópicos
        topic_keywords = {
            "unidade": ["unidade", "secretaria", "departamento", "diretoria"],
            "risco": ["risco", "riscos", "problema", "desafio"],
            "iniciativa": ["iniciativa", "projeto", "programa", "ação"],
            "objetivo": ["objetivo", "meta", "finalidade"],
            "indicador": ["indicador", "kpi", "métrica"],
        }

        text_lower = text.lower()
        for topic, keywords in topic_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return topic

        return None

    def get_current_entities(self) -> List[Dict]:
        """Retorna entidades atualmente ativas no contexto."""
        active_entities = []

        for entity_key, entity in self.entities.items():
            if entity.mention_count > 0:
                active_entities.append(
                    {
                        "name": entity.name,
                        "type": entity.type,
                        "mention_count": entity.mention_count,
                        "last_mention": entity.last_mention[:100],
                    }
                )

        # Ordena por recência de menção
        active_entities.sort(key=lambda x: x["mention_count"], reverse=True)
        return active_entities[:5]  # Retorna as 5 mais relevantes

    def get_current_context(self) -> str:
        """Retorna contexto atual da conversa."""
        context_parts = []

        if self.current_topic:
            context_parts.append(f"Tópico atual: {self.current_topic}")

        active_entities = self.get_current_entities()
        if active_entities:
            entity_list = ", ".join(
                [f"{e['name']} ({e['type']})" for e in active_entities]
            )
            context_parts.append(f"Entidades ativas: {entity_list}")

        if self.references:
            recent_refs = self.references[-3:]  # Últimas 3 referências
            ref_list = ", ".join(
                [f"'{r.reference}' → {r.target_entity}" for r in recent_refs]
            )
            context_parts.append(f"Referências recentes: {ref_list}")

        return (
            "; ".join(context_parts) if context_parts else "Nenhum contexto específico"
        )

    def get_context_instructions(self) -> str:
        """Retorna instruções de contexto para o modelo."""
        instructions = []

        # Instruções sobre entidades ativas
        active_entities = self.get_current_entities()
        if active_entities:
            entity_instructions = []
            for entity in active_entities:
                entity_instructions.append(
                    f"- {entity['name']} ({entity['type']}): mencionada {entity['mention_count']} vezes"
                )

            instructions.append(
                "ENTIDADES ATIVAS NA CONVERSA:\n" + "\n".join(entity_instructions)
            )

        # Instruções sobre referências
        if self.references:
            recent_refs = self.references[-5:]  # Últimas 5 referências
            ref_instructions = []
            for ref in recent_refs:
                ref_instructions.append(
                    f"- '{ref.reference}' se refere a '{ref.target_entity}'"
                )

            instructions.append("REFERÊNCIAS RECENTES:\n" + "\n".join(ref_instructions))

        # Instruções gerais
        instructions.append(
            """
INSTRUÇÕES DE CONTEXTO:
- Mantenha o contexto da conversa anterior
- Use nomes específicos em vez de pronomes quando possível
- Se o usuário usar "essa unidade", "os riscos", etc., identifique a que se refere
- Continue a discussão sobre o tópico atual
- Faça referência às entidades mencionadas anteriormente
        """.strip()
        )

        return "\n\n".join(instructions)

    def create_structured_summary(self, summary: str, messages: List[Dict]) -> str:
        """Cria um resumo estruturado com contexto."""
        structured_parts = []

        # Adiciona resumo original
        structured_parts.append(f"RESUMO: {summary}")

        # Adiciona entidades ativas
        active_entities = self.get_current_entities()
        if active_entities:
            entity_summary = "ENTIDADES PRINCIPAIS:\n" + "\n".join(
                [
                    f"- {entity['name']} ({entity['type']}): {entity['mention_count']} menções"
                    for entity in active_entities
                ]
            )
            structured_parts.append(entity_summary)

        # Adiciona tópico atual
        if self.current_topic:
            structured_parts.append(f"TÓPICO ATUAL: {self.current_topic}")

        # Adiciona contexto de referências
        if self.references:
            ref_summary = "REFERÊNCIAS IMPORTANTES:\n" + "\n".join(
                [
                    f"- '{ref.reference}' → {ref.target_entity}"
                    for ref in self.references[-3:]  # Últimas 3 referências
                ]
            )
            structured_parts.append(ref_summary)

        return "\n\n".join(structured_parts)

    def update_context(self, message: Dict):
        """Atualiza contexto com nova mensagem."""
        # Já é chamado em process_message, mas pode ser usado para atualizações adicionais

    def update_summary(self, summary: str):
        """Atualiza o resumo da conversa."""
        self.conversation_summary = summary

    def extract_user_info(self, message: dict) -> Dict[str, str]:
        """Extrai informações do usuário de forma segura."""
        content = message.get("content", "")
        user_info = {}

        # Padrões para extrair informações do usuário
        name_patterns = [
            r"\b(meu|me)\s+nome\s+(?:é|e)\s+([A-Za-zÀ-ÿ\s]+)\b",
            r"\b(chamo-me|sou)\s+([A-Za-zÀ-ÿ\s]+)\b",
            r"\b(nome|chamado)\s+([A-Za-zÀ-ÿ\s]+)\b",
        ]

        for pattern in name_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                if len(name) > 1:  # Evita nomes muito curtos
                    user_info["name"] = name
                    break

        return user_info

    def get_user_context(self) -> Dict[str, str]:
        """Retorna contexto do usuário de forma segura."""
        user_context = {}

        # Busca por informações do usuário no histórico
        for entity_key, entity in self.entities.items():
            if entity.type == "user_info":
                user_context.update(entity.attributes)

        return user_context

    def should_reveal_user_info(self, question: str) -> bool:
        """Determina se a IA deve revelar informações do usuário baseado na pergunta."""
        question_lower = question.lower()

        # Perguntas que justificam revelar o nome
        personal_questions = [
            "qual é o meu nome",
            "qual que é o meu nome",
            "meu nome é",
            "como me chamo",
            "quem sou eu",
            "qual o meu nome",
            "meu nome",
        ]

        # Verifica se a pergunta é sobre informações pessoais
        for pattern in personal_questions:
            if pattern in question_lower:
                return True

        return False

    def get_user_info_response(self, question: str) -> str:
        """Gera uma resposta apropriada sobre informações do usuário."""
        user_context = self.get_user_context()

        if not user_context or "name" not in user_context:
            return "Não tenho informações sobre o seu nome na nossa conversa."

        name = user_context["name"]

        if self.should_reveal_user_info(question):
            return f"Seu nome é {name}."
        else:
            return "Tenho acesso ao seu nome, mas por questões de privacidade, só o revelo quando você perguntar especificamente sobre ele."
