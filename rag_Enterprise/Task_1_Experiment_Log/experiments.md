# RAG Experiment Log

**Project:** RAG Enterprise  
**Task:** Task 1 – Experiment Log  
**Log prepared:** 2026-12-11  
**Purpose:** Record configuration experiments, measured RAGAS results, decisions, learnings, timing, estimated cost, and reproducibility details.

> **Evidence note:** The main experiment includes three completed variants, each evaluated on all 30 golden questions. The separate failure-fix experiment used 8 selected questions and is reported independently.

---

## 1. Experiment Register

| ID | Configuration | Evaluation Scope | Status |
|---|---|---|---|
| EXP-01 / Variant A | 256-token chunks, 40-token overlap, vector retrieval, no reranker | 30 questions | Completed |
| EXP-02 / Variant B | 512-token chunks, 80-token overlap, hybrid retrieval, no reranker | 30 questions | Completed |
| EXP-03 / Variant C | 512-token chunks, 80-token overlap, hybrid retrieval, cross-encoder reranker | 30 questions | Completed |
| EXP-04 / Failure-Fix Rerun | Variant B subset, retrieval and generation refinements | 8 selected questions | Completed |

The main experiment used the same 30-question golden dataset for all three variants.

---

## 2. RAGAS Metric Definitions

- **Faithfulness:** Measures whether generated answers are supported by retrieved context.
- **Answer Relevancy:** Measures how appropriately the answer addresses the user's question.
- **Context Precision:** Measures the relevance of retrieved context.
- **Context Recall:** Measures whether the retrieved context contains the information needed to answer the question.

All four metrics use a scale from 0 to 1. Higher scores generally indicate better performance.

---

## 3. Main Experiment Configurations

| Setting | Variant A | Variant B | Variant C |
|---|---|---|---|
| Chunk size | 256 | 512 | 512 |
| Chunk overlap | 40 | 80 | 80 |
| Retrieval | Vector | Hybrid | Hybrid |
| Reranker | No | No | Yes |
| Golden questions | 30 | 30 | 30 |

### Verified model and technology configuration

| Component | Configuration |
|---|---|
| Answer-generation LLM | `llama3.2:3b` |
| Embedding model | `nomic-embed-text:latest` |
| Reranker | `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| Inference | Local Ollama |
| Vector database | Chroma |
| Hybrid retrieval | BM25 + vector retrieval |
| Top-k | 5 |
| Hybrid candidate count | 12 |

The reranker is enabled for Variant C. Model and retrieval settings should be checked against the saved source code if the pipeline is modified.

The exact RAGAS evaluator model configuration is not independently recorded in this log.

---

## 4. Main Experiment RAGAS Results

All three variants were evaluated on 30 golden questions.

| Metric | Variant A | Variant B | Variant C |
|---|---:|---:|---:|
| Faithfulness | 0.9667 | 0.9667 | 0.9333 |
| Answer Relevancy | 0.8097 | 0.8454 | 0.7729 |
| Context Precision | 0.9825 | 0.9592 | 0.9761 |
| Context Recall | 1.0000 | 1.0000 | 1.0000 |

### Interpretation

- Variant A achieved the highest context precision and tied for the highest faithfulness.
- Variant B achieved the highest answer relevancy and tied for the highest faithfulness.
- Variant C achieved context recall of 1.0 but did not outperform A or B on the other metrics.
- All three variants achieved context recall of 1.0.

No single configuration is best for every metric. The choice depends on whether speed, answer relevancy, or retrieval quality is the priority.

---

## 5. Execution Time and Estimated Cost

| Metric | Variant A | Variant B | Variant C |
|---|---:|---:|---:|
| Questions evaluated | 30 | 30 | 30 |
| Total execution time (seconds) | 628.0237 | 887.2923 | 1058.2713 |
| Average time per question (seconds) | 20.9341 | 29.5764 | 35.2757 |
| Estimated cost (USD) | 0.00 | 0.00 | 0.00 |

### Timing observations

- Variant A was the fastest.
- Variant B took longer than Variant A.
- Variant C was the slowest of the three variants.

The estimated cost is $0.00 in API/token charges because the answer-generation inference used local Ollama. This does not include electricity, hardware, or other operating costs.

---

## 6. Separate Failure-Fix Experiment

**Experiment ID:** EXP-04  
**Date:** 2026-12-11  
**Baseline:** Variant B  
**Evaluation scope:** 8 selected low-scoring questions

### Changes tested

- Vector and keyword/BM25 candidate retrieval.
- Reciprocal-rank fusion (RRF).
- Top 3 retrieved chunks.
- Stricter context-grounded generation prompt.

Retrieval and generation changes were applied together.

### Before-and-after results

| Metric | Before Fix | After Fix | Difference |
|---|---:|---:|---:|
| Faithfulness | 0.8750 | 0.8750 | 0.0000 |
| Answer Relevancy | 0.6741 | 0.5974 | -0.0767 |
| Context Precision | 0.8927 | 0.9375 | +0.0448 |
| Context Recall | 1.0000 | 1.0000 | 0.0000 |

### Decision

Context precision improved, but answer relevancy decreased. Faithfulness and context recall remained unchanged.

The combined changes should not be reported as an overall quality improvement. Separate ablation experiments are needed to identify which change caused each effect.

Timing was not compared because the baseline and rerun timing fields were not equivalent.

### Learning

Improved context precision does not necessarily produce more relevant answers. Retrieval quality and answer quality should be evaluated separately.

---

## 7. Reproducibility Details

### Python environment

| Component | Details |
|---|---|
| Python | 3.13.13 |
| Operating system | Windows |
| Dependency lockfile | `requirements-lock.txt` |
| Virtual environment | `.venv` |

The lockfile contains captured package versions. The exact environment used for the experiment should be confirmed before treating the lockfile as a fully verified historical environment snapshot.

### Important libraries

The captured dependency information includes:

- ragas
- langchain
- langchain-community
- langchain-core
- langchain-openai
- chromadb
- openai
- langchain-chroma
- sentence-transformers
- transformers
- torch
- rank-bm25
- numpy
- pandas
- scikit-learn

See `requirements-lock.txt` for the captured package versions and complete dependency list.

### Reproduction inputs

The experiment folder includes:

- `golden_30.jsonl` – golden question dataset.
- `documents/` – source policy documents.
- `code/rag_pipeline.py` – RAG pipeline.
- `code/evaluate_golden.py` – evaluation script.
- `code/create_comparison_chart.py` – comparison chart script.
- `results/` – aggregate metrics, question-level results, timing data, summaries, and chart.

Do not include API keys or `.env` files in the repository.

---

## 8. Evidence Files

| Evidence | File |
|---|---|
| Main aggregate comparison | `results/ragas_comparison.csv` |
| Variant A detailed evaluation | `results/variant_A_ragas_details.csv` |
| Variant B detailed evaluation | `results/variant_B_ragas_details.csv` |
| Variant C detailed evaluation | `results/variant_C_ragas_details.csv` |
| Variant A summary | `results/variant_A_summary.json` |
| Variant B summary | `results/variant_B_summary.json` |
| Variant C summary | `results/variant_C_summary.json` |
| Variant A timing | `results/variant_A_timing.csv` |
| Variant B timing | `results/variant_B_timing.csv` |
| Variant C timing | `results/variant_C_timing.csv` |
| Comparison chart | `results/variant_comparison.png` |
| Failure-fix results | `results/failure_fix_results.csv` |
| Python dependencies | `requirements-lock.txt` |

Each variant's detailed RAGAS CSV contains 30 question-level records. The main experiment therefore contains 90 question-level evaluations across the three variants.

The failure-fix experiment is separate and contains 8 selected questions.

---

## 9. Overall Conclusion

The three main RAG configurations were evaluated using the same 30-question golden dataset.

Variant A was fastest and achieved the highest context precision. Variant B achieved the highest answer relevancy. Variant C added a cross-encoder reranker but did not outperform A or B on the four reported RAGAS metrics and had the longest execution time.

All three variants achieved context recall of 1.0.

The separate failure-fix experiment improved context precision but reduced answer relevancy. Further isolated tests are needed before adopting those changes.

The experiment log includes the dataset, source documents, code, evaluation results, timing records, comparison chart, and captured dependency list to support reproducibility.

---

## 10. Git Commit

After checking the files, use the following commands from the parent Git repository:

```powershell
git status
git add .
git status
git commit -m "Complete RAG experiment log with three variants"
git push origin main
```

Before committing, verify that no `.env` files, API keys, passwords, or other secrets are staged.

**Submission:** `Task_1_Experiment_Log/`

**Main documentation:** `README.md` and `experiments.md`

**Supporting evidence:** `code/`, `documents/`, `golden_30.jsonl`, `results/`, and `requirements-lock.txt`.