from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ...api.database import get_db_session
from ...api.models import (
    ConversationEntity,
    ConversationMessage,
    ConversationSession,
    ConversationSummary,
)
from ..logging_config import get_memory_logger
from .context_manager import ContextManager
from .summarization import summarize_history

logger = get_memory_logger()
context_manager = ContextManager()


class DatabaseMemoryHandler:
    def __init__(self):
        self.max_messages_per_session = 50
        self.max_tokens_per_session = 4000
        self.summary_threshold = 20

    async def get_or_create_session(
        self, session_id: str, user_id: Optional[str] = None
    ) -> ConversationSession:
        async with get_db_session() as db:
            result = await db.execute(
                select(ConversationSession).where(
                    ConversationSession.session_id == session_id
                )
            )
            session = result.scalar_one_or_none()

            if not session:
                session = ConversationSession(
                    session_id=session_id,
                    user_id=user_id,
                    created_at=datetime.utcnow(),
                    last_activity=datetime.utcnow(),
                    is_active=True,
                )
                db.add(session)
                await db.commit()
                logger.info(f"✅ Nova sessão criada: {session_id}")
            else:
                # Atualizar a sessão existente
                session.last_activity = datetime.utcnow()
                await db.commit()

            return session

    async def add_message(
        self, session_id: str, role: str, content: str, metadata: Optional[Dict] = None
    ) -> ConversationMessage:
        await self.get_or_create_session(session_id)

        async with get_db_session() as db:
            result = await db.execute(
                select(ConversationMessage)
                .where(ConversationMessage.session_id == session_id)
                .order_by(ConversationMessage.message_order.desc())
                .limit(1)
            )
            last_message = result.scalar_one_or_none()
            next_order = (last_message.message_order + 1) if last_message else 1

            message = ConversationMessage(
                session_id=session_id,
                role=role,
                content=content,
                message_order=next_order,
                message_metadata=metadata or {},
                timestamp=datetime.utcnow(),
            )

            db.add(message)
            await db.commit()

            await self._process_message_entities(session_id, content, db)
            await self._check_summarization_needed(session_id, db)

            logger.info(f"✅ Mensagem adicionada à sessão {session_id}: {role}")
            return message

    async def _process_message_entities(
        self, session_id: str, content: str, db: AsyncSession
    ):
        entities = context_manager._extract_entities(content)

        for entity in entities:
            result = await db.execute(
                select(ConversationEntity)
                .where(
                    and_(
                        ConversationEntity.session_id == session_id,
                        ConversationEntity.entity_name == entity["name"],
                        ConversationEntity.entity_type == entity["type"],
                    )
                )
                .limit(1)
            )
            existing_entity = result.scalar_one_or_none()

            if existing_entity:
                existing_entity.mention_count += 1
                existing_entity.last_mentioned = datetime.utcnow()
                existing_entity.context = entity.get("context", {})
            else:
                new_entity = ConversationEntity(
                    session_id=session_id,
                    entity_name=entity["name"],
                    entity_type=entity["type"],
                    first_mentioned=datetime.utcnow(),
                    last_mentioned=datetime.utcnow(),
                    mention_count=1,
                    context=entity.get("context", {}),
                )
                db.add(new_entity)

    async def _check_summarization_needed(self, session_id: str, db: AsyncSession):
        result = await db.execute(
            select(ConversationMessage)
            .where(
                and_(
                    ConversationMessage.session_id == session_id,
                    ConversationMessage.is_summarized == False,
                )
            )
            .order_by(ConversationMessage.message_order)
        )
        messages = result.scalars().all()

        if len(messages) >= self.summary_threshold:
            await self._create_summary(session_id, messages, db)

    async def _create_summary(
        self, session_id: str, messages: List[ConversationMessage], db: AsyncSession
    ):
        message_texts = [f"{msg.role}: {msg.content}" for msg in messages]
        history_text = "\n".join(message_texts)

        summary_text = summarize_history(
            history_text, context_manager.get_current_context()
        )

        entities_result = await db.execute(
            select(ConversationEntity).where(
                ConversationEntity.session_id == session_id
            )
        )
        entities = entities_result.scalars().all()
        entities_data = [
            {
                "name": entity.entity_name,
                "type": entity.entity_type,
                "count": entity.mention_count,
                "first_mentioned": entity.first_mentioned.isoformat(),
                "last_mentioned": entity.last_mentioned.isoformat(),
            }
            for entity in entities
        ]

        summary = ConversationSummary(
            session_id=session_id,
            summary_text=summary_text,
            entities=entities_data,
            context=context_manager.get_current_context(),
            message_count=len(messages),
            created_at=datetime.utcnow(),
            is_current=True,
        )

        await db.execute(
            update(ConversationSummary)
            .where(
                and_(
                    ConversationSummary.session_id == session_id,
                    ConversationSummary.is_current == True,
                )
            )
            .values(is_current=False)
        )

        db.add(summary)

        for message in messages:
            message.is_summarized = True

        await db.commit()
        logger.info(f"✅ Resumo criado para sessão {session_id}")

    async def get_conversation_history(
        self, session_id: str, limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        await self.get_or_create_session(session_id)

        async with get_db_session() as db:
            query = (
                select(ConversationMessage)
                .where(ConversationMessage.session_id == session_id)
                .order_by(ConversationMessage.message_order)
            )

            if limit:
                query = query.limit(limit)

            result = await db.execute(query)
            messages = result.scalars().all()

            return [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                    "metadata": msg.message_metadata,
                }
                for msg in messages
            ]

    async def build_memory_for_prompt(self, session_id: str) -> List[Dict[str, str]]:
        """Retorna memória no formato de lista de mensagens para o MessagesPlaceholder."""
        await self.get_or_create_session(session_id)

        async with get_db_session() as db:
            current_summary_result = await db.execute(
                select(ConversationSummary)
                .where(
                    and_(
                        ConversationSummary.session_id == session_id,
                        ConversationSummary.is_current == True,
                    )
                )
                .order_by(ConversationSummary.created_at.desc())
                .limit(1)
            )
            current_summary = current_summary_result.scalar_one_or_none()

            recent_messages_result = await db.execute(
                select(ConversationMessage)
                .where(
                    and_(
                        ConversationMessage.session_id == session_id,
                        ConversationMessage.is_summarized == False,
                    )
                )
                .order_by(ConversationMessage.message_order.desc())
                .limit(10)
            )
            recent_messages = list(reversed(recent_messages_result.scalars().all()))

            entities_result = await db.execute(
                select(ConversationEntity)
                .where(ConversationEntity.session_id == session_id)
                .order_by(ConversationEntity.mention_count.desc())
                .limit(10)
            )
            entities = entities_result.scalars().all()

            memory_messages = []

            if current_summary:
                memory_messages.append(
                    {
                        "role": "human",
                        "content": f"=== RESUMO DA CONVERSA ===\n{current_summary.summary_text}",
                    }
                )

            if entities:
                entities_text = "\n".join(
                    [
                        f"- {entity.entity_name} ({entity.entity_type}): mencionado {entity.mention_count}x"
                        for entity in entities
                    ]
                )
                memory_messages.append(
                    {
                        "role": "human",
                        "content": f"=== ENTIDADES ATIVAS ===\n{entities_text}",
                    }
                )

            if recent_messages:
                for msg in recent_messages:
                    memory_messages.append({"role": msg.role, "content": msg.content})

            return memory_messages

    async def clear_session(self, session_id: str):
        async with get_db_session() as db:
            await db.execute(
                update(ConversationSession)
                .where(ConversationSession.session_id == session_id)
                .values(is_active=False)
            )
            await db.commit()
            logger.info(f"✅ Sessão {session_id} desativada")

    async def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        async with get_db_session() as db:
            session_result = await db.execute(
                select(ConversationSession).where(
                    ConversationSession.session_id == session_id
                )
            )
            session = session_result.scalar_one_or_none()

            if not session:
                return None

            messages_result = await db.execute(
                select(ConversationMessage).where(
                    ConversationMessage.session_id == session_id
                )
            )
            messages = messages_result.scalars().all()

            entities_result = await db.execute(
                select(ConversationEntity).where(
                    ConversationEntity.session_id == session_id
                )
            )
            entities = entities_result.scalars().all()

            return {
                "session_id": session.session_id,
                "user_id": session.user_id,
                "created_at": session.created_at.isoformat(),
                "last_activity": session.last_activity.isoformat(),
                "is_active": session.is_active,
                "message_count": len(messages),
                "entity_count": len(entities),
                "metadata": session.session_metadata,
            }


database_memory_handler = DatabaseMemoryHandler()
