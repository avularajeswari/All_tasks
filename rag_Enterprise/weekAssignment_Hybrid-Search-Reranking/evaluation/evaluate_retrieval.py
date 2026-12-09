
import re
import os
import pandas as pd

from retrieval.chunking import load_and_chunk_documents
from retrieval.hybrid_search import HybridSearch
from retrieval.reranker import CrossEncoderReranker

from evaluation.test_questions import TEST_QUESTIONS


FILE_PATH = "data/documents/sample_documents.txt"
RESULTS_DIR = "results"
CSV_PATH = os.path.join(RESULTS_DIR, "retrieval_comparison.csv")


def extract_code(document):
    """Extract policy code from a document."""

    match = re.search(
        r"##\s+([A-Z]+-\d+)(?::|\s)",
        document
    )

    return match.group(1) if match else None


def evaluate_hit_rate(results, expected_code, k=3):
    """Check whether the expected policy appears in top-k results."""

    top_results = results[:k]

    for result in top_results:
        code = extract_code(result["document"])

        if code == expected_code:
            return 1

    return 0


def main():

    print("\n========== RETRIEVAL EVALUATION ==========")

    # Load documents
    print("\nLoading documents...")

    chunks = load_and_chunk_documents(FILE_PATH)

    print("Total chunks:", len(chunks))
    print("Total questions:", len(TEST_QUESTIONS))

    # Initialize search systems
    print("\nInitializing retrieval systems...")

    hybrid = HybridSearch(chunks)

    bm25 = hybrid.bm25
    vector = hybrid.vector

    reranker = CrossEncoderReranker()

    methods = [
        "BM25",
        "Vector",
        "Hybrid",
        "Hybrid + Reranker"
    ]

    results_data = []

    print("\nStarting evaluation...\n")

    # Evaluate every question
    for index, item in enumerate(TEST_QUESTIONS, start=1):

        query = item["question"]
        expected = item["expected_code"]

        # 1. BM25 Search
        bm25_results = bm25.search(
            query,
            top_k=3
        )

        # 2. Vector Search
        vector_results = vector.search(
            query,
            top_k=3
        )

        # 3. Hybrid Search: retrieve top 20 candidates
        hybrid_results = hybrid.search(
            query,
            top_k=20
        )

        # 4. Cross-Encoder: rerank top 20 and keep top 5
        reranked_results = reranker.rerank(
            query,
            hybrid_results,
            top_k=5
        )

        # Calculate Hit Rate @3
        scores = {
            "BM25": evaluate_hit_rate(
                bm25_results, expected, k=3
            ),

            "Vector": evaluate_hit_rate(
                vector_results, expected, k=3
            ),

            "Hybrid": evaluate_hit_rate(
                hybrid_results, expected, k=3
            ),

            "Hybrid + Reranker": evaluate_hit_rate(
                reranked_results, expected, k=3
            )
        }

        # Store question-level results
        row = {
            "Question_No": index,
            "Question": query,
            "Expected_Code": expected,
            "BM25": scores["BM25"],
            "Vector": scores["Vector"],
            "Hybrid": scores["Hybrid"],
            "Hybrid + Reranker": scores["Hybrid + Reranker"]
        }

        results_data.append(row)

        # Display results
        print(f"Question {index}: {query}")
        print("Expected:", expected)

        for method in methods:
            status = "HIT" if scores[method] else "MISS"
            print(f"{method:22}: {status}")

        print("-" * 65)

    # Calculate final results
    print("\n========== FINAL RESULTS ==========")

    total = len(TEST_QUESTIONS)

    summary = []

    for method in methods:

        hit_count = sum(
            row[method] for row in results_data
        )

        hit_rate = (
            hit_count / total
        ) * 100 if total else 0

        summary.append({
            "Method": method,
            "Hits": hit_count,
            "Total_Questions": total,
            "Hit_Rate_Percentage": round(hit_rate, 2)
        })

        print(
            f"{method:22}: "
            f"{hit_count}/{total} "
            f"({hit_rate:.2f}%)"
        )

    # Save CSV files
    os.makedirs(RESULTS_DIR, exist_ok=True)

    question_df = pd.DataFrame(results_data)
    summary_df = pd.DataFrame(summary)

    question_csv = os.path.join(
        RESULTS_DIR,
        "question_level_results.csv"
    )

    summary_csv = os.path.join(
        RESULTS_DIR,
        "retrieval_comparison.csv"
    )

    question_df.to_csv(
        question_csv,
        index=False
    )

    summary_df.to_csv(
        summary_csv,
        index=False
    )

    print("\n========== CSV FILES SAVED ==========")
    print("Question results:", question_csv)
    print("Comparison summary:", summary_csv)

    print("\nEvaluation completed successfully!")


if __name__ == "__main__":
    main()
