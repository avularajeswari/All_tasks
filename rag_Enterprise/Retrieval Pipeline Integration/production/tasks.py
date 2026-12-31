
import os
import fitz

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from celery_app import celery
from retrieval import RetrievalPipeline


@celery.task(name="tasks.process_document")
def process_document(file_path: str):

    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    documents = []

    # Read PDF
    with fitz.open(file_path) as pdf:

        for page_number, page in enumerate(pdf):

            content = page.get_text()

            if content.strip():

                documents.append(
                    Document(
                        page_content=content,
                        metadata={
                            "source": os.path.basename(file_path),
                            "page": page_number + 1
                        }
                    )
                )

    if not documents:
        raise ValueError("No readable text found in PDF.")

    # Split PDF into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    # Build retrieval index
    config = {
        "use_bm25": True,
        "use_vector": True,
        "top_k": 5
    }

    pipeline = RetrievalPipeline(
        config,
        os.getenv(
            "OLLAMA_EMBEDDING_MODEL",
            "nomic-embed-text"
        )
    )

    pipeline.build_index(chunks)

    return {
        "status": "completed",
        "filename": os.path.basename(file_path),
        "pages": len(documents),
        "chunks": len(chunks)
    }
