# RAG Failure Analysis Report

## Overview

Three questions were selected for detailed investigation using RAGAS scores and retrieved responses from both configurations. A Cross-Encoder reranker was implemented to address the retrieval ranking issue identified in Question 7.

## Detailed findings

### Question 3

**Question:** How should employees protect company information?

**Observed issue:** Low answer relevancy in Config A (0.3552).

**Failure classification:** Possible evaluation-model issue.

**Analysis:** Both configurations correctly state that employees must protect confidential company information. The retrieved context contains this exact information. The low score may indicate evaluator inconsistency rather than an actual retrieval or generation failure.

### Question 7

**Question:** How do employees receive their salaries?

**Observed issue:** Low context precision in Config A (0.4500).

**Failure classification:** Retrieval ranking failure.

**Analysis:** Config A retrieves unrelated leave-policy content before the relevant salary-policy chunk. Config B retrieves salary information first.

**Improvement implemented:** A Cross-Encoder reranker was added to rerank the combined BM25 and FAISS retrieval results.

**Improved retrieval result:** The reranker placed the relevant salary-policy information at the top. The first retrieved context contains the monthly salary payment details and the direct bank transfer method, matching the expected answer.

### Question 8

**Question:** When do employees receive their salary slips?

**Observed issue:** Faithfulness score of 0.0000 in Config A.

**Failure classification:** Possible evaluation-model issue.

**Analysis:** Both configurations answer that employees receive salary slips every month. The retrieved context explicitly supports this statement. The zero faithfulness score appears inconsistent with the available evidence and should be reviewed rather than treated as a confirmed generation failure.

## Improvement decision

**Selected improvement: Cross-Encoder reranking.**

The Cross-Encoder reranker was implemented successfully and tested on all 15 questions. For Question 7, the relevant salary-policy information was ranked first, ahead of unrelated policy content.

This demonstrates an improvement in retrieval ordering for the identified failure case. A complete comparison of all 15 questions and updated RAGAS scores is still required before claiming an overall improvement.

## Conclusion

Config B performed better than Config A in the initial evaluation. The investigation identified a retrieval ranking issue in Config A. The Cross-Encoder reranker successfully addressed the observed Question 7 ranking issue. Two other low metric scores require cautious interpretation because the answers are supported by their retrieved contexts.