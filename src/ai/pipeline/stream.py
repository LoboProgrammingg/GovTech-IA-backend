import logging
import asyncio
from typing import AsyncGenerator
from fastapi import HTTPException, status

from .handler import create_enhanced_memory_pipeline

import os
from ...core.config import get_settings

settings = get_settings()

if getattr(settings, 'langsmith_tracing', None) == "true":
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"] = getattr(settings, 'langsmith_endpoint', 'https://api.smith.langchain.com')
    os.environ["LANGCHAIN_API_KEY"] = getattr(settings, 'langsmith_api_key', '')
    os.environ["LANGCHAIN_PROJECT"] = getattr(settings, 'langsmith_project', 'govtech-ia-project')
    
    print("🔍 LangSmith configurado no stream.py usando .env")
    print(f"   Projeto: {getattr(settings, 'langsmith_project', 'N/A')}")
    print(f"   API Key: {getattr(settings, 'langsmith_api_key', 'N/A')[:15]}...")
else:
    print("⚠️ LangSmith não configurado - verificar variáveis do .env")

PIPELINE_TIMEOUT = 180
MAX_RETRIES = 3
RETRY_DELAY = 2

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

    for attempt in range(MAX_RETRIES):
        try:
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
    try:
        response = await get_response_stream(
            question, session_id, use_web_search, use_reflection
        )
        yield response
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Erro no streaming: {e}")
        yield f"Erro ao processar a pergunta: {str(e)}" 
