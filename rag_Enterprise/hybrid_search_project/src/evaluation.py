
import json
import os
import pandas as pd
import matplotlib.pyplot as plt

from src.bm25_search import bm25_search
from src.vector_search import vector_search
from src.hybrid_search import hybrid_search


# ==================================
# 1. PROJECT PATHS
# ==================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

QUESTION_PATH = os.path.join(
    BASE_DIR,
    "data",
    "questions.json"
)

RESULTS_DIR = os.path.join(
    BASE_DIR,
    "results"
)

# Create results folder if not available
os.makedirs(RESULTS_DIR, exist_ok=True)


# ==================================
# 2. LOAD QUESTIONS
# ==================================

with open(
    QUESTION_PATH,
    "r",
    encoding="utf-8"
) as file:

    questions = json.load(file)

print("Total Questions Loaded:", len(questions))


# ==================================
# 3. CALCULATE HIT RATE @3
# ==================================

def calculate_hit_rate(search_function, weight=None):

    hits = 0

    for item in questions:

        query = item["question"]

        correct_doc = item["relevant_doc_id"]

        # Run search
        if weight is not None:

            results = search_function(
                query,
                k=3,
                weight=weight
            )

        else:

            results = search_function(
                query,
                k=3
            )

        # Extract document IDs from hybrid results
        if results and isinstance(results[0], tuple):

            results = [
                doc_id
                for doc_id, score in results
            ]

        # Check whether relevant document is in top 3
        if correct_doc in results:

            hits += 1

    total = len(questions)

    hit_rate = hits / total if total > 0 else 0

    return hits, hit_rate


# ==================================
# 4. COMPARE SEARCH METHODS
# ==================================

def evaluate_search():

    print("\n========== SEARCH EVALUATION ==========")

    # BM25 evaluation
    bm25_hits, bm25_rate = calculate_hit_rate(
        bm25_search
    )

    # Vector evaluation
    vector_hits, vector_rate = calculate_hit_rate(
        vector_search
    )

    # Hybrid evaluation
    hybrid_hits, hybrid_rate = calculate_hit_rate(
        hybrid_search,
        weight=0.5
    )

    # Create comparison table
    comparison = pd.DataFrame({

        "Search Method": [
            "BM25",
            "Vector",
            "Hybrid"
        ],

        "Hits": [
            f"{bm25_hits}/{len(questions)}",
            f"{vector_hits}/{len(questions)}",
            f"{hybrid_hits}/{len(questions)}"
        ],

        "Hit Rate @3 (%)": [
            round(bm25_rate * 100, 2),
            round(vector_rate * 100, 2),
            round(hybrid_rate * 100, 2)
        ]

    })

    print("\n========== SEARCH COMPARISON ==========")

    print(comparison.to_string(index=False))

    # Save comparison CSV
    comparison_path = os.path.join(
        RESULTS_DIR,
        "comparison.csv"
    )

    comparison.to_csv(
        comparison_path,
        index=False
    )

    print("\nComparison saved:", comparison_path)

    # Generate comparison chart
    plt.figure(figsize=(8, 5))

    plt.bar(
        comparison["Search Method"],
        comparison["Hit Rate @3 (%)"]
    )

    plt.title("BM25 vs Vector vs Hybrid Search")

    plt.xlabel("Search Method")

    plt.ylabel("Hit Rate @3 (%)")

    plt.ylim(0, 100)

    plt.grid(axis="y")

    plt.savefig(
        os.path.join(
            RESULTS_DIR,
            "hit_rate_comparison.png"
        )
    )

    plt.close()

    return comparison


# ==================================
# 5. WEIGHT TUNING
# ==================================

def tune_weights():

    print("\n========== WEIGHT TUNING ==========")

    weights = [
        0.0,
        0.1,
        0.2,
        0.3,
        0.4,
        0.5,
        0.6,
        0.7,
        0.8,
        0.9,
        1.0
    ]

    results = []

    for weight in weights:

        # Evaluate current weight
        hits, rate = calculate_hit_rate(
            hybrid_search,
            weight=weight
        )

        vector_weight = round(1 - weight, 1)

        results.append({

            "BM25 Weight": weight,

            "Vector Weight": vector_weight,

            "Hits": f"{hits}/{len(questions)}",

            "Hit Rate": round(rate * 100, 2)

        })

        print(
            f"BM25 Weight: {weight:.1f} | "
            f"Vector Weight: {vector_weight:.1f} | "
            f"Hits: {hits}/{len(questions)} | "
            f"Hit Rate: {rate * 100:.2f}%"
        )

    # Convert results into DataFrame
    weight_df = pd.DataFrame(results)

    # Save weight comparison CSV
    output_path = os.path.join(
        RESULTS_DIR,
        "weight_comparison.csv"
    )

    weight_df.to_csv(
        output_path,
        index=False
    )

    print("\nWeight comparison saved:", output_path)

    # ==================================
    # 6. FIND BEST WEIGHT
    # ==================================

    best_index = weight_df["Hit Rate"].idxmax()

    best_result = weight_df.loc[best_index]

    print("\n========== BEST WEIGHT ==========")

    print("BM25 Weight:", best_result["BM25 Weight"])

    print("Vector Weight:", best_result["Vector Weight"])

    print("Hits:", best_result["Hits"])

    print("Hit Rate:", str(best_result["Hit Rate"]) + "%")

    # ==================================
    # 7. WEIGHT TUNING CHART
    # ==================================

    plt.figure(figsize=(9, 5))

    plt.plot(
        weight_df["BM25 Weight"],
        weight_df["Hit Rate"],
        marker="o"
    )

    plt.title("Hybrid Search Weight Tuning")

    plt.xlabel("BM25 Weight")

    plt.ylabel("Hit Rate @3 (%)")

    plt.xticks(weights)

    plt.ylim(0, 100)

    plt.grid(True)

    plt.savefig(
        os.path.join(
            RESULTS_DIR,
            "weight_tuning.png"
        )
    )

    plt.close()

    return best_result


# ==================================
# 8. RUN COMPLETE EVALUATION
# ==================================

if __name__ == "__main__":

    # Compare BM25, Vector and Hybrid
    evaluate_search()

    # Find the best weight
    tune_weights()

    print("\n===================================")

    print("ALL EVALUATIONS COMPLETED SUCCESSFULLY!")

    print("Check your results folder.")

    print("===================================")
