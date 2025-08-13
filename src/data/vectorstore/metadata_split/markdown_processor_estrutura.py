import re

from langchain_core.documents import Document

from ...logging_config import get_metadata_logger

logger = get_metadata_logger()


def process_estrutura_markdown(
    markdown_text: str, filepath: str
) -> list[Document]:
    documents = []

    if "estrutura_processos_structured.md" in filepath:
        # Procurar por seções que começam com "## GERIR:"
        secoes_content = re.findall(
            r"(## GERIR:.*?)(?=## GERIR:|\Z)", 
            markdown_text, 
            re.DOTALL
        )

        if not secoes_content:
            raise ValueError(
                "❌ O arquivo Markdown da estrutura não encontrou nenhum "
                "padrão '## GERIR:' para iniciar a divisão."
            )

        for content in secoes_content:
            # Extrair o nome da seção (ex: "ESTRATÉGIA E PLANEJAMENTO")
            section_name = (
                content.split("\n", 1)[0]
                .replace("## GERIR:", "")
                .strip()
            )

            document_text = content.strip()

            documents.append(
                Document(
                    page_content=document_text,
                    metadata={"secao": section_name},
                )
            )
    else:
        raise ValueError(
            "❌ O arquivo fornecido não é 'estrutura_processos_structured.md'."
        )

    return documents
