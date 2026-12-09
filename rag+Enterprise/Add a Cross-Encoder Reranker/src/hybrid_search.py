
import numpy as np

from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.document_loader import load_documents
from src.chunking import create_chunks


# Step 1: Load documents
documents = load_documents("data/documents")

# Step 2: Create chunks
ALL_CHUNKS = create_chunks(
    documents,
    chunk_size=50
)

print("Total documents:", len(documents))
print("Total chunks:", len(ALL_CHUNKS))


# Step 3: Check empty documents
if not ALL_CHUNKS:
    raise ValueError(
        "No chunks found. Please check data/documents folder."
    )


# Step 4: Create BM25 index
tokenized_corpus = [
    chunk["text"].lower().split()
    for chunk in ALL_CHUNKS
]

bm25 = BM25Okapi(tokenized_corpus)


# Step 5: Create TF-IDF index
vectorizer = TfidfVectorizer()

tfidf_matrix = vectorizer.fit_transform(
    [chunk["text"] for chunk in ALL_CHUNKS]
)


# Step 6: Hybrid Search
def hybrid_search(question, top_k=20):

    # BM25 scores
    bm25_scores = np.array(
        bm25.get_scores(question.lower().split())
    )

    # TF-IDF similarity scores
    query_vector = vectorizer.transform([question])

    vector_scores = cosine_similarity(
        query_vector,
        tfidf_matrix
    ).flatten()

    # Normalize scores
    if bm25_scores.max() > 0:
        bm25_scores = bm25_scores / bm25_scores.max()

    if vector_scores.max() > 0:
        vector_scores = vector_scores / vector_scores.max()

    # Combine scores
    combined_scores = (
        0.5 * bm25_scores +
        0.5 * vector_scores
    )

    # Sort chunks by hybrid score
    ranked_indices = np.argsort(
        combined_scores
    )[::-1]

    results = []

    # Retrieve top 20 chunks
    for index in ranked_indices[:top_k]:

        chunk = ALL_CHUNKS[index].copy()

        chunk["hybrid_score"] = float(
            combined_scores[index]
        )

        results.append(chunk)

    print(
        f"Retrieved {len(results)} chunks "
        f"out of {len(ALL_CHUNKS)}"
    )

    return results
