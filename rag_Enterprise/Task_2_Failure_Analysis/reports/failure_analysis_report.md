# TASK 2 – FAILURE ANALYSIS REPORT

## 1. Introduction

The objective of Task 2 is to identify and analyze the failures in the Retrieval-Augmented Generation (RAG) pipeline and improve its performance.

In this task, the eight lowest-scoring questions from the best-performing configuration (Variant B) were selected. The failures were classified into retrieval and generation issues. One retrieval improvement and one generation improvement were implemented and evaluated.

## 2. Baseline Configuration

Variant B was selected as the baseline configuration.

- Chunk Size: 512
- Chunk Overlap: 80
- Retrieval Method: Hybrid Retrieval
- Reranker: Disabled
- Embedding Model: nomic-embed-text
- LLM Model: llama3.2:3b

The existing Variant B vector database was reused for Task 2.

## 3. Selection of Worst-Scoring Questions

Eight low-scoring questions were selected from the Variant B evaluation results.

1. When may medical documentation be requested?
2. Which department maintains attendance records?
3. What deductions are made from salaries?
4. How early should casual leave normally be requested?
5. Who should employees inform about an absence?
6. Who approves earned leave?
7. When must remote employees be available?
8. What happens after three late arrivals in one month?

These questions were selected for detailed failure analysis and improvement.

## 4. Failure Classification

The selected questions were analyzed based on their RAGAS scores and retrieval behavior.

| Question | Failure Type |
|---|---|
| When may medical documentation be requested? | Generation / Evaluation Issue |
| Which department maintains attendance records? | Generation Failure |
| What deductions are made from salaries? | Retrieval Failure |
| How early should casual leave normally be requested? | Retrieval Failure |
| Who should employees inform about an absence? | Retrieval Failure |
| Who approves earned leave? | Generation Failure |
| When must remote employees be available? | Generation Failure |
| What happens after three late arrivals in one month? | Retrieval Failure |

The retrieval failures indicate that some retrieved chunks may contain irrelevant or less useful information. Generation failures indicate that the generated answers may need better directness, clarity, or relevance.

These classifications are working diagnoses and should be validated against the actual retrieved contexts and generated answers.

## 5. Retrieval Improvement

A retrieval improvement was implemented to improve the relevance of retrieved document chunks.

The improvement includes:

- Retrieving candidate documents using vector similarity search.
- Retrieving candidate documents using BM25 keyword search.
- Combining both rankings using Reciprocal Rank Fusion (RRF).
- Selecting the top three relevant chunks for answer generation.

This approach combines semantic similarity and keyword matching to improve retrieval quality.

## 6. Generation Improvement

A generation improvement was implemented by modifying the prompt.

The improved prompt instructs the language model to:

- Answer the user's question directly.
- Use only information available in the retrieved context.
- Generate short and specific answers.
- Avoid unrelated information.
- Avoid guessing or inventing facts.
- Respond with "The information is not available" when the answer is not present in the context.

The purpose of this improvement is to generate accurate, relevant, and concise responses.

## 7. Before and After Evaluation

After implementing both improvements, the same eight questions were evaluated again using RAGAS.

### Average RAGAS Scores

| Metric | Before Fix | After Fix | Change |
|---|---:|---:|---:|
| Faithfulness | 0.8750 | 0.8750 | 0.0000 |
| Answer Relevancy | 0.6741 | 0.5974 | -0.0767 |
| Context Precision | 0.8927 | 0.9375 | +0.0448 |
| Context Recall | 1.0000 | 1.0000 | 0.0000 |

### Results Analysis

**Faithfulness:** The score remained unchanged at 0.8750. The medical documentation question still requires further investigation because its faithfulness score was zero.

**Answer Relevancy:** The score decreased from 0.6741 to 0.5974. This indicates that the new generation approach did not improve answer relevance overall.

**Context Precision:** The score improved from 0.8927 to 0.9375. This indicates an improvement in the relevance of retrieved context on average.

**Context Recall:** The score remained at 1.0000, indicating that the required information continued to be retrieved for the evaluated questions.

## 8. Remaining Improvements

The following improvements can be explored in future work