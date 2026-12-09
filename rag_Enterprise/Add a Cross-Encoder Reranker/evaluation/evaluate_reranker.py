
import json
import time
import os
import pandas as pd

from src.hybrid_search import hybrid_search
from src.reranker import CrossEncoderReranker


def get_rank(chunks, correct_chunk_id):

    for position, chunk in enumerate(chunks, start=1):

        if chunk["chunk_id"] == correct_chunk_id:
            return position

    return None


def evaluate():

    with open(
        "evaluation/questions.json",
        "r",
        encoding="utf-8"
    ) as file:

        questions = json.load(file)

    reranker = CrossEncoderReranker()

    results = []

    before_ranks = []
    after_ranks = []
    latencies = []

    for index, item in enumerate(questions, start=1):

        question = item["question"]
        correct_chunk_id = item["correct_chunk_id"]

        print(f"\nQuestion {index}: {question}")

        # Step 1: Retrieve top 20 chunks
        retrieved_chunks = hybrid_search(
            question,
            top_k=20
        )

        print(
            "Retrieved chunks:",
            len(retrieved_chunks)
        )

        if not retrieved_chunks:
            print("No chunks retrieved.")
            continue

        # Step 2: Calculate rank before reranking
        before_rank = get_rank(
            retrieved_chunks,
            correct_chunk_id
        )

        # Step 3: Measure Cross-Encoder latency
        start_time = time.perf_counter()

        # Return ALL reranked chunks
        reranked_all = reranker.rerank_all(
            question,
            retrieved_chunks
        )

        end_time = time.perf_counter()

        latency = (end_time - start_time) * 1000

        # Step 4: Calculate rank in the FULL reranked list
        after_rank = get_rank(
            reranked_all,
            correct_chunk_id
        )

        # Step 5: Keep final top 5
        final_top5 = reranked_all[:5]

        final_top5_rank = get_rank(
            final_top5,
            correct_chunk_id
        )

        if before_rank is not None:
            before_ranks.append(before_rank)
        else:
            print("Correct chunk not found in retrieved top 20.")

        if after_rank is not None:
            after_ranks.append(after_rank)
        else:
            print("Correct chunk not found after reranking.")

        latencies.append(latency)

        print("Rank before:", before_rank)
        print("Rank after:", after_rank)
        print("In final top 5:", final_top5_rank is not None)

        print(f"Extra latency: {latency:.2f} ms")

        results.append({

            "question": question,

            "correct_chunk_id": correct_chunk_id,

            "rank_before": before_rank,

            "rank_after": after_rank,

            "in_final_top5": final_top5_rank is not None,

            "final_top5_rank": final_top5_rank,

            "extra_latency_ms": round(latency, 2)

        })

    # Calculate average ranks
    avg_before = (
        sum(before_ranks) / len(before_ranks)
        if before_ranks else None
    )

    avg_after = (
        sum(after_ranks) / len(after_ranks)
        if after_ranks else None
    )

    avg_latency = (
        sum(latencies) / len(latencies)
        if latencies else 0
    )

    top5_count = sum(
        1 for result in results
        if result["in_final_top5"]
    )

    print("\n========== FINAL RESULTS ==========")

    print("Average rank before:", avg_before)

    print("Average rank after:", avg_after)

    print(f"Average extra latency: {avg_latency:.2f} ms")

    print(
        "Correct chunks found before:",
        f"{len(before_ranks)}/{len(questions)}"
    )

    print(
        "Correct chunks found after reranking:",
        f"{len(after_ranks)}/{len(questions)}"
    )

    print(
        "Correct chunks in final top 5:",
        f"{top5_count}/{len(questions)}"
    )

    # Save results
    os.makedirs("results", exist_ok=True)

    pd.DataFrame(results).to_csv(
        "results/reranking_results.csv",
        index=False
    )

    print("\nResults saved successfully!")


if __name__ == "__main__":
    evaluate()
