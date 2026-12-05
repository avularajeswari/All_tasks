
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


# Load chunks
CHUNKS_PATH = Path(__file__).resolve().parent / "data" / "chunks.json"

with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
    chunks = json.load(file)


# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")


# Create embeddings for all chunks
chunk_texts = [
    chunk["content"]
    for chunk in chunks
]

chunk_embeddings = model.encode(
    chunk_texts,
    normalize_embeddings=True
)


# Vector search function
def vector_search(query, k=3):

    # Convert question into an embedding
    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )[0]

    # Calculate cosine similarity
    scores = np.dot(chunk_embeddings, query_embedding)

    # Get top k chunk indexes
    ranked_indices = np.argsort(scores)[::-1][:k]

    results = []

    for index in ranked_indices:

        results.append({
            "chunk_id": chunks[index]["chunk_id"],
            "source": chunks[index]["source"],
            "content": chunks[index]["content"],
            "score": round(float(scores[index]), 4)
        })

    return results


# Test vector search
if __name__ == "__main__":

    question = "How much annual leave can employees take?"

    results = vector_search(question, k=3)

    print("\n========== VECTOR SEARCH RESULTS ==========")

    print("\nQuestion:", question)

    for result in results:

        print("\nChunk ID:", result["chunk_id"])
        print("Source:", result["source"])
        print("Score:", result["score"])
        print("Content:", result["content"])
