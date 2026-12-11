
import json
import re
import time
import shutil
import argparse
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup
from docx import Document as WordDocument
from pypdf import PdfReader

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama, OllamaEmbeddings

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

# =====================================================
# 1. PROJECT PATHS AND MODEL SETTINGS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

DOCUMENTS_DIR = BASE_DIR / "documents"
GOLDEN_FILE = BASE_DIR / "golden_30.jsonl"
EXPERIMENTS_DIR = BASE_DIR / "experiments"

LLM_MODEL = "llama3.2:3b"
EMBEDDING_MODEL = "nomic-embed-text:latest"

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

TOP_K = 5
HYBRID_CANDIDATES = 12

# Local Ollama inference: no per-token API charge.
# Electricity and hardware costs are not included.
COST_PER_QUESTION_USD = 0.0

# =====================================================
# 2. THREE CONFIGURATION VARIANTS
# =====================================================

VARIANTS = {
    "A": {
        "chunk_size": 256,
        "chunk_overlap": 40,
        "retrieval": "vector",
        "reranker": False
    },

    "B": {
        "chunk_size": 512,
        "chunk_overlap": 80,
        "retrieval": "hybrid",
        "reranker": False
    },

    "C": {
        "chunk_size": 512,
        "chunk_overlap": 80,
        "retrieval": "hybrid",
        "reranker": True
    }
}

# =====================================================
# 3. LOAD DOCUMENTS
# =====================================================

def load_documents():

    if not DOCUMENTS_DIR.exists():
        raise FileNotFoundError(
            f"Create documents folder: {DOCUMENTS_DIR}"
        )

    documents = []

    for path in DOCUMENTS_DIR.rglob("*"):

        if not path.is_file():
            continue

        extension = path.suffix.lower()

        try:

            if extension == ".pdf":

                reader = PdfReader(str(path))

                for page_no, page in enumerate(reader.pages, 1):

                    text = page.extract_text() or ""

                    if text.strip():
                        documents.append(
                            Document(
                                page_content=text,
                                metadata={
                                    "source": str(path),
                                    "page": page_no
                                }
                            )
                        )

            elif extension in [".txt", ".md"]:

                text = path.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )

                if text.strip():
                    documents.append(
                        Document(
                            page_content=text,
                            metadata={"source": str(path)}
                        )
                    )

            elif extension == ".docx":

                doc = WordDocument(str(path))

                text = "\n".join(
                    p.text for p in doc.paragraphs
                )

                if text.strip():
                    documents.append(
                        Document(
                            page_content=text,
                            metadata={"source": str(path)}
                        )
                    )

            elif extension == ".xlsx":

                sheets = pd.read_excel(
                    path,
                    sheet_name=None
                )

                for sheet_name, dataframe in sheets.items():

                    text = dataframe.to_string(index=False)

                    if text.strip():
                        documents.append(
                            Document(
                                page_content=text,
                                metadata={
                                    "source": str(path),
                                    "sheet": str(sheet_name)
                                }
                            )
                        )

            elif extension in [".html", ".htm"]:

                html = path.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )

                soup = BeautifulSoup(
                    html,
                    "html.parser"
                )

                text = soup.get_text(
                    separator=" ",
                    strip=True
                )

                if text.strip():
                    documents.append(
                        Document(
                            page_content=text,
                            metadata={"source": str(path)}
                        )
                    )

        except Exception as error:
            print(f"Error loading {path.name}: {error}")

    if not documents:
        raise ValueError(
            "No readable documents found in documents folder."
        )

    print(f"Loaded {len(documents)} document sections.")

    return documents

# =====================================================
# 4. CREATE CHUNKS
# =====================================================

def create_chunks(documents, config):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"],
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = index

    print(
        f"Chunk size: {config['chunk_size']} | "
        f"Total chunks: {len(chunks)}"
    )

    return chunks

# =====================================================
# 5. CREATE VECTOR DATABASE
# =====================================================

def create_vector_database(chunks, variant):

    db_path = (
        EXPERIMENTS_DIR
        / f"variant_{variant}"
        / "chroma_db"
    )

    # Each variant gets its own clean database.
    if db_path.exists():
        shutil.rmtree(db_path)

    db_path.mkdir(parents=True, exist_ok=True)

    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL
    )

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(db_path),
        collection_name=f"variant_{variant}"
    )

    print(f"Vector database created for Variant {variant}.")

    return vector_db

# =====================================================
# 6. PREPARE BM25 KEYWORD RETRIEVER
# =====================================================

def create_bm25_retriever(chunks):

    tokenized_chunks = [
        re.findall(
            r"\w+",
            chunk.page_content.lower()
        )
        for chunk in chunks
    ]

    return BM25Okapi(tokenized_chunks)

# =====================================================
# 7. VECTOR RETRIEVAL
# =====================================================

def vector_retrieval(question, vector_db):

    return vector_db.similarity_search(
        question,
        k=TOP_K
    )

# =====================================================
# 8. HYBRID RETRIEVAL
# =====================================================

def hybrid_retrieval(
    question,
    chunks,
    vector_db,
    bm25,
    result_count
):

    # Retrieve vector candidates.
    vector_results = vector_db.similarity_search(
        question,
        k=HYBRID_CANDIDATES
    )

    # Retrieve keyword candidates.
    query_tokens = re.findall(
        r"\w+",
        question.lower()
    )

    keyword_scores = bm25.get_scores(query_tokens)

    keyword_indices = sorted(
        range(len(keyword_scores)),
        key=lambda i: keyword_scores[i],
        reverse=True
    )[:HYBRID_CANDIDATES]

    keyword_results = [
        chunks[index]
        for index in keyword_indices
    ]

    # Reciprocal Rank Fusion.
    rrf_scores = {}
    documents_by_id = {}

    rankings = [
        vector_results,
        keyword_results
    ]

    for ranking in rankings:

        for rank, document in enumerate(
            ranking,
            start=1
        ):

            doc_id = document.metadata["chunk_id"]

            rrf_scores[doc_id] = (
                rrf_scores.get(doc_id, 0)
                + 1.0 / (60 + rank)
            )

            documents_by_id[doc_id] = document

    ranked_ids = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    return [
        documents_by_id[doc_id]
        for doc_id in ranked_ids[:result_count]
    ]

# =====================================================
# 9. RERANKING
# =====================================================

def rerank_documents(
    question,
    documents,
    reranker
):

    if not documents:
        return []

    pairs = [
        [question, document.page_content]
        for document in documents
    ]

    scores = reranker.predict(
        pairs,
        show_progress_bar=False
    )

    ranked_results = sorted(
        zip(documents, scores),
        key=lambda item: float(item[1]),
        reverse=True
    )

    return [
        document
        for document, score in ranked_results[:TOP_K]
    ]

# =====================================================
# 10. GENERATE ANSWER
# =====================================================

def generate_answer(question, contexts, llm):

    context_text = "\n\n".join(
        document.page_content
        for document in contexts
    )

    prompt = ChatPromptTemplate.from_template(
        """
        You are an enterprise document question-answering assistant.

        Answer the question using only the provided context.

        Do not make up information.

        If the answer is not present in the context,
        say that the information is not available.

        Context:
        {context}

        Question:
        {question}

        Answer:
        """
    )

    chain = prompt | llm

    response = chain.invoke({
        "context": context_text,
        "question": question
    })

    return response.content

# =====================================================
# 11. LOAD GOLDEN DATASET
# =====================================================

def load_golden_questions():

    if not GOLDEN_FILE.exists():
        raise FileNotFoundError(
            f"Golden dataset not found: {GOLDEN_FILE}"
        )

    questions = []

    with open(
        GOLDEN_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if line.strip():
                item = json.loads(line)

                if not isinstance(item, dict):
                    raise ValueError(
                        "Each golden dataset line must be a JSON object."
                    )

                questions.append(item)

    if len(questions) != 30:
        raise ValueError(
            f"Expected 30 questions, found {len(questions)}."
        )

    return questions

def extract_question(item):

    for key in [
        "question",
        "user_input",
        "query"
    ]:

        if item.get(key):
            return item[key]

    raise ValueError(
        f"No question field found. Available keys: {list(item.keys())}"
    )

def extract_ground_truth(item):

    for key in [
        "ground_truth",
        "reference",
        "expected_answer"
    ]:

        if item.get(key) is not None:
            return item[key]

    return ""

# =====================================================
# 12. RUN ONE CONFIGURATION
# =====================================================

def run_variant(variant):

    config = VARIANTS[variant]

    print("\n" + "=" * 60)
    print(f"RUNNING VARIANT {variant}")
    print("=" * 60)

    variant_dir = (
        EXPERIMENTS_DIR / f"variant_{variant}"
    )

    variant_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load same source documents.
    documents = load_documents()

    # Create chunks based on variant.
    chunks = create_chunks(
        documents,
        config
    )

    # Build independent vector database.
    vector_db = create_vector_database(
        chunks,
        variant
    )

    # Build BM25 once for hybrid variants.
    bm25 = None

    if config["retrieval"] == "hybrid":
        bm25 = create_bm25_retriever(chunks)

    # Initialize LLM.
    llm = ChatOllama(
        model=LLM_MODEL,
        temperature=0
    )

    # Load reranker only for Variant C.
    reranker = None

    if config["reranker"]:

        print("Loading reranker model...")

        reranker = CrossEncoder(
            RERANKER_MODEL
        )

    golden_questions = load_golden_questions()

    results_file = (
        variant_dir / "pipeline_results.jsonl"
    )

    timing_records = []

    with open(
        results_file,
        "w",
        encoding="utf-8"
    ) as output:

        for index, item in enumerate(
            golden_questions,
            start=1
        ):

            question = extract_question(item)

            start_time = time.perf_counter()

            # Retrieval.
            if config["retrieval"] == "vector":

                retrieved_docs = vector_retrieval(
                    question,
                    vector_db
                )

            else:

                candidate_count = (
                    HYBRID_CANDIDATES
                    if config["reranker"]
                    else TOP_K
                )

                retrieved_docs = hybrid_retrieval(
                    question,
                    chunks,
                    vector_db,
                    bm25,
                    candidate_count
                )

            # Rerank Variant C candidates.
            if config["reranker"]:

                retrieved_docs = rerank_documents(
                    question,
                    retrieved_docs,
                    reranker
                )

            # Generate answer.
            answer = generate_answer(
                question,
                retrieved_docs,
                llm
            )

            elapsed = (
                time.perf_counter() - start_time
            )

            contexts = [
                document.page_content
                for document in retrieved_docs
            ]

            result = {
                "question": question,
                "answer": answer,
                "contexts": contexts,
                "ground_truth": extract_ground_truth(item),
                "response_time_seconds": round(elapsed, 4),
                "estimated_cost_usd": COST_PER_QUESTION_USD,
                "variant": variant
            }

            output.write(
                json.dumps(
                    result,
                    ensure_ascii=False
                ) + "\n"
            )

            output.flush()

            timing_records.append({
                "question_number": index,
                "question": question,
                "response_time_seconds": round(elapsed, 4),
                "estimated_cost_usd": COST_PER_QUESTION_USD
            })

            print(
                f"Question {index}/30 completed | "
                f"Time: {elapsed:.2f} seconds"
            )

    # Save per-question timing.
    timing_df = pd.DataFrame(timing_records)

    timing_df.to_csv(
        variant_dir / "timing.csv",
        index=False
    )

    total_time = sum(
        row["response_time_seconds"]
        for row in timing_records
    )

    average_time = (
        total_time / len(timing_records)
    )

    total_cost = sum(
        row["estimated_cost_usd"]
        for row in timing_records
    )

    # Save summary.
    summary = {
        "variant": variant,
        "chunk_size": config["chunk_size"],
        "chunk_overlap": config["chunk_overlap"],
        "retrieval": config["retrieval"],
        "reranker": config["reranker"],
        "total_questions": len(timing_records),
        "total_time_seconds": round(total_time, 4),
        "average_time_seconds": round(average_time, 4),
        "total_estimated_cost_usd": round(total_cost, 4)
    }

    with open(
        variant_dir / "summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4
        )

    print("\nVARIANT COMPLETED")
    print(json.dumps(summary, indent=4))

    return summary

# =====================================================
# 13. MAIN
# =====================================================

def main():

    parser = argparse.ArgumentParser(
        description="Run three RAG configuration variants."
    )

    parser.add_argument(
        "--variant",
        choices=["A", "B", "C", "all"],
        default="A"
    )

    args = parser.parse_args()

    EXPERIMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    if args.variant == "all":

        summaries = []

        for variant in ["A", "B", "C"]:

            summary = run_variant(variant)

            summaries.append(summary)

        summary_df = pd.DataFrame(summaries)

        summary_df.to_csv(
            EXPERIMENTS_DIR / "all_variants_summary.csv",
            index=False
        )

        print("\nALL THREE VARIANTS COMPLETED.")

    else:

        run_variant(args.variant)

if __name__ == "__main__":
    main()