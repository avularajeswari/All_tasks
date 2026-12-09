def create_chunks(documents, chunk_size=50):
    chunks = []

    for document in documents:
        words = document["text"].split()

        for i in range(0, len(words), chunk_size):
            chunk_text = " ".join(words[i:i + chunk_size])

            chunk_id = f"chunk_{len(chunks) + 1:03d}"

            chunks.append({
                "chunk_id": chunk_id,
                "text": chunk_text
            })

    print("Total chunks created:", len(chunks))
    return chunks