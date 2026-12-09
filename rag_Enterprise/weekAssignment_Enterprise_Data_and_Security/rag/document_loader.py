
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DOCUMENT_DIR = os.path.join(
    BASE_DIR,
    "data",
    "documents"
)


def load_documents():

    documents = []

    for filename in os.listdir(DOCUMENT_DIR):

        if filename.endswith(".txt"):

            file_path = os.path.join(DOCUMENT_DIR, filename)

            with open(file_path, "r", encoding="utf-8") as file:

                content = file.read()

                documents.append({
                    "source": filename,
                    "content": content
                })

    return documents


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=50
    )

    chunks = []

    for document in documents:

        split_texts = splitter.split_text(document["content"])

        for text in split_texts:

            chunks.append({
                "source": document["source"],
                "content": text
            })

    return chunks


if __name__ == "__main__":

    documents = load_documents()

    chunks = split_documents(documents)

    print("Documents loaded:", len(documents))
    print("Total chunks:", len(chunks))

    for chunk in chunks:

        print("\nSource:", chunk["source"])
        print("Content:", chunk["content"])
