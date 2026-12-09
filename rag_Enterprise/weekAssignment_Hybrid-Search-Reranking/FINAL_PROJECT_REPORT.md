# Final Project Report
## Hybrid Search and Reranking for Enterprise Document Retrieval

### 1. Introduction

The objective of this project was to implement and evaluate a hybrid information retrieval system for enterprise documents.

The system combines traditional keyword-based search with semantic vector search. Reciprocal Rank Fusion combines the results, and a Cross-Encoder reranks the retrieved candidates.

### 2. Implementation

The project was implemented using Python.

The following components were developed:

1. Document chunking: Divided 40 enterprise policy documents into individual chunks.
2. BM25 retrieval: Implemented keyword-based document retrieval.
3. Vector retrieval: Generated document embeddings using Sentence Transformers and indexed them using FAISS.
4. Hybrid retrieval: Combined BM25 and vector rankings using Reciprocal Rank Fusion.
5. Reranking: Used a Cross-Encoder to rerank up to 20 retrieved candidates and retain the top 5.

### 3. Dataset

The evaluation dataset contained:

- 40 enterprise policy documents.
- 4 policy categories: HR, IT, Finance, and Security.
- 20 evaluation questions.
- Expected policy codes as ground-truth labels.

The questions tested both exact policy-code searches and natural-language meaning-based searches.

### 4. Evaluation Metric

Hit Rate @3 was used to measure retrieval performance.

A query was considered successful if its expected policy document appeared among the first three retrieved results.

Formula:

Hit Rate @3 = (Successful queries / Total queries) × 100

### 5. Experimental Results

The four retrieval methods produced the following results:

| Method | Successful Queries | Hit Rate @3 |
|---|---:|---:|
| BM25 | 19/20 | 95% |
| Vector Search | 18/20 | 90% |
| Hybrid Search | 20/20 | 100% |
| Hybrid + Reranker | 20/20 | 100% |

### 6. Result Analysis

**BM25 Search**

BM25 achieved 95%. It performed well on keyword-based and policy-code queries but missed one workplace grievance question.

**Vector Search**

Vector search achieved 90%. It performed well on semantic queries but missed two questions involving exact policy-code retrieval.

**Hybrid Search**

Hybrid search achieved 100%. Combining keyword-based and semantic retrieval helped retrieve all expected documents within the top three results.

**Hybrid Search with Reranking**

The Cross-Encoder reranked the hybrid candidates and retained the top five results. It achieved 100% Hit Rate @3, matching hybrid search performance.

### 7. Conclusion

The experimental results demonstrate that combining keyword-based and semantic retrieval can improve enterprise document search.

Hybrid Search achieved the highest observed Hit Rate @3 of 100% on this evaluation dataset.

Cross-Encoder reranking maintained that performance.

The experiment successfully implemented and compared four retrieval approaches and demonstrated the usefulness of hybrid retrieval for enterprise RAG applications.

### 8. Limitations and Future Scope

The evaluation used 40 documents and 20 questions. Therefore, the results should not be interpreted as a guarantee of performance on larger enterprise datasets.

Future improvements include:

- Increasing the number of documents and evaluation questions.
- Testing more ambiguous and difficult queries.
- Evaluating MRR and NDCG.
- Comparing embedding models and reranking models.
- Testing retrieval latency and scalability.
- Adding metadata-based access control.