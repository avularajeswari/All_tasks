
from retrieval.chunking import load_and_chunk_documents
from retrieval.bm25_search import BM25Search
from retrieval.vector_search import VectorSearch

class HybridSearch:

    def __init__(self, chunks):

        self.chunks = chunks

        # Initialize both retrieval systems
        self.bm25 = BM25Search(chunks)
        self.vector = VectorSearch(chunks)

    def search(self, query, top_k=20, rrf_k=60):

        # Get BM25 results
        bm25_results = self.bm25.search(
            query, top_k=len(self.chunks)
        )

        # Get Vector Search results
        vector_results = self.vector.search(
            query, top_k=len(self.chunks)
        )

        # Store combined RRF scores
        rrf_scores = {}

        # BM25 ranking contribution
        for result in bm25_results:

            document = result["document"]
            rank = result["rank"]

            rrf_scores[document] = (
                rrf_scores.get(document, 0)
                + 1 / (rrf_k + rank)
            )

        # Vector ranking contribution
        for result in vector_results:

            document = result["document"]
            rank = result["rank"]

            rrf_scores[document] = (
                rrf_scores.get(document, 0)
                + 1 / (rrf_k + rank)
            )

        # Sort documents by combined RRF score
        ranked_documents = sorted(
            rrf_scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

        results = []

        for rank, (document, score) in enumerate(
            ranked_documents[:top_k], start=1
        ):

            results.append({
                "rank": rank,
                "score": score,
                "document": document
            })

        return results

if __name__ == "__main__":

    file_path = "data/documents/sample_documents.txt"

    chunks = load_and_chunk_documents(file_path)

    hybrid = HybridSearch(chunks)

    queries = [
        "HR-204",
        "How many paid leaves do employees receive?",
        "How can employees protect their passwords?",
        "What is the employee resignation notice period?"
    ]

    for query in queries:

        print("\nQuery:", query)

        results = hybrid.search(query, top_k=3)

        for result in results:

            print("\nRank:", result["rank"])
            print("RRF Score:", round(result["score"], 5))
            print("Document:", result["document"][:100])