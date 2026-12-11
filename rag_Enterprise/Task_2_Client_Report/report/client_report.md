# RAG Enterprise - Client Evaluation Report

**Date:** 11 December 2026

## 1. Executive Summary

We evaluated three Retrieval-Augmented Generation (RAG) configurations using 30 golden test questions.

The objective was to identify which configuration provides accurate, relevant and reliable answers using company documents.

Based on the evaluation, Variant A provides the best overall balance of answer support, retrieval precision and response speed.

## 2. Experiment Configurations

| Variant | Configuration |
|---|---|
| A | Chunk 256 + Vector Search |
| B | Chunk 512 + Hybrid Search |
| C | Chunk 512 + Hybrid Search + Reranker |

## 3. Evaluation Results

| Metric | Variant A | Variant B | Variant C |
|---|---:|---:|---:|
| Faithfulness | 96.67% | 96.67% | 93.33% |
| Answer Relevancy | 80.97% | 84.54% | 77.29% |
| Retrieval Precision | 98.25% | 95.92% | 97.61% |
| Context Recall | 100% | 100% | 100% |

## 4. Business Interpretation

**Faithfulness:** Measures whether generated answers are supported by retrieved company information.

**Answer Relevancy:** Measures whether the answer addresses the customer's question.

**Retrieval Precision:** Measures how relevant the documents retrieved by the system are. Higher precision means less irrelevant information is retrieved.

**Context Recall:** Measures whether the retrieved information contains the information needed to answer the question.

Variant A achieved the highest retrieval precision of 98.25%.

Variant B achieved the highest answer relevancy of 84.54%.

All three variants achieved 100% context recall on the test set.

## 5. Recommended Configuration

We recommend Variant A (Chunk 256 + Vector Search).

Reasons:
- Highest retrieval precision.
- Highest faithfulness, tied with Variant B.
- 100% context recall.
- Fastest average response time at 20.93 seconds.

## 6. Can We Trust It?

The results are encouraging. However, the system should be used with source verification and human oversight. Evaluation scores do not guarantee that every future answer will be correct.

## 7. What If It Is Wrong?

- Show supporting company document references.
- Allow users to verify answers.
- Escalate uncertain questions to a human.
- Record incorrect answers and improve the system.
- Re-test after changes.

## 8. Known Limitations

- Evaluation was performed on only 30 golden questions.
- Real-world questions may be different.
- Document quality and freshness affect answer quality.
- Response times may change under production load.
- Estimated API cost was recorded as zero and requires verification.

## 9. Next Steps

1. Pilot Variant A.
2. Test more real-world questions.
3. Add source references to answers.
4. Introduce human review for important decisions.
5. Monitor quality, speed and actual operating costs.

## 10. Conclusion

Variant A is the strongest candidate based on the current evaluation. We recommend moving it into a controlled pilot with continuous monitoring and human oversight.
