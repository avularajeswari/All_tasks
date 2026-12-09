
from src.document_loader import load_documents
from src.chunking import create_chunks

documents = load_documents("data/documents")

chunks = create_chunks(documents)
print("\n========== CHUNK INVENTORY ==========\n")

for chunk in chunks:
    print("Chunk ID:", chunk["chunk_id"])
    print("Content:", chunk["text"])
    print("-" * 80)
