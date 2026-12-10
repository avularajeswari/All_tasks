
import os
import asyncio
import pandas as pd

from openai import AsyncOpenAI
from instructor import Mode

from ragas.llms import llm_factory
from ragas.embeddings.base import embedding_factory

from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)


# ==========================================
# PROJECT SETTINGS
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_DIR = os.path.join(BASE_DIR, "reports")

os.makedirs(REPORT_DIR, exist_ok=True)

MODEL_NAME = "qwen2.5:1.5b"

# Test only 2 questions per configuration first.
# Change to 15 after successful testing.
TEST_QUESTIONS = 15

METRIC_TIMEOUT = 180


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def clean_text(value):
    """Convert CSV values safely into text."""
    if pd.isna(value):
        return ""
    return str(value).strip()


def parse_answerable(value):
    """Read answerability values from CSV."""
    return str(value).strip().lower() in [
        "true", "1", "yes"
    ]


# ==========================================
# MAIN EVALUATION
# ==========================================

async def main():

    print("Connecting to Ollama...", flush=True)

    ollama_client = AsyncOpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        timeout=240,
    )

    try:

        evaluator_llm = llm_factory(
            model=MODEL_NAME,
            provider="openai",
            client=ollama_client,
            mode=Mode.MD_JSON,
        )

        evaluator_embeddings = embedding_factory(
            provider="openai",
            model="nomic-embed-text",
            client=ollama_client,
            interface="modern",
        )

        print("Ollama connection successful.", flush=True)

        # ======================================
        # INITIALIZE FOUR RAGAS METRICS
        # ======================================

        faithfulness = Faithfulness(
            llm=evaluator_llm
        )

        answer_relevancy = AnswerRelevancy(
            llm=evaluator_llm,
            embeddings=evaluator_embeddings,
            strictness=1,
        )

        context_precision = ContextPrecision(
            llm=evaluator_llm
        )

        context_recall = ContextRecall(
            llm=evaluator_llm
        )

        # ======================================
        # SHORTEN FAITHFULNESS PROMPTS
        # ======================================

        faithfulness.statement_generator_prompt.examples = []

        faithfulness.statement_generator_prompt.instruction = (
            "Split the answer into short, self-contained factual "
            "statements. Replace pronouns with the entities they "
            "refer to. Return one statement for each fact."
        )

        faithfulness.nli_statement_prompt.examples = []

        faithfulness.nli_statement_prompt.instruction = (
            "For each statement, decide whether it is directly "
            "supported by the context. Return verdict 1 if "
            "supported, otherwise 0. Give a brief reason."
        )

        # ======================================
        # SHORTEN CONTEXT RECALL PROMPT
        # ======================================

        context_recall.prompt.examples = []

        context_recall.prompt.instruction = (
            "For each statement in the reference answer, check "
            "whether the retrieved context supports it. Set "
            "attributed to 1 if supported, otherwise 0. "
            "Return one classification per statement with a "
            "short reason."
        )

        print("All four RAGAS metrics initialized.", flush=True)
        print("Short evaluation prompts configured.", flush=True)

        # ======================================
        # INPUT FILES
        # ======================================

        input_files = {
            "config_a": os.path.join(
                REPORT_DIR,
                "config_a_responses.csv",
            ),
            "config_b": os.path.join(
                REPORT_DIR,
                "config_b_responses.csv",
            ),
        }

        all_results = []

        output_path = os.path.join(
            REPORT_DIR,
            "ragas_test_results.csv",
        )

        # ======================================
        # METRIC CALCULATION
        # ======================================

        async def calculate(metric_name, metric, **kwargs):

            try:

                print(
                    f"    Running {metric_name}...",
                    flush=True,
                )

                result = await asyncio.wait_for(
                    metric.ascore(**kwargs),
                    timeout=METRIC_TIMEOUT,
                )

                score = float(result.value)

                if pd.isna(score):
                    print(
                        f"    {metric_name}: No valid score",
                        flush=True,
                    )
                    return None, "Metric returned NaN"

                print(
                    f"    {metric_name} score: {score:.4f}",
                    flush=True,
                )

                return score, None

            except asyncio.TimeoutError:

                error = (
                    f"{metric_name} timed out after "
                    f"{METRIC_TIMEOUT} seconds"
                )

                print("    WARNING:", error, flush=True)

                return None, error

            except Exception as exc:

                error = f"{metric_name}: {repr(exc)}"

                print("    ERROR:", error, flush=True)

                return None, error

        # ======================================
        # PROCESS CONFIGURATIONS
        # ======================================

        for config, file_path in input_files.items():

            print("\n" + "=" * 50)
            print("Starting", config)
            print("=" * 50, flush=True)

            if not os.path.exists(file_path):

                print("Missing file:", file_path)
                continue

            df = pd.read_csv(file_path)

            required_columns = [
                "question",
                "ground_truth",
                "answer",
                "contexts",
                "is_answerable",
            ]

            missing = [
                col for col in required_columns
                if col not in df.columns
            ]

            if missing:

                print("Missing columns:", missing)
                continue

            df = df.head(TEST_QUESTIONS)

            for index, row in df.iterrows():

                question = clean_text(row["question"])
                answer = clean_text(row["answer"])
                reference = clean_text(row["ground_truth"])

                raw_contexts = clean_text(row["contexts"])

                contexts = [
                    item.strip()
                    for item in raw_contexts.split("||")
                    if item.strip()
                ]

                is_answerable = parse_answerable(
                    row["is_answerable"]
                )

                print(
                    f"\n{config}: Question {index + 1}",
                    flush=True,
                )

                result_row = {
                    "config": config,
                    "question": question,
                    "answer": answer,
                    "is_answerable": is_answerable,
                    "faithfulness": None,
                    "answer_relevancy": None,
                    "context_precision": None,
                    "context_recall": None,
                    "errors": "",
                }

                errors = []

                # ==================================
                # 1. FAITHFULNESS
                # ==================================

                if contexts and answer:

                    score, error = await calculate(
                        "Faithfulness",
                        faithfulness,
                        user_input=question,
                        response=answer,
                        retrieved_contexts=contexts,
                    )

                    result_row["faithfulness"] = score

                    if error:
                        errors.append(error)

                else:

                    errors.append(
                        "Faithfulness skipped: missing answer or contexts"
                    )

                # ==================================
                # 2. ANSWER RELEVANCY
                # ==================================

                if answer:

                    score, error = await calculate(
                        "Answer Relevancy",
                        answer_relevancy,
                        user_input=question,
                        response=answer,
                    )

                    result_row["answer_relevancy"] = score

                    if error:
                        errors.append(error)

                # ==================================
                # 3. CONTEXT PRECISION
                # 4. CONTEXT RECALL
                # ==================================

                if is_answerable and reference and contexts:

                    score, error = await calculate(
                        "Context Precision",
                        context_precision,
                        user_input=question,
                        reference=reference,
                        retrieved_contexts=contexts,
                    )

                    result_row["context_precision"] = score

                    if error:
                        errors.append(error)

                    score, error = await calculate(
                        "Context Recall",
                        context_recall,
                        user_input=question,
                        retrieved_contexts=contexts,
                        reference=reference,
                    )

                    result_row["context_recall"] = score

                    if error:
                        errors.append(error)

                else:

                    print(
                        "    Skipping context metrics: "
                        "unanswerable question or missing context.",
                        flush=True,
                    )

                result_row["errors"] = " | ".join(errors)

                all_results.append(result_row)

                # Save after every question.
                pd.DataFrame(all_results).to_csv(
                    output_path,
                    index=False,
                )

        # ======================================
        # FINAL SUMMARY
        # ======================================

        if not all_results:

            print("No evaluation results were generated.")
            return

        results_df = pd.DataFrame(all_results)

        print("\n" + "=" * 50)
        print("RAGAS TEST SUMMARY")
        print("=" * 50)

        metrics = [
            "faithfulness",
            "answer_relevancy",
            "context_precision",
            "context_recall",
        ]

        for config, group in results_df.groupby("config"):

            print("\nConfiguration:", config)

            for metric in metrics:

                average = group[metric].mean()

                if pd.isna(average):

                    print(f"{metric}: No valid scores")

                else:

                    print(f"{metric}: {average:.4f}")

                valid_count = group[metric].count()

                print(
                    f"    Valid results: "
                    f"{valid_count}/{len(group)}"
                )

        print(
            "\nTest results saved:",
            output_path,
        )

    finally:

        await ollama_client.close()


if __name__ == "__main__":

    asyncio.run(main())
