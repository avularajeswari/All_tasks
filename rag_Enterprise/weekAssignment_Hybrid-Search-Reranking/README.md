# Task 2: Hybrid Search and Reranking

## 1. Project Overview

This project implements an enterprise document retrieval system using BM25 keyword search, vector search, Reciprocal Rank Fusion (RRF), and Cross-Encoder reranking.

The main objective is to compare different retrieval approaches and evaluate their performance using Hit Rate @3.

The system uses 40 enterprise policy documents and 20 test questions.

## 2. Project Objectives

- Implement BM25 keyword-based retrieval.
- Implement semantic vector search using Sentence Transformers.
- Create a FAISS vector index.
- Combine BM25 and vector search using Reciprocal Rank Fusion.
- Implement Cross-Encoder reranking.
- Retrieve the top 20 hybrid candidates and rerank them to keep the top 5.
- Evaluate retrieval performance using Hit Rate @3.
- Compare all four retrieval methods.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Rank-BM25 | Keyword-based retrieval |
| Sentence Transformers | Text embeddings |
| FAISS | Vector similarity search |
| Cross-Encoder | Result reranking |
| NumPy | Numerical operations |
| Pandas | Evaluation and CSV generation |
| PyTorch | Machine learning model support |

## 4. Project Structure

```text
weekAssignment_Hybrid-Search-Reranking/
│
├── data/
│   └── documents/
│       └── sample_documents.txt
│
├── retrieval/
│   ├── __init__.py
│   ├── chunking.py
│   ├── bm25_search.py
│   ├── vector_search.py
│   ├── hybrid_search.py
│   └── reranker.py
│
├── evaluation/
│   ├── test_questions.py
│   └── evaluate_retrieval.py
│
├── results/
│   ├── question_level_results.csv
│   └── retrieval_comparison.csv
│
├── main.py
├── requirements.txt
└── README.md
```

## 5. Dataset

The project contains 40 enterprise policy documents.

The documents cover:

- Human Resources (HR)
- Information Technology (IT)
- Finance (FIN)
- Information Security (SEC)

Each policy is divided into a separate document chunk using its policy heading.

Total documents/chunks: 40.

## 6. Retrieval Approaches

### A. BM25 Search

BM25 is a keyword-based information retrieval algorithm.

It ranks documents according to query-term relevance.

Implementation: `retrieval/bm25_search.py`

### B. Vector Search

Vector search converts documents and queries into numerical embeddings using:

`sentence-transformers/all-MiniLM-L6-v2`

FAISS is used to find similar document vectors.

Implementation: `retrieval/vector_search.py`

### C. Hybrid Search

Hybrid search combines BM25 and vector search results using Reciprocal Rank Fusion.

RRF formula:

RRF(d) = Σ 1 / (k + rank(d))

The default RRF constant is 60.

This combines keyword relevance and semantic relevance.

Implementation: `retrieval/hybrid_search.py`

### D. Cross-Encoder Reranking

The Cross-Encoder evaluates query-document pairs and assigns relevance scores.

Model:

`cross-encoder/ms-marco-MiniLM-L-6-v2`

Workflow:

1. Retrieve up to 20 candidates using hybrid search.
2. Score the query-document pairs using the Cross-Encoder.
3. Sort candidates by relevance score.
4. Keep the top 5 results.

Implementation: `retrieval/reranker.py`

## 7. Evaluation Methodology

The retrieval system was evaluated using 20 test questions.

The expected policy code was used as the ground truth.

Metric: Hit Rate @3.

A question is counted as a HIT when the expected policy document appears within the first three results.

Formula:

Hit Rate @3 = (Number of successful queries / Total queries) × 100

## 8. Evaluation Results

| Retrieval Method | Hits | Hit Rate @3 |
|---|---:|---:|
| BM25 | 19/20 | 95% |
| Vector Search | 18/20 | 90% |
| Hybrid Search | 20/20 | 100% |
| Hybrid + Reranker | 20/20 | 100% |

### Result Analysis

- BM25