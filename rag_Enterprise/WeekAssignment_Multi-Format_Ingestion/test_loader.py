
from ingestion.document_loader import load_document
import os

folder = "data/documents"

for filename in os.listdir(folder):

    path = os.path.join(folder, filename)

    print("\n" + "=" * 50)
    print("FILE:", filename)

    try:
        documents = load_document(path)

        for item in documents:
            print("Source:", item["source"])
            print("Section:", item["page_or_section"])
            print("Text:", item["text"][:300])
            print("-" * 30)

        print("Total sections:", len(documents))

    except Exception as e:
        print("ERROR:", str(e))
