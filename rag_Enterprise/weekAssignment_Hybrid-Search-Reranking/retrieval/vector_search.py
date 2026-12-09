
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer
from retrieval.chunking import load_and_chunk_documents

class VectorSearch:

    def __init__(self, chunks):

        self.chunks = chunks

        print("Loading embedding model...")

        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

        print("Creating document embeddings...")

        embeddings = self.model.encode(
            chunks,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        embeddings = embeddings.astype("float32")

        # Create FAISS vector index
        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

        print("Vector index created successfully!")

    def search(self, query, top_k=3):

        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        query_embedding = query_embedding.astype("float32")

        scores, indices = self.index.search(
            query_embedding,
            min(top_k, len(self.chunks))
        )

        results = []

        for rank, (score, idx) in enumerate(
            zip(scores[0], indices[0]), start=1
        ):

            if idx == -1:
                continue

            results.append({
                "rank": rank,
                "score": float(score),
                "document": self.chunks[idx]
            })

        return results

if __name__ == "__main__":

    file_path = "data/documents/sample_documents.txt"

    chunks = load_and_chunk_documents(file_path)

    vector_search = VectorSearch(chunks)

    queries = [
        "HR-204",
        "How many paid leaves do employees receive?",
        "How can employees protect their passwords?"
    ]

    for query in queries:

        print("\nQuery:", query)

        results = vector_search.search(query, top_k=3)

        for result in results:

            print("\nRank:", result["rank"])
            print("Score:", round(result["score"], 4))
            print("Document:", result["document"][:100])