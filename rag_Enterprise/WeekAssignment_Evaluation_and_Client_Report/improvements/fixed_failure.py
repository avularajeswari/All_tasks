
import os
import csv

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCUMENTS_DIR = os.path.join(BASE_DIR, "data", "documents")
DATASET_PATH = os.path.join(BASE_DIR, "data", "golden_dataset.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "reports", "fixed_failure_results.csv")

# Cross-encoder model used to rerank retrieved chunks
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def load_documents():
    documents = []

    for filename in os.listdir(DOCUMENTS_DIR):
        if filename.endswith(".txt"):
            path = os.path.join(DOCUMENTS_DIR, filename)

            with open(path, "r", encoding="utf-8") as file:
                content = file.read()

            documents.append(
                Document(
                    page_content=content,
                    metadata={"source": filename}
                )
            )

    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=256,
        chunk_overlap=50
    )

    return splitter.split_documents(documents)


def build_retrievers(chunks):
    tokenized_chunks = [
        chunk.page_content.lower().split()
        for chunk in chunks
    ]

    bm25 = BM25Okapi(tokenized_chunks)

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    vector_store = FAISS.from_documents(
        chunks,
        embeddings
    )

    return bm25, vector_store


def retrieve_candidates(question, chunks, bm25, vector_store, top_k=5):
    tokens = question.lower().split()

    scores = bm25.get_scores(tokens)
    ranked_indices = scores.argsort()[::-1][:top_k]

    bm25_results = [
        chunks[index]
        for index in ranked_indices
        if scores[index] > 0
    ]

    vector_results = vector_store.similarity_search(
        question,
        k=top_k
    )

    combined = []
    seen = set()

    for document in bm25_results + vector_results:
        if document.page_content not in seen:
            combined.append(document)
            seen.add(document.page_content)

    return combined


def rerank_contexts(question, candidates, reranker, top_k=5):
    if not candidates:
        return []

    pairs = [
        [question, document.page_content]
        for document in candidates
    ]

    scores = reranker.predict(pairs)

    ranked = sorted(
        zip(scores, candidates),
        key=lambda item: item[0],
        reverse=True
    )

    return [
        document
        for score, document in ranked[:top_k]
    ]


def main():
    print("Loading policy documents...")

    documents = load_documents()
    chunks = split_documents(documents)

    print(f"Created {len(chunks)} document chunks.")

    print("Building BM25 and FAISS retrievers...")

    bm25, vector_store = build_retrievers(chunks)

    print("Loading cross-encoder reranker...")

    reranker = CrossEncoder(RERANKER_MODEL)

    with open(DATASET_PATH, "r", encoding="utf-8-sig") as file:
        questions = list(csv.DictReader(file))

    results = []

    print("\nStarting improved retrieval evaluation...")

    for index, item in enumerate(questions, start=1):
        question = item["question"]

        candidates = retrieve_candidates(
            question,
            chunks,
            bm25,
            vector_store
        )

        contexts = rerank_contexts(
            question,
            candidates,
            reranker
        )

        results.append({
            "question": question,
            "ground_truth": item["ground_truth"],
            "retrieved_contexts": " || ".join(
                document.page_content for document in contexts
            ),
            "source_documents": ", ".join(
                sorted({
                    document.metadata.get("source", "unknown")
                    for document in contexts
                })
            ),
            "is_answerable": item["is_answerable"]
        })

        print(f"Completed question {index}/{len(questions)}")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "question",
                "ground_truth",
                "retrieved_contexts",
                "source_documents",
                "is_answerable"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print("\nImproved retrieval completed successfully.")
    print(f"Results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
