# BM25 and Vector Search Baselines

## Comparison

1. BM25 performs better for exact keyword searches, policy numbers, names, and codes such as HR-204.
2. BM25 uses word matching and term frequency to rank relevant document chunks.
3. Vector Search performs better for meaning-based questions, synonyms, and different wording.
4. Vector Search uses semantic embeddings to identify chunks with similar meanings.

## Test Results

- Total questions tested: 10
- BM25 correct source hits in top 3: 10/10
- Vector correct source hits in top 3: 10/10

Both methods retrieved the expected source document within the top 3 for all 10 test questions.