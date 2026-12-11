# RAG Enterprise – 5-Minute Client Presentation

## 1. Introduction (30 seconds)

Good morning.

Today, I am presenting my RAG Enterprise evaluation results. The objective was to identify the best configuration for providing accurate and relevant answers using company documents.

## 2. Experiment Overview (1 minute)

I tested three configurations:

- Variant A: Chunk 256 + Vector Search.
- Variant B: Chunk 512 + Hybrid Search.
- Variant C: Chunk 512 + Hybrid Search + Reranker.

I evaluated all three configurations using a 30-question golden test set.

## 3. Results (1 minute)

Variant A achieved:
- 96.67% Faithfulness.
- 80.97% Answer Relevancy.
- 98.25% Retrieval Precision.
- 100% Context Recall.

Variant B achieved the highest Answer Relevancy at 84.54%.

All three configurations achieved 100% Context Recall.

## 4. Recommendation (1 minute)

I recommend Variant A because it provides the best overall balance.

It achieved the highest Retrieval Precision, tied for the highest Faithfulness, and had the fastest average response time of 20.93 seconds.

## 5. Client Questions (1 minute)

### Can we trust it?

The results are encouraging, but we should not assume every answer is correct. We should verify important answers using company documents.

### What if it is wrong?

The system should provide document references. Users should be able to verify the information, and uncertain answers should be escalated to a human.

## 6. Conclusion (30 seconds)

Based on the evaluation, Variant A is the best candidate for a controlled pilot.

We should continue testing with real-world questions and monitor answer quality before full deployment.

Thank you.