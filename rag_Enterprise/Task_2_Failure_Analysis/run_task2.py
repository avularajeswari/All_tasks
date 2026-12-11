
import sys
import json
import time
from pathlib import Path

import pandas as pd
from openai import OpenAI
from langchain_chroma import Chroma

from ragas.llms import llm_factory
from ragas.embeddings.base import embedding_factory
from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecisionWithReference,
    ContextRecall,
)

BASE_DIR = Path(__file__).resolve().parent
ORIGINAL_DIR = BASE_DIR.parent / "Run 3 Configuration Variants"

sys.path.insert(0, str(ORIGINAL_DIR))

import rag_pipeline as rp

from improvements.retrieval_fix import improve_retrieval
from improvements.generation_fix import improved_generate_answer

DATA_DIR = BASE_DIR / "data"
EVALUATION_DIR = BASE_DIR / "evaluation"

EVALUATION_DIR.mkdir(exist_ok=True)

SCORE_FILE = EVALUATION_DIR / "after_fix_scores.csv"
PIPELINE_FILE = EVALUATION_DIR / "task2_after_results.jsonl"

METRICS = [
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
]


def save_scores(rows):
    pd.DataFrame(rows).to_csv(SCORE_FILE, index=False)


def save_pipeline(rows):
    with open(PIPELINE_FILE, "w", encoding="utf-8") as f:
        for item in rows:
            f.write(json.dumps(item) + "\n")


def safe_score(name, metric, **kwargs):
    print(f"Evaluating {name}...", flush=True)
    start = time.perf_counter()

    try:
        result = metric.score(**kwargs)
        value = float(result.value)
        print(
            f"{name}: {value:.4f} "
            f"({time.perf_counter() - start:.1f} sec)",
            flush=True,
        )
        return value
    except Exception as error:
        print(f"{name} failed: {error}", flush=True)
        return None


print("Loading 8 selected questions...", flush=True)

worst_questions = pd.read_csv(DATA_DIR / "worst_8_questions.csv")

if len(worst_questions) != 8:
    raise ValueError("Expected exactly 8 questions.")

original_file = (
    ORIGINAL_DIR / "experiments" / "variant_B"
    / "pipeline_results.jsonl"
)

original_results = {}

with open(original_file, encoding="utf-8") as f:
    for line in f:
        if line.strip():
            item = json.loads(line)
            original_results[item["question"]] = item


# Load previously completed results, if any.
score_rows = []

if SCORE_FILE.exists() and SCORE_FILE.stat().st_size > 0:
    score_rows = pd.read_csv(SCORE_FILE).to_dict("records")

pipeline_rows = []

if PIPELINE_FILE.exists():
    with open(PIPELINE_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                pipeline_rows.append(json.loads(line))

completed = {
    row["question"]
    for row in score_rows
    if all(pd.notna(row.get(metric)) for metric in METRICS)
}

pipeline_by_question = {
    item["question"]: item for item in pipeline_rows
}

print("Already completed:", len(completed), "/ 8", flush=True)


# Load original documents and recreate chunks in memory.
print("Loading original documents...", flush=True)

documents = rp.load_documents()
chunks = rp.create_chunks(documents, rp.VARIANTS["B"])

# Reuse original Variant B database. Do not rebuild or delete it.
print("Opening original Variant B database...", flush=True)

original_db_path = (
    ORIGINAL_DIR / "experiments" / "variant_B" / "chroma_db"
)

embeddings_model = rp.OllamaEmbeddings(
    model=rp.EMBEDDING_MODEL
)

vector_db = Chroma(
    persist_directory=str(original_db_path),
    embedding_function=embeddings_model,
    collection_name="variant_B",
)

db_count = vector_db._collection.count()

print("Database chunks:", db_count, flush=True)
print("Expected chunks:", len(chunks), flush=True)

if db_count != len(chunks):
    raise ValueError(
        "Database and document chunks do not match. "
        "Stopping to protect the original database."
    )

print("Preparing BM25 retrieval...", flush=True)

bm25 = rp.create_bm25_retriever(chunks)

print("Loading answer generation model...", flush=True)

llm = rp.ChatOllama(model=rp.LLM_MODEL, temperature=0)

print("Preparing RAGAS evaluator...", flush=True)

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    timeout=90.0,
)

evaluation_llm = llm_factory(
    "qwen2.5:1.5b",
    provider="openai",
    client=client,
)

evaluation_embeddings = embedding_factory(
    provider="huggingface",
    model="sentence-transformers/all-MiniLM-L6-v2",
)

faithfulness = Faithfulness(llm=evaluation_llm)

answer_relevancy = AnswerRelevancy(
    llm=evaluation_llm,
    embeddings=evaluation_embeddings,
    strictness=1,
)

context_precision = ContextPrecisionWithReference(
    llm=evaluation_llm
)

context_recall = ContextRecall(llm=evaluation_llm)


# Evaluate only the selected 8 questions.
for index, row in worst_questions.iterrows():

    question = row["question"]

    if question in completed:
        print("Skipping completed question:", question, flush=True)
        continue

    print("\n" + "=" * 55, flush=True)
    print(f"QUESTION {index + 1}/8: {question}", flush=True)
    print("=" * 55, flush=True)

    original = original_results.get(question)

    if original is None:
        raise ValueError(f"Original result not found: {question}")

    ground_truth = original["ground_truth"]

    start = time.perf_counter()

    print("Retrieving relevant documents...", flush=True)

    retrieved_docs = improve_retrieval(
        question, chunks, vector_db, bm25
    )

    print("Generating answer...", flush=True)

    answer = improved_generate_answer(
        question, retrieved_docs, llm
    )

    response_time = time.perf_counter() - start

    contexts = [doc.page_content for doc in retrieved_docs]

    print("Answer:", answer, flush=True)
    print("Retrieved contexts:", len(contexts), flush=True)
    print("Generation time:", round(response_time, 2), "seconds", flush=True)

    pipeline_by_question[question] = {
        "question": question,
        "answer": answer,
        "contexts": contexts,
        "ground_truth": ground_truth,
        "response_time_seconds": round(response_time, 4),
        "estimated_cost_usd": 0.0,
        "variant": "B_task2_fixed",
    }

    save_pipeline(list(pipeline_by_question.values()))

    scores = {}

    scores["faithfulness"] = safe_score(
        "Faithfulness",
        faithfulness,
        user_input=question,
        response=answer,
        retrieved_contexts=contexts,
    )

    scores["answer_relevancy"] = safe_score(
        "Answer relevancy",
        answer_relevancy,
        user_input=question,
        response=answer,
    )

    scores["context_precision"] = safe_score(
        "Context precision",
        context_precision,
        user_input=question,
        reference=ground_truth,
        retrieved_contexts=contexts,
    )

    scores["context_recall"] = safe_score(
        "Context recall",
        context_recall,
        user_input=question,
        retrieved_contexts=contexts,
        reference=ground_truth,
    )

    result_row = {
        "variant": "B_task2_fixed",
        "question": question,
        **scores,
        "response_time_seconds": round(response_time, 4),
        "estimated_cost_usd": 0.0,
    }

    score_rows = [
        item for item in score_rows
        if item["question"] != question
    ]

    score_rows.append(result_row)

    save_scores(score_rows)

    print("Saved results for question", index + 1, flush=True)
    print("Scores:", scores, flush=True)


print("\nTASK 2 EVALUATION FINISHED", flush=True)
print("Questions with saved scores:", len(score_rows), "/ 8", flush=True)
print("After-fix CSV:", SCORE_FILE, flush=True)
print("Pipeline results:", PIPELINE_FILE, flush=True)

print("\nFINAL SCORE SUMMARY", flush=True)
print(pd.DataFrame(score_rows)[METRICS].mean(), flush=True)
