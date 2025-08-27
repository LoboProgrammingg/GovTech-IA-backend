from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


def process_diagnostico_iesgo_markdown(content: str, file_path: str):
    """Processa o arquivo diagnostico_iesgo_structured.md."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        separators=["\n\n", "\n", " ", ""]
    )
    
    # Criar documento com metadata
    doc = Document(
        page_content=content,
        metadata={
            "source": file_path,
            "file_type": "markdown",
            "document_type": "diagnostico_iesgo"
        }
    )
    
    # Dividir em chunks
    chunks = text_splitter.split_documents([doc])
    
    return chunks
