
import json
from pathlib import Path
from document_loader import load_documents


def create_chunks(documents, chunk_size=40, overlap=10):

    chunks = []

    for doc in documents:

        words = doc["content"].split()
        start = 0

        while start < len(words):

            end = start + chunk_size

            chunk_text = " ".join(words[start:end])

            chunks.append({
                "chunk_id": len(chunks) + 1,
                "source": doc["source"],
                "content": chunk_text
            })

            start += chunk_size - overlap

    return chunks


def save_chunks(chunks):

    output_path = Path(__file__).resolve().parent / "data" / "chunks.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(chunks, file, indent=4)

    print("\nChunks saved successfully!")
    print("File location:", output_path)


if __name__ == "__main__":

    documents = load_documents()

    chunks = create_chunks(documents)

    print("\n========== DOCUMENT CHUNKS ==========")

    for chunk in chunks:
        print("\nChunk ID:", chunk["chunk_id"])
        print("Source:", chunk["source"])
        print("Content:", chunk["content"])

    print("\nTotal chunks created:", len(chunks))

    save_chunks(chunks)
