
import csv
import os

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_community.vectorstores import FAISS
from rank_bm25 import BM25Okapi


# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCUMENTS_DIR = os.path.join(BASE_DIR, "data", "documents")
DATASET_PATH = os.path.join(BASE_DIR, "data", "golden_dataset.csv")
RESULTS_DIR = os.path.join(BASE_DIR, "reports")


# Load policy documents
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


# Split documents into chunks
def split_documents(documents, chunk_size):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=50
    )

    return splitter.split_documents(documents)


# Build BM25 and vector retrieval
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


# Retrieve relevant contexts
def retrieve_context(question, chunks, bm25, vector_store, top_k=5):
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

    return combined[:top_k]


# Generate an answer using Ollama
def generate_answer(question, contexts):
    llm = ChatOllama(
        model="llama3.2:3b",
        temperature=0
    )

    context_text = "\n\n".join(
        document.page_content for document in contexts
    )

    prompt = f"""
Answer the question using only the context below.

If the answer is not available in the context,
say: "I cannot find this information in the provided documents."

Context:
{context_text}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)
    return response.content


# Run one configuration
def run_configuration(chunk_size, config_name):
    print(f"\nRunning {config_name} with chunk size {chunk_size}")

    documents = load_documents()
    chunks = split_documents(documents, chunk_size)

    bm25, vector_store = build_retrievers(chunks)

    with open(DATASET_PATH, "r", encoding="utf-8-sig") as file:
        questions = list(csv.DictReader(file))

    results = []

    for index, item in enumerate(questions, start=1):
        question = item["question"]

        contexts = retrieve_context(
            question, chunks, bm25, vector_store
        )

        answer = generate_answer(question, contexts)

        results.append({
            "question": question,
            "ground_truth": item["ground_truth"],
            "answer": answer,
            "contexts": [
                document.page_content for document in contexts
            ],
            "source_document": item["source_document"],
            "is_answerable": item["is_answerable"]
        })

        print(f"Completed question {index}/{len(questions)}")

    os.makedirs(RESULTS_DIR, exist_ok=True)

    output_path = os.path.join(
        RESULTS_DIR, f"{config_name}_responses.csv"
    )

    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "question",
                "ground_truth",
                "answer",
                "contexts",
                "source_document",
                "is_answerable"
            ]
        )

        writer.writeheader()

        for result in results:
            row = result.copy()
            row["contexts"] = " || ".join(row["contexts"])
            writer.writerow(row)

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    run_configuration(256, "config_a")
    run_configuration(512, "config_b")
