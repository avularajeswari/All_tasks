
from sentence_transformers import CrossEncoder

class CrossEncoderReranker:

    def __init__(self):

        print("Loading Cross-Encoder model...")

        self.model = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2"
        )

        print("Cross-Encoder loaded successfully!")

    def rerank(self, query, documents, top_k=5):

        # Create query-document pairs
        pairs = [
            [query, result["document"]]
            for result in documents
        ]

        # Calculate relevance scores
        scores = self.model.predict(pairs)

        # Attach scores to documents
        reranked_results = []

        for result, score in zip(documents, scores):

            reranked_results.append({
                "score": float(score),
                "document": result["document"]
            })

        # Sort by Cross-Encoder relevance score
        reranked_results.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        # Keep only top 5
        final_results = []

        for rank, result in enumerate(
            reranked_results[:top_k], start=1
        ):

            final_results.append({
                "rank": rank,
                "score": result["score"],
                "document": result["document"]
            })

        return final_results

if __name__ == "__main__":

    from retrieval.chunking import load_and_chunk_documents
    from retrieval.hybrid_search import HybridSearch

    file_path = "data/documents/sample_documents.txt"

    chunks = load_and_chunk_documents(file_path)

    # First retrieve top 20 using Hybrid Search
    hybrid = HybridSearch(chunks)

    # Initialize Cross-Encoder
    reranker = CrossEncoderReranker()

    query = "How many paid leaves do employees receive?"

    hybrid_results = hybrid.search(
        query,
        top_k=20
    )

    # Rerank and keep top 5
    results = reranker.rerank(
        query,
        hybrid_results,
        top_k=5
    )

    print("\nQuery:", query)
    print("\nFinal Reranked Results:")

    for result in results:

        print("\nRank:", result["rank"])
        print("Score:", round(result["score"], 4))
        print("Document:", result["document"][:150])