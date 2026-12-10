# RAG Failure Analysis Report

## Overview

Three questions were selected for detailed investigation using the RAGAS scores and retrieved responses from both configurations.

## Detailed findings

### Question 3

**Question:** How should employees protect company information?

**Observed issue:** Low answer relevancy in Config A (0.3552).

**Failure classification:** Possible evaluation-model issue

**Config A answer:**
According to the context, employees must protect confidential company information (point 6).

**Config B answer:**
According to point 6 in the context, employees must protect confidential company information.

**Analysis:** The answer correctly states that employees must protect confidential company information. The retrieved context contains this exact information. Config B also gives a correct answer. The low score may indicate an evaluator inconsistency rather than an actual retrieval or generation failure.

---

### Question 7

**Question:** How do employees receive their salaries?

**Observed issue:** Low context precision in Config A (0.4500).

**Failure classification:** Retrieval failure

**Config A answer:**
According to the context, employees receive their salaries through direct bank transfer.

**Config B answer:**
According to the context, employees receive their salaries through direct bank transfer.

**Analysis:** Config A retrieves unrelated leave-policy content before the relevant salary-policy chunk. Config B retrieves salary information first. The answer itself is correct in both configurations. This indicates that Config A has a retrieval ranking problem.

---

### Question 8

**Question:** When do employees receive their salary slips?

**Observed issue:** Faithfulness score of 0.0000 in Config A.

**Failure classification:** Possible evaluation-model issue

**Config A answer:**
According to the context, employees receive their salary slips every month.

**Config B answer:**
According to the context, employees receive their salary slips every month.

**Analysis:** Both configurations answer that employees receive salary slips every month. The retrieved context explicitly supports this statement. The zero faithfulness score therefore appears inconsistent with the available evidence and should be reviewed rather than treated as a confirmed generation failure.

---

## Improvement decision

**Selected improvement: Use Config B's reranking approach.**

The salary-payment example shows that Config B places the relevant salary-policy information ahead of unrelated leave-policy content. This improves retrieval ordering and is consistent with Config B's higher overall context precision.

## Conclusion

Config B is the stronger configuration based on the completed 15-question evaluation. The investigation identified a retrieval ranking issue in Config A. Two other low metric scores require cautious interpretation because the answers are supported by their retrieved contexts.