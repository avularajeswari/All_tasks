
import re


def load_and_chunk_documents(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()

    # Supports headings both with and without a colon
    sections = re.split(
        r"(?=^##\s+[A-Z]+-\d+(?::|\s))",
        text,
        flags=re.MULTILINE
    )

    chunks = []

    for section in sections:
        section = section.strip()

        if re.match(r"^##\s+[A-Z]+-\d+(?::|\s)", section):
            chunks.append(section)

    return chunks


if __name__ == "__main__":
    file_path = "data/documents/sample_documents.txt"
    chunks = load_and_chunk_documents(file_path)

    print("Total chunks:", len(chunks))
