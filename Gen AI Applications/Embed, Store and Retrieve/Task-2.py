
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Project folder
BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "hr_policy.pdf"
DB_PATH = BASE_DIR / "chroma_db"

# Check PDF
if not PDF_PATH.exists():
    raise FileNotFoundError(f"PDF not found: {PDF_PATH}")
# Load PDF
print("Loading PDF...")
loader = PyPDFLoader(str(PDF_PATH))
pages = loader.load()

print("Pages:", len(pages))

# Split documents
splitter = RecursiveCharacterTextSplitter(
    chunk_size=512,
    chunk_overlap=50
)

chunks = splitter.split_documents(pages)

print("Total chunks:", len(chunks))

# Add metadata
for chunk in chunks:
    chunk.metadata["source"] = PDF_PATH.name
    chunk.metadata["page"] = chunk.metadata.get("page", 0) + 1

# Free local embedding model
print("\nLoading embedding model...")
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Create or reload Chroma database
if DB_PATH.exists() and any(DB_PATH.iterdir()):
    print("\nLoading existing Chroma database...")
    vectorstore = Chroma(
        collection_name="hr_policy",
        persist_directory=str(DB_PATH),
        embedding_function=embeddings
    )
    print("Existing database loaded. No re-embedding.")
else:
    print("\nEmbedding chunks and storing in Chroma...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="hr_policy",
        persist_directory=str(DB_PATH)
    )
    print("Chunks embedded and stored successfully.")

# Retrieve function
def retrieve(query, k=3):
    results = vectorstore.similarity_search_with_score(query, k=k)

    print(f"\nQuestion: {query}")
    print("-" * 70)

    retrieved = []

    for i, (doc, score) in enumerate(results, start=1):
        page = doc.metadata.get("page", "Unknown")

        print(f"\nResult {i}")
        print("Page:", page)
        print("Source:", doc.metadata.get("source", "Unknown"))
        print("Similarity distance:", round(score, 4))
        print("Content:", doc.page_content[:500])

        retrieved.append({
            "page": page,
            "score": score,
            "content": doc.page_content
        })

    return retrieved


# Five test questions
questions = [
    "What is the company's leave policy?",
    "What are the working hours of employees?",
    "What is the company's attendance policy?",
    "What are the rules for employee conduct?",
    "What benefits are provided to employees?"
]

# Retrieve answers
all_results = {}

print("\n========== RETRIEVAL RESULTS ==========")

for question in questions:
    all_results[question] = retrieve(question, k=3)

# Manual relevance table
print("\n========== MANUAL RELEVANCE EVALUATION ==========")
print("Question | Top chunk page | Relevant (Y/N)")

for question, results in all_results.items():
    top_page = results[0]["page"] if results else "N/A"

    # Change this to Y or N after checking the retrieved content.
    relevant = input(
        f"\nIs the top result relevant for '{question}'? (Y/N): "
    ).strip().upper()

    while relevant not in ("Y", "N"):
        relevant = input("Please enter Y or N: ").strip().upper()

    print(f"{question} | {top_page} | {relevant}")

print("\nChroma database location:", DB_PATH)
print("\n========== TASK COMPLETED ==========")
