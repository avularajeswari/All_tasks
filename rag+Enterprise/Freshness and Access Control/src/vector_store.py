
import chromadb
from pathlib import Path

# Find the main project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ChromaDB storage location
CHROMA_PATH = str(PROJECT_ROOT / "chroma_db")

# Connect to ChromaDB
client = chromadb.PersistentClient(
    path=CHROMA_PATH
)

# Create or access the collection
collection = client.get_or_create_collection(
    name="company_documents"
)


def delete_document(filename):
    """Delete old chunks belonging to a document."""

    collection.delete(
        where={"source": filename}
    )

    print(f"Old chunks deleted: {filename}")


def get_collection():
    """Return the ChromaDB collection."""

    return collection
