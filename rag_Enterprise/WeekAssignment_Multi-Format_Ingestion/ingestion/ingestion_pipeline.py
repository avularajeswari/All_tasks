
import os

from ingestion.document_loader import load_document
from ingestion.chunking import chunk_documents

from ingestion.hashing import (
    load_stored_hashes,
    save_hashes,
    calculate_file_hash
)


DOCUMENT_FOLDER = "data/documents"


def run_ingestion():

    print("\nStarting document ingestion...\n")

    stored_hashes = load_stored_hashes()

    all_chunks = []

    total_files = 0
    indexed_files = 0
    skipped_files = 0

    for filename in os.listdir(DOCUMENT_FOLDER):

        file_path = os.path.join(DOCUMENT_FOLDER, filename)

        if not os.path.isfile(file_path):
            continue

        total_files += 1

        current_hash = calculate_file_hash(file_path)

        previous_hash = stored_hashes.get(file_path)

        print("\nProcessing:", filename)

        # Skip unchanged files
        if previous_hash == current_hash:

            print("Status: UNCHANGED - Skipping file")

            skipped_files += 1
            continue

        print("Status: NEW OR MODIFIED - Indexing file")

        # Load document
        documents = load_document(file_path)

        # Create chunks with metadata
        chunks = chunk_documents(
            documents,
            file_path,
            allowed_roles=["employee", "manager", "hr", "admin"]
        )

        all_chunks.extend(chunks)

        # Update hash after successful processing
        stored_hashes[file_path] = current_hash

        indexed_files += 1

        print("Chunks created:", len(chunks))

    # Save updated hashes
    save_hashes(stored_hashes)

    print("\n========== INGESTION SUMMARY ==========")

    print("Total files:", total_files)
    print("New or modified files indexed:", indexed_files)
    print("Unchanged files skipped:", skipped_files)
    print("Total chunks created this run:", len(all_chunks))

    print("\nIngestion completed successfully!")

    return all_chunks


if __name__ == "__main__":
    run_ingestion()
