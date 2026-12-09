
import json
import time
from pathlib import Path

import pandas as pd
from openai import OpenAI

from ragas.llms import llm_factory
from ragas.embeddings.base import embedding_factory

from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecisionWithReference,
    ContextRecall,
)


# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
EXPERIMENTS_DIR = BASE_DIR / "experiments"
RESULTS_DIR = BASE_DIR / "results"

RESULTS_DIR.mkdir(exist_ok=True)


# --------------------------------------------------
# 2. CONNECT TO OLLAMA
# --------------------------------------------------

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)
llm = llm_factory("qwen2.5:1.5b", provider="openai", client=client)

# --------------------------------------------------
# 3. EVALUATION EMBEDDINGS
# --------------------------------------------------

embeddings = embedding_factory(
    provider="huggingface",
    model="sentence-transformers/all-MiniLM-L6-v2"
)


# --------------------------------------------------
# 4. INITIALIZE FOUR METRICS
# --------------------------------------------------

faithfulness = Faithfulness(llm=llm)

answer_relevancy = AnswerRelevancy(
    llm=llm,
    embeddings=embeddings,
    strictness=1
)

context_precision = ContextPrecisionWithReference(llm=llm)

context_recall = ContextRecall(llm=llm)


# --------------------------------------------------
# 5. EVALUATE ONE QUESTION
# --------------------------------------------------

def evaluate_question(item):

    question = item["question"]
    answer = item["answer"]
    contexts = item["contexts"]
    reference = item["ground_truth"]

    scores = {}

    scores["faithfulness"] = faithfulness.score(
        user_input=question,
        response=answer,
        retrieved_contexts=contexts
    ).value

    scores["answer_relevancy"] = answer_relevancy.score(
        user_input=question,
        response=answer
    ).value

    scores["context_precision"] = context_precision.score(
        user_input=question,
        reference=reference,
        retrieved_contexts=contexts
    ).value

    scores["context_recall"] = context_recall.score(
        user_input=question,
        retrieved_contexts=contexts,
        reference=reference
    ).value

    return scores


# --------------------------------------------------
# 6. EVALUATE ALL THREE VARIANTS
# --------------------------------------------------

all_results = []

for variant in ["A", "B", "C"]:

    print("\n" + "=" * 55)
    print("Evaluating Variant", variant)
    print("=" * 55)

    input_file = (
        EXPERIMENTS_DIR
        / f"variant_{variant}"
        / "pipeline_results.jsonl"
    )

    if not input_file.exists():
        raise FileNotFoundError(input_file)

    rows = []

    with open(input_file, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                rows.append(json.loads(line))

    print("Questions loaded:", len(rows))

    if len(rows) != 30:
        raise ValueError(
            f"Expected 30 questions for Variant {variant}, "
            f"but found {len(rows)}"
        )

    detail_file = (
        RESULTS_DIR / f"variant_{variant}_ragas_details.csv"
    )

    detail_rows = []

    evaluation_start = time.time()

    for index, item in enumerate(rows, start=1):

        print(
            f"\nVariant {variant}: "
            f"Question {index}/30"
        )

        question_start = time.time()

        scores = evaluate_question(item)

        result = {
            "variant": variant,
            "question": item["question"],
            "faithfulness": scores["faithfulness"],
            "answer_relevancy": scores["answer_relevancy"],
            "context_precision": scores["context_precision"],
            "context_recall": scores["context_recall"],
            "evaluation_time_seconds": round(
                time.time() - question_start, 2
            )
        }

        detail_rows.append(result)

        # Save after every question to protect completed scores.
        pd.DataFrame(detail_rows).to_csv(
            detail_file,
            index=False
        )

        print(
            "Faithfulness:",
            scores["faithfulness"]
        )
        print(
            "Answer Relevancy:",
            scores["answer_relevancy"]
        )
        print(
            "Context Precision:",
            scores["context_precision"]
        )
        print(
            "Context Recall:",
            scores["context_recall"]
        )

    evaluation_time = time.time() - evaluation_start

    # Calculate average scores
    df = pd.DataFrame(detail_rows)

    summary_file = (
        EXPERIMENTS_DIR
        / f"variant_{variant}"
        / "summary.json"
    )

    with open(summary_file, "r", encoding="utf-8") as file:
        pipeline_summary = json.load(file)

    result = {
        "variant": variant,
        "faithfulness": df["faithfulness"].mean(),
        "answer_relevancy": df["answer_relevancy"].mean(),
        "context_precision": df["context_precision"].mean(),
        "context_recall": df["context_recall"].mean(),
        "average_time_seconds":
            pipeline_summary["average_time_seconds"],
        "total_time_seconds":
            pipeline_summary["total_time_seconds"],
        "estimated_cost_usd":
            pipeline_summary["total_estimated_cost_usd"],
        "evaluation_time_seconds": round(evaluation_time, 2)
    }

    all_results.append(result)

    print("\nVariant", variant, "completed.")
    print("Evaluation time:", round(evaluation_time, 2), "seconds")
    print("Detailed results saved:", detail_file)


# --------------------------------------------------
# 7. FINAL COMPARISON
# --------------------------------------------------

comparison = pd.DataFrame(all_results)

comparison_file = RESULTS_DIR / "ragas_comparison.csv"

comparison.to_csv(comparison_file, index=False)

print("\n" + "=" * 65)
print("FINAL RAGAS COMPARISON")
print("=" * 65)

print(comparison.round(4).to_string(index=False))

print("\nComparison saved:", comparison_file)

print("\nALL THREE VARIANTS EVALUATED SUCCESSFULLY!")
