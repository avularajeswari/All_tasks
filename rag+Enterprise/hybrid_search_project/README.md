
# Hybrid Search Project Using Rank Fusion

## 1. Project Overview

This project implements a Hybrid Search system that combines:

- BM25 Keyword Search
- Vector Semantic Search
- Reciprocal Rank Fusion (RRF)

The goal is to improve document retrieval by combining keyword matching and semantic similarity.

## 2. Technologies Used

- Python
- BM25 (rank-bm25)
- Sentence Transformers
- Scikit-learn
- NumPy
- Pandas
- Matplotlib

## 3. Project Structure

```text
hybrid_search_project/
│
├── data/
│   ├── documents.txt
│   └── questions.json
│
├── src/
│   ├── __init__.py
│   ├── bm25_search.py
│   ├── vector_search.py
│   ├── hybrid_search.py
│   └── evaluation.py
│
├── results/
│
├── main.py
├── requirements.txt
└── README.md
```

## 4. Search Methods

### BM25 Keyword Search

BM25 is a keyword-based search algorithm.

It finds documents based on matching words between the query and documents.

### Vector Semantic Search

Vector search converts documents and queries into numerical embeddings using the Sentence Transformer model.

It uses cosine similarity to find semantically similar documents.

Model used:

`all-MiniLM-L6-v2`

### Hybrid Search

Hybrid search combines BM25 and vector search using Reciprocal Rank Fusion.

RRF formula:

Score(d) = w / (60 + Rank_BM25) + (1-w) / (60 + Rank_Vector)

Where:

- w = BM25 weight
- 1-w = Vector weight
- 60 = RRF constant

## 5. Evaluation

The system is evaluated using Hit Rate.

Hit Rate = Relevant queries retrieved / Total queries

The evaluation compares:

- BM25 Search
- Vector Search
- Hybrid Search

Weight tuning tests values from 0.0 to 1.0.

## 6. Installation

Install the required libraries:

```bash
pip install -r requirements.txt
```

## 7. Run the Project

Run the main search program:

```bash
python main.py
```

Run evaluation and weight tuning:

```bash
python -m src.evaluation
```

## 8. Results

The system successfully tested five sample questions using BM25, Vector Search, and Hybrid Search.

Hybrid search returned the correct document at rank 1 for all five test questions.

Evaluation charts and CSV files are saved in the results folder.

## 9. Conclusion

This project demonstrates how keyword search and semantic search can be combined to improve document retrieval.

Hybrid Search using Reciprocal Rank Fusion provides a flexible way to combine results from multiple retrieval methods.
