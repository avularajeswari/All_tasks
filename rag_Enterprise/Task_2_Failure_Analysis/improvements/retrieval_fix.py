import re
def improve_retrieval(question, chunks, vector_db, bm25):
    """
    Improved hybrid retrieval:
    1. Retrieve candidates using vector search and BM25.
    2. Remove duplicate chunks.
    3. Rank chunks using Reciprocal Rank Fusion.
    4. Return the top 3 relevant contexts.
    """

    candidate_count = 12

    # Vector retrieval
    vector_results = vector_db.similarity_search(
        question,
        k=candidate_count
    )

    # BM25 keyword retrieval
    query_tokens = re.findall(r"\w+", question.lower())
    keyword_scores = bm25.get_scores(query_tokens)

    keyword_indices = sorted(
        range(len(keyword_scores)),
        key=lambda i: keyword_scores[i],
        reverse=True
    )[:candidate_count]

    keyword_results = [
        chunks[index] for index in keyword_indices
    ]

    # Reciprocal Rank Fusion
    rrf_scores = {}
    documents_by_id = {}

    for ranking in [vector_results, keyword_results]:
        for rank, document in enumerate(ranking, start=1):
            doc_id = document.metadata["chunk_id"]

            rrf_scores[doc_id] = (
                rrf_scores.get(doc_id, 0)
                + 1.0 / (60 + rank)
            )

            documents_by_id[doc_id] = document

    ranked_ids = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    # Keep only the top 3 unique chunks
    selected = [
        documents_by_id[doc_id]
        for doc_id in ranked_ids[:3]
    ]

    return selected
