import re

from langchain_core.documents import Document

from ...logging_config import get_metadata_logger

logger = get_metadata_logger()


def process_iniciativas_markdown(markdown_text, filepath):
    documents = []

    if "Iniciativas.md" in filepath:
        unidades = re.split(r"(## Unidade:)", markdown_text)
        if len(unidades) <= 1:
            # Se não encontrar unidades, criar um documento único
            documents.append(
                Document(
                    page_content=markdown_text,
                    metadata={"source": filepath, "document_type": "iniciativas"},
                )
            )
        else:
            for i in range(1, len(unidades), 2):
                if i + 1 < len(unidades):
                    unidade_content = unidades[i + 1]
                    unidade_name = (
                        unidade_content.split("\n", 1)[0].split("_")[0].strip()
                    )

                    combined_text = (
                        f"## Unidade: {unidade_name}\n{unidade_content.strip()}"
                    )
                    documents.append(
                        Document(
                            page_content=combined_text,
                            metadata={"unidade": unidade_name, "source": filepath},
                        )
                    )
    else:
        # Fallback para qualquer arquivo de iniciativas
        documents.append(
            Document(
                page_content=markdown_text,
                metadata={"source": filepath, "document_type": "iniciativas"},
            )
        )

    return documents
