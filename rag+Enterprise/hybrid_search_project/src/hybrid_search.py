
from src.bm25_search import bm25_search
from src.vector_search import vector_search
import os

# Load documents
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DOCUMENT_PATH = os.path.join(
    BASE_DIR, "data", "documents.txt"
)

with open(DOCUMENT_PATH, "r", encoding="utf-8") as file:
    documents = [
        line.strip()
        for line in file
        if line.strip()
    ]


def hybrid_search(query, k=3, weight=0.5):

    # Validate weight
    if not 0 <= weight <= 1:
        raise ValueError("Weight must be between 0 and 1")

    # Get BM25 results
    bm25_results = bm25_search(query, k=10)

    # Get Vector results
    vector_results = vector_search(query, k=10)

    # Store RRF scores
    rrf_scores = {}

    # BM25 contribution
    for rank, doc_id in enumerate(bm25_results, start=1):

        score = weight / (60 + rank)

        rrf_scores[doc_id] = (
            rrf_scores.get(doc_id, 0) + score
        )

    # Vector contribution
    for rank, doc_id in enumerate(vector_results, start=1):

        score = (1 - weight) / (60 + rank)

        rrf_scores[doc_id] = (
            rrf_scores.get(doc_id, 0) + score
        )

    # Sort documents by RRF score
    ranked_results = sorted(
        rrf_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    return ranked_results[:k]


# Test Hybrid Search
if __name__ == "__main__":

    query = "How many holidays can an employee take?"

    results = hybrid_search(
        query,
        k=3,
        weight=0.5
    )

    print("\nHybrid Search Results:")

    for doc_id, score in results:

        print(f"\nDocument ID: {doc_id}")
        print("RRF Score:", round(score, 6))
        print(documents[doc_id])
