
import json
from pathlib import Path

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall
)
from ragas.run_config import RunConfig

from rag_pipeline import run_rag
from ragas_config import judge_llm, judge_embeddings


# Project folder
BASE_DIR = Path(__file__).parent

# Golden dataset file
GOLDEN_FILE = BASE_DIR / "golden_30.jsonl"

# Results folder
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# First evaluate 5 questions
QUESTION_LIMIT = 30


# 1. Load golden dataset
def load_golden_dataset():

    records = []

    if not GOLDEN_FILE.exists():
        raise FileNotFoundError(
            f"Golden dataset not found: {GOLDEN_FILE}"
        )

    with open(GOLDEN_FILE, "r", encoding="utf-8") as file:

        for line in file:

            if line.strip():
                records.append(json.loads(line))

    return records


# 2. Run RAG pipeline for every question
def run_pipeline_for_dataset(dataset):

    results = []

    for index, item in enumerate(dataset, start=1):

        question = item["question"]
        source = item.get("source")

        print(f"\nProcessing question {index}/{len(dataset)}")
        print("Question:", question)

        rag_result = run_rag(
            question,
            source=source
        )

        answer = rag_result["answer"]
        contexts = rag_result["contexts"]

        results.append({
            "question": question,
            "answer": answer,
            "contexts": contexts,
            "ground_truth": item["ground_truth"]
        })

        print("Answer:", answer)
        print("Retrieved contexts:", len(contexts))

    return results


# 3. Save pipeline results
def save_pipeline_results(results):

    output_file = RESULTS_DIR / "pipeline_results.jsonl"

    with open(output_file, "w", encoding="utf-8") as file:

        for item in results:

            file.write(
                json.dumps(item, ensure_ascii=False) + "\n"
            )

    print("\nPipeline results saved:", output_file)


# 4. Run RAGAS evaluation
def run_ragas_evaluation(results):

    evaluation_dataset = Dataset.from_list(results)

    metrics = [
        faithfulness,
        answer_relevancy,
        context_precision,
        context_recall
    ]

    print("\nStarting RAGAS evaluation...")

    ragas_results = evaluate(
        dataset=evaluation_dataset,
        metrics=metrics,
        llm=judge_llm,
        embeddings=judge_embeddings,
        run_config=RunConfig(
            timeout=600,
            max_retries=2,
            max_workers=1
        )
    )

    return ragas_results


# 5. Display individual and average scores
def print_metrics(ragas_results):

    results_df = ragas_results.to_pandas()

    metric_columns = [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]

    available_columns = [
        column
        for column in metric_columns
        if column in results_df.columns
    ]

    print("\n========== INDIVIDUAL QUESTION SCORES ==========\n")

    print(
        results_df[available_columns].to_string(index=True)
    )

    print("\n========== AVERAGE METRICS ==========\n")

    averages = results_df[available_columns].mean()

    for metric, score in averages.items():

        print(f"{metric}: {score:.4f}")

    output_file = RESULTS_DIR / "ragas_evaluation_results.csv"

    results_df.to_csv(output_file, index=False)

    print("\nEvaluation results saved:", output_file)


# 6. Main program
if __name__ == "__main__":

    print("Loading golden dataset...")

    golden_dataset = load_golden_dataset()

    print("Total golden questions:", len(golden_dataset))

    selected_dataset = golden_dataset[:QUESTION_LIMIT]

    print(
        "\nQuestions selected for evaluation:",
        len(selected_dataset)
    )

    # Run RAG pipeline
    pipeline_results = run_pipeline_for_dataset(
        selected_dataset
    )

    # Save pipeline output
    save_pipeline_results(pipeline_results)

    # Run RAGAS metrics
    ragas_results = run_ragas_evaluation(
        pipeline_results
    )

    # Display scores
    print_metrics(ragas_results)

    print("\nRAGAS evaluation completed!")
