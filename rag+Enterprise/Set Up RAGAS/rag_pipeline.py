
import fitz
import pandas as pd
import sqlite3
from pathlib import Path
from math import sqrt

from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.messages import SystemMessage, HumanMessage


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).parent

PDF_FILE = BASE_DIR / "data" / "documents" / "sample.pdf"
CSV_FILE = BASE_DIR / "data" / "csv_data" / "employees.csv"
DB_FILE = BASE_DIR / "data" / "sql_data" / "employees.db"


# ==========================================
# 2. CONFIGURE OLLAMA MODELS
# ==========================================

llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
    base_url="http://localhost:11434"
)

embeddings = OllamaEmbeddings(
    model="nomic-embed-text:latest",
    base_url="http://localhost:11434"
)


# ==========================================
# 3. LOAD PDF DOCUMENTS
# ==========================================

def load_pdf():

    documents = []

    if not PDF_FILE.exists():
        raise FileNotFoundError(f"PDF not found: {PDF_FILE}")

    with fitz.open(PDF_FILE) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text().strip()

            if text:

                documents.append({
                    "text": text,
                    "source": "PDF",
                    "page": page_number
                })

    return documents


# ==========================================
# 4. LOAD CSV DOCUMENTS
# ==========================================

def load_csv():

    documents = []

    if not CSV_FILE.exists():
        raise FileNotFoundError(f"CSV not found: {CSV_FILE}")

    df = pd.read_csv(CSV_FILE)

    for _, row in df.iterrows():

        documents.append({
            "text": row.to_dict().__str__(),
            "source": "CSV",
            "page": None
        })

    return documents


# ==========================================
# 5. LOAD SQL DATABASE
# ==========================================

def load_sql():

    documents = []

    if not DB_FILE.exists():
        raise FileNotFoundError(f"Database not found: {DB_FILE}")

    connection = sqlite3.connect(DB_FILE)

    try:

        cursor = connection.cursor()

        cursor.execute("SELECT * FROM employees")

        columns = [
            description[0]
            for description in cursor.description
        ]

        rows = cursor.fetchall()

        for row in rows:

            record = dict(zip(columns, row))

            documents.append({
                "text": str(record),
                "source": "SQL",
                "page": None
            })

    finally:

        connection.close()

    return documents


# ==========================================
# 6. LOAD ALL DOCUMENTS
# ==========================================

def load_all_documents():

    documents = []

    documents.extend(load_pdf())
    documents.extend(load_csv())
    documents.extend(load_sql())

    print("Documents loaded:", len(documents))

    return documents


# ==========================================
# 7. COSINE SIMILARITY
# ==========================================

def cosine_similarity(vector_a, vector_b):

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    norm_a = sqrt(sum(a * a for a in vector_a))
    norm_b = sqrt(sum(b * b for b in vector_b))

    if norm_a == 0 or norm_b == 0:
        return 0

    return dot_product / (norm_a * norm_b)


# ==========================================
# 8. RETRIEVE RELEVANT CONTEXTS
# ==========================================

def retrieve_contexts(question, documents, top_k=4):

    if not documents:
        return []

    texts = [
        document["text"]
        for document in documents
    ]

    question_vector = embeddings.embed_query(question)

    document_vectors = embeddings.embed_documents(texts)

    scored_documents = []

    for document, vector in zip(
        documents,
        document_vectors
    ):

        score = cosine_similarity(
            question_vector,
            vector
        )

        scored_documents.append(
            (score, document)
        )

    scored_documents.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        document["text"]
        for score, document in scored_documents[:top_k]
    ]


# ==========================================
# 9. FILTER DOCUMENTS BY SOURCE
# ==========================================

def filter_documents(documents, source):

    if not source:
        return documents

    source = source.lower()

    if "pdf" in source:
        required_source = "PDF"

    elif "csv" in source:
        required_source = "CSV"

    elif "sql" in source or ".db" in source:
        required_source = "SQL"

    else:
        return documents

    return [
        document
        for document in documents
        if document["source"] == required_source
    ]


# ==========================================
# 10. RUN RAG PIPELINE
# ==========================================

def run_rag(question, source=None):

    documents = load_all_documents()

    documents = filter_documents(
        documents,
        source
    )

    contexts = retrieve_contexts(
        question,
        documents,
        top_k=4
    )

    if not contexts:

        return {
            "answer": "I don't know",
            "contexts": []
        }

    context_text = "\n\n".join(contexts)

    messages = [

        SystemMessage(
            content=(
                "You are a helpful question-answering assistant. "
                "Answer using only the provided context. "
                "Give a complete and accurate answer. "
                "Do not add unsupported information. "
                "If the answer is not available in the context, "
                "respond exactly: I don't know"
            )
        ),

        HumanMessage(
            content=(
                f"Context:\n{context_text}\n\n"
                f"Question: {question}"
            )
        )

    ]

    response = llm.invoke(messages)

    answer = response.content.strip()

    return {
        "answer": answer,
        "contexts": contexts
    }


# ==========================================
# 11. TEST THE RAG PIPELINE
# ==========================================

if __name__ == "__main__":

    question = "What is RAG?"

    result = run_rag(
        question,
        source="sample.pdf"
    )

    print("\nQuestion:", question)

    print("\nAnswer:")
    print(result["answer"])

    print("\nRetrieved Contexts:")

    for index, context in enumerate(
        result["contexts"],
        start=1
    ):

        print(f"\nContext {index}:")
        print(context)
