
from rank_bm25 import BM25Okapi
import os

# Get project root directory
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# Load documents
DOCUMENT_PATH = os.path.join(
    BASE_DIR, "data", "documents.txt"
)

with open(DOCUMENT_PATH, "r", encoding="utf-8") as file:
    documents = [
        line.strip()
        for line in file
        if line.strip()
    ]

# Tokenize documents
tokenized_docs = [
    doc.lower().split()
    for doc in documents
]

# Create BM25 model
bm25 = BM25Okapi(tokenized_docs)


def bm25_search(query, k=3):

    # Tokenize user query
    tokenized_query = query.lower().split()

    # Calculate BM25 scores
    scores = bm25.get_scores(tokenized_query)

    # Sort documents by score
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    # Return top k document IDs
    return ranked_indices[:k]


# Test BM25 search
if __name__ == "__main__":

    query = "How many annual paid leave days?"

    results = bm25_search(query, k=3)

    print("\nBM25 Search Results:")

    for doc_id in results:
        print(f"\nDocument ID: {doc_id}")
        print(documents[doc_id])
