import logging
import asyncio
from typing import AsyncGenerator
from fastapi import HTTPException, status

from .handler import create_enhanced_memory_pipeline

# =============================================================================
# CONFIGURAÇÃO DIRETA DO LANGSMITH NO STREAM
# =============================================================================
import os

# Configurar LangSmith diretamente
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
os.environ["LANGCHAIN_API_KEY"] = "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"
os.environ["LANGCHAIN_PROJECT"] = "govtech-ia-project"

print("�� LangSmith configurado no stream.py")
print(f"   Projeto: govtech-ia-project")
print(f"   API Key: lsv2_pt_ff8f2fe...")

# Configurações de timeout e retry
PIPELINE_TIMEOUT = 180  # 3 minutos
MAX_RETRIES = 3
RETRY_DELAY = 2  # segundos

async def get_response_stream(
    question: str,
    session_id: str,
    use_web_search: bool = False,
    use_reflection: bool = False,
):
    logging.debug(
        f"Iniciando processamento para a pergunta: {question} | Sessão: {session_id} | Web Search: {use_web_search} | Reflection: {use_reflection}"
    )
    
    pipeline = create_enhanced_memory_pipeline(
        use_web_search=use_web_search, use_reflection=use_reflection
    )

    # Implementar retry com timeout
    for attempt in range(MAX_RETRIES):
        try:
            # Timeout para evitar travamento
            response = await asyncio.wait_for(
                pipeline.ainvoke({"pergunta": question, "session_id": session_id}),
                timeout=PIPELINE_TIMEOUT
            )
            return response
            
        except asyncio.TimeoutError:
            logging.error(f"⏰ Timeout na tentativa {attempt + 1}/{MAX_RETRIES}")
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(RETRY_DELAY * (attempt + 1))
                continue
            else:
                raise HTTPException(
                    status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                    detail="Timeout no processamento da IA. Tente novamente."
                )
                
        except Exception as e:
            logging.error(f"❌ Erro na tentativa {attempt + 1}/{MAX_RETRIES}: {e}")
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(RETRY_DELAY * (attempt + 1))
                continue
            else:
                # Erro específico baseado no tipo
                if "quota" in str(e).lower():
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="Quota da API excedida. Tente novamente em alguns minutos."
                    )
                elif "connection" in str(e).lower():
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="Serviço temporariamente indisponível. Tente novamente."
                    )
                else:
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=f"Erro interno: {str(e)}"
                    )


async def get_response_stream_async(
    question: str,
    session_id: str,
    use_web_search: bool = False,
    use_reflection: bool = False,
) -> AsyncGenerator[str, None]:
    """
    Gera resposta de forma assíncrona para streaming.
    """
    try:
        response = await get_response_stream(
            question, session_id, use_web_search, use_reflection
        )
        yield response
    except HTTPException:
        # Re-lançar HTTPException
        raise
    except Exception as e:
        logging.error(f"Erro no streaming: {e}")
        yield f"Erro ao processar a pergunta: {str(e)}" 