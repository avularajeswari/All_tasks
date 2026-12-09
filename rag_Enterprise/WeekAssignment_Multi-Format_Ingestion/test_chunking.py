
import os

from ingestion.document_loader import load_document
from ingestion.chunking import chunk_documents


folder = "data/documents"

for filename in os.listdir(folder):

    path = os.path.join(folder, filename)

    documents = load_document(path)

    chunks = chunk_documents(
        documents,
        path,
        allowed_roles=["employee", "manager", "hr", "admin"]
    )

    print("\nFile:", filename)
    print("Total chunks:", len(chunks))

    for chunk in chunks[:2]:

        print("\nChunk text:")
        print(chunk["text"])

        print("\nMetadata:")
        print(chunk["metadata"])

        print("-" * 40)
