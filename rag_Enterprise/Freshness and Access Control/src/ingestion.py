
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

from vector_store import get_collection

model = SentenceTransformer("all-MiniLM-L6-v2")

collection = get_collection()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)


def ingest_document(
    text,
    filename,
    page,
    allowed_roles,
    source_name=None
):

    chunks = splitter.split_text(text)

    for i, chunk in enumerate(chunks):

        embedding = model.encode(chunk).tolist()

        chunk_id = f"{filename}_{page}_{i}"

        collection.upsert(
            ids=[chunk_id],
            documents=[chunk],
            embeddings=[embedding],
            metadatas=[{
                "source": source_name or filename,
                "filename": filename,
                "page": page,
                "allowed_roles": allowed_roles
            }]
        )

    print(
        f"Successfully indexed {filename}, page {page}"
    )
