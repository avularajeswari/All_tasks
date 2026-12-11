# RAG Enterprise – Task 1: Experiment Log

## Project Overview

This folder contains the experiment log and supporting artifacts for the RAG Enterprise project.

The purpose is to document three RAG configuration variants, compare RAGAS evaluation metrics, record execution time and estimated cost, analyze a separate failure-fix experiment, and maintain reproducibility information.

## Folder Structure

```text
Task_1_Experiment_Log/
├── README.md
├── experiments.md
├── requirements-lock.txt
├── golden_30.jsonl
├── .gitignore
├── documents/
│   ├── attendance_policy.txt
│   ├── leave_policy.txt
│   └── salary_policy.txt
├── code/
│   ├── rag_pipeline.py
│   ├── evaluate_golden.py
│   └── create_comparison_chart.py
└── results/
    ├── ragas_comparison.csv
    ├── variant_A_ragas_details.csv
    ├── variant_B_ragas_details.csv
    ├── variant_C_ragas_details.csv
    ├── variant_A_summary.json
    ├── variant_B_summary.json
    ├── variant_C_summary.json
    ├── variant_A_timing.csv
    ├── variant_B_timing.csv
    ├── variant_C_timing.csv
    ├── variant_comparison.png
    ├── variant_A_results.csv
    ├── variant_B_results.csv
    ├── variant_C_results.csv
    └── failure_fix_results.csv
```

## Main Experiments

Three configuration variants were evaluated using the complete 30-question golden dataset.

| Experiment | Configuration | Questions | Status |
|---|---|---:|---|
| Variant A | 256-token chunks, vector retrieval | 30 | Completed |
| Variant B | 512-token chunks, hybrid retrieval | 30 | Completed |
| Variant C | 512-token chunks, hybrid retrieval, cross-encoder reranker | 30 | Completed |

## RAGAS Evaluation Results

| Metric | Variant A | Variant B | Variant C |
|---|---:|---:|---:|
| Faithfulness | 0.9667 | 0.9667 | 0.9333 |
| Answer Relevancy | 0.8097 | 0.8454 | 0.7729 |
| Context Precision | 0.9825 | 0.9592 | 0.9761 |
| Context Recall | 1.0000 | 1.0000 | 1.0000 |

## Execution Time and Estimated Cost

| Metric | Variant A | Variant B | Variant C |
|---|---:|---:|---:|
| Total time (seconds) | 628.02 | 887.29 | 1058.27 |
| Average time per question (seconds) | 20.93 | 29.58 | 35.28 |
| Estimated cost (USD) | $0.00 | $0.00 | $0.00 |

The cost estimate represents API/token cost. The experiments used local Ollama inference, so electricity and hardware costs are not included.

## Main Findings

- Variant A was the fastest and achieved the highest context precision.
- Variant B achieved the highest answer relevancy.
- Variant A and Variant B achieved the highest faithfulness score.
- All three variants achieved context recall of 1.0.
- Variant C was the slowest and did not outperform the other variants across the four evaluation metrics.

The preferred configuration depends on the application priority, such as speed, answer relevancy, or retrieval quality.

## Separate Failure-Fix Experiment

A separate failure-fix rerun was performed on 8 selected questions from Variant B.

The experiment tested retrieval and generation refinements. Context precision improved, while answer relevancy decreased. Therefore, the changes did not produce an overall improvement across all metrics.

This experiment is reported separately from the main 30-question comparison.

## Models and Technology

- LLM: `llama3.2:3b`
- Embedding model: `nomic-embed-text:latest`
- Reranker: `cross-encoder/ms-marco-MiniLM-L-6-v2`
- Inference: Local Ollama
- Vector database: Chroma
- Retrieval: Vector and hybrid retrieval
- Evaluation: RAGAS

## Reproducibility

Python version: 3.13.13

Captured package versions are available in `requirements-lock.txt`.

The golden dataset, policy documents, source code, timing files, detailed evaluation results, and comparison chart are included in this experiment log.

## Main Documentation

See `experiments.md` for detailed experiment configurations, results, decisions, failure analysis, learnings, and reproducibility notes.
