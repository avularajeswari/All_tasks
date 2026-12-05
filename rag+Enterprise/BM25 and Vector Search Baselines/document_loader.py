
from pathlib import Path

DOCUMENT_DIR = Path(__file__).resolve().parent / "data" / "documents"


def load_documents():

    documents = []

    for file_path in DOCUMENT_DIR.glob("*.txt"):

        with open(file_path, "r", encoding="utf-8") as file:

            content = file.read()

            documents.append({
                "source": file_path.name,
                "content": content
            })

    return documents


if __name__ == "__main__":

    docs = load_documents()

    print("\n========== DOCUMENT LOADING ==========")

    for doc in docs:
        print("\nSOURCE:", doc["source"])
        print("CONTENT:")
        print(doc["content"])

    print("\nTotal documents loaded:", len(docs))
