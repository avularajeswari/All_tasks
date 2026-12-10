# Client Summary: RAG System Evaluation

## 1. Project Overview

The purpose of this evaluation was to measure the quality and reliability of an Enterprise Retrieval-Augmented Generation (RAG) system. Two configurations were tested using a golden dataset containing 15 questions, including 3 questions that the system should not answer because the required information was unavailable.

## 2. Evaluation Results

Four RAGAS metrics were used to evaluate the system.

| Metric | Config A | Config B |
|---|---:|---:|
| Faithfulness | 0.70 | 0.80 |
| Answer Relevancy | 0.6786 | 0.7136 |
| Context Precision | 0.8632 | 0.9407 |
| Context Recall | 1.00 | 1.00 |

*Note: Context Precision and Context Recall were evaluated on the 12 answerable questions. The three unanswerable questions were excluded from these context metrics. Faithfulness and Answer Relevancy averages include all 15 questions, including unanswerable questions that received zero scores.*

## 3. Understanding the Metrics in Business Terms

### Faithfulness

Faithfulness measures whether the AI-generated answer is supported by the information retrieved from company documents.

**Business importance:** High faithfulness reduces unsupported answers and helps employees trust information provided by the system.

### Context Precision (Retrieval Precision)

Context precision measures whether the retrieved document information is relevant to the employee's question.

**Business importance:** Higher context precision means less irrelevant information reaches the AI model, helping improve answer quality and reduce unnecessary processing.

### Answer Relevancy

This measures whether the generated response actually addresses the employee's question.

**Business importance:** Relevant answers help employees get useful information quickly.

### Context Recall

This measures whether the retrieved information contains the facts needed to answer the question.

**Business importance:** Higher context recall reduces the risk of missing important policy information.

## 4. Key Findings

- Config B performed better than Config A across all four reported metrics.
- Config B achieved faithfulness of 0.80 compared with 0.70 for Config A.
- Config B achieved context precision of 0.9407 compared with 0.8632 for Config A.
- A retrieval ranking problem was identified in Question 7, where Config A initially retrieved unrelated leave-policy information before salary information.
- A Cross-Encoder reranker was implemented and successfully ranked the relevant salary-policy information first for Question 7.

## 5. Recommendation and Conclusion

Config B is the stronger initial configuration based on the completed evaluation.

The Cross-Encoder reranker is a promising retrieval improvement because it successfully addressed the identified Question 7 ranking issue. A complete RAGAS evaluation of the improved system is still required before confirming its overall performance.

The evaluation demonstrates the importance of retrieving relevant company documents and generating answers grounded in those documents. These improvements can support more reliable enterprise information retrieval and employee self-service.