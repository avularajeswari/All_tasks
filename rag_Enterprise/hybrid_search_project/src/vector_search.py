
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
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

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Convert documents into embeddings
doc_embeddings = model.encode(documents)


def vector_search(query, k=3):

    # Convert query into embedding
    query_embedding = model.encode([query])

    # Calculate cosine similarity
    scores = cosine_similarity(
        query_embedding,
        doc_embeddings
    )[0]

    # Sort by similarity score
    ranked_indices = np.argsort(scores)[::-1]

    # Return top K document IDs
    return ranked_indices[:k].tolist()


# Test vector search
if __name__ == "__main__":

    query = "How many holidays can an employee take?"

    results = vector_search(query, k=3)

    print("\nVector Search Results:")

    for doc_id in results:
        print(f"\nDocument ID: {doc_id}")
        print(documents[doc_id])
