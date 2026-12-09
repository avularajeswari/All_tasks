
import re
from rank_bm25 import BM25Okapi

from retrieval.chunking import load_and_chunk_documents

def tokenize(text):
    """
    Convert text into lowercase tokens.
    Preserve policy codes such as HR-204.
    """
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())

class BM25Search:

    def __init__(self, chunks):

        self.chunks = chunks

        # Tokenize all document chunks
        tokenized_chunks = [
            tokenize(chunk) for chunk in chunks
        ]

        # Build BM25 index
        self.bm25 = BM25Okapi(tokenized_chunks)

    def search(self, query, top_k=3):

        query_tokens = tokenize(query)

        scores = self.bm25.get_scores(query_tokens)

        # Sort documents by BM25 score
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        results = []

        for idx in ranked_indices[:top_k]:

            results.append({
                "rank": len(results) + 1,
                "score": float(scores[idx]),
                "document": self.chunks[idx]
            })

        return results

if __name__ == "__main__":

    file_path = "data/documents/sample_documents.txt"

    chunks = load_and_chunk_documents(file_path)

    bm25_search = BM25Search(chunks)

    queries = [
        "HR-204",
        "paid leaves",
        "password security"
    ]

    for query in queries:

        print("\nQuery:", query)

        results = bm25_search.search(query, top_k=3)

        for result in results:

            print("\nRank:", result["rank"])
            print("Score:", round(result["score"], 4))
            print("Document:", result["document"][:100])