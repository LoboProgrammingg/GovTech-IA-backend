import os

from fastapi import APIRouter, Body, Depends, HTTPException, status

from ...core.keycloak import get_current_user
from ..logging_config import get_documents_logger
from ..schemas.document import Document, DocumentListResponse

logger = get_documents_logger()

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

DOCUMENTATION_PATH = "./docs/"


@router.get(
    "/",
    response_model=DocumentListResponse,
    summary="Listar todos os documentos",
    description="Lista todos os documentos markdown disponíveis. Protegido por JWT. Respostas de erro: 401 (não autenticado), 404 (diretório não encontrado).",
)
def list_documents(user=Depends(get_current_user)):
    logger.info(
        f"📋 Listagem de documentos solicitada - Usuário: {user.get('email', 'N/A')}"
    )
    try:
        logger.debug(f"🔍 Buscando documentos em: {DOCUMENTATION_PATH}")
        files = [f for f in os.listdir(DOCUMENTATION_PATH) if f.endswith(".md")]
        document_metadata = [{"file_name": f} for f in files]
        logger.info(f"✅ Listagem concluída - {len(files)} documentos encontrados")
        return {"documents": document_metadata}
    except FileNotFoundError:
        logger.error(
            f"❌ Diretório de documentação não encontrado: {DOCUMENTATION_PATH}"
        )
        raise HTTPException(
            status_code=404, detail="Diretório de documentação não encontrado."
        )


@router.get(
    "/{file_name}",
    response_model=Document,
    summary="Obter um documento específico",
    description="Obtém o conteúdo de um documento markdown pelo nome do arquivo. Protegido por JWT. Respostas de erro: 401 (não autenticado), 404 (documento não encontrado).",
)
def get_document(file_name: str, user=Depends(get_current_user)):
    logger.info(
        f"📄 Documento solicitado: {file_name} - Usuário: {user.get('email', 'N/A')}"
    )
    file_path = os.path.join(DOCUMENTATION_PATH, file_name)

    if not os.path.exists(file_path):
        logger.warning(f"⚠️ Documento não encontrado: {file_path}")
        raise HTTPException(status_code=404, detail="Documento não encontrado.")

    try:
        logger.debug(f"📖 Lendo arquivo: {file_path}")
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        logger.info(
            f"✅ Documento carregado com sucesso: {file_name} ({len(content)} caracteres)"
        )
        return {"file_name": file_name, "content": content}
    except Exception as e:
        logger.error(f"❌ Erro ao ler documento {file_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao ler documento: {e}")


@router.post(
    "/",
    response_model=Document,
    status_code=status.HTTP_201_CREATED,
    summary="Criar um novo documento",
    description='Cria um novo documento markdown. Protegido por JWT. Respostas de erro: 401 (não autenticado), 409 (documento já existe).\n\nExemplo de payload:\n```json\n{\n  "file_name": "exemplo.md",\n  "content": "Conteúdo do documento..."\n}\n```',
)
def create_document(doc: Document, user=Depends(get_current_user)):
    logger.info(
        f"📝 Criação de documento solicitada: {doc.file_name} - Usuário: {user.get('email', 'N/A')}"
    )
    file_path = os.path.join(DOCUMENTATION_PATH, doc.file_name)

    if os.path.exists(file_path):
        logger.warning(f"⚠️ Tentativa de criar documento que já existe: {file_path}")
        raise HTTPException(
            status_code=409, detail="Documento com este nome já existe."
        )

    try:
        logger.debug(f"📝 Criando arquivo: {file_path}")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(doc.content)
        logger.info(
            f"✅ Documento criado com sucesso: {doc.file_name} ({len(doc.content)} caracteres)"
        )
        return doc
    except Exception as e:
        logger.error(f"❌ Erro ao criar documento {doc.file_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao criar documento: {e}")


@router.put(
    "/{file_name}",
    response_model=Document,
    summary="Atualizar um documento existente",
    description="Atualiza o conteúdo de um documento markdown existente. Protegido por JWT. Respostas de erro: 401 (não autenticado), 404 (documento não encontrado).",
)
def update_document(
    file_name: str, content: str = Body(..., embed=True), user=Depends(get_current_user)
):
    logger.info(
        f"📝 Atualização de documento solicitada: {file_name} - Usuário: {user.get('email', 'N/A')}"
    )
    file_path = os.path.join(DOCUMENTATION_PATH, file_name)

    if not os.path.exists(file_path):
        logger.warning(f"⚠️ Tentativa de atualizar documento inexistente: {file_path}")
        raise HTTPException(status_code=404, detail="Documento não encontrado.")

    try:
        logger.debug(f"📝 Atualizando arquivo: {file_path}")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(
            f"✅ Documento atualizado com sucesso: {file_name} ({len(content)} caracteres)"
        )
        return {"file_name": file_name, "content": content}
    except Exception as e:
        logger.error(f"❌ Erro ao atualizar documento {file_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao atualizar documento: {e}")


@router.delete(
    "/{file_name}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deletar um documento",
    description="Remove um documento markdown pelo nome do arquivo. Protegido por JWT. Respostas de erro: 401 (não autenticado), 404 (documento não encontrado).",
)
def delete_document(file_name: str, user=Depends(get_current_user)):
    logger.info(
        f"🗑️ Exclusão de documento solicitada: {file_name} - Usuário: {user.get('email', 'N/A')}"
    )
    file_path = os.path.join(DOCUMENTATION_PATH, file_name)

    if not os.path.exists(file_path):
        logger.warning(f"⚠️ Tentativa de excluir documento inexistente: {file_path}")
        raise HTTPException(status_code=404, detail="Documento não encontrado.")

    try:
        logger.debug(f"🗑️ Removendo arquivo: {file_path}")
        os.remove(file_path)
        logger.info(f"✅ Documento excluído com sucesso: {file_name}")
        return None
    except Exception as e:
        logger.error(f"❌ Erro ao excluir documento {file_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao excluir documento: {e}")
