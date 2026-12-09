
import json
import hashlib
import time
from pathlib import Path

import fitz
import pandas as pd
import pytesseract

from pdf2image import convert_from_path
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# 1. PROJECT PATH CONFIGURATION
# ==========================================

# Main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# PDF and CSV files are directly inside main folder
PDF_DIR = BASE_DIR
CSV_DIR = BASE_DIR

# Output folder
OUTPUT_DIR = BASE_DIR / "extracted_data"

HASH_FILE = OUTPUT_DIR / "file_hashes.json"

OUTPUT_FILE = OUTPUT_DIR / "ingested_chunks.jsonl"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. TEXT CHUNKING CONFIGURATION
# ==========================================

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)


# ==========================================
# 3. SHA-256 INCREMENTAL HASHING
# ==========================================

def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for block in iter(
            lambda: file.read(4096), b""
        ):

            sha256.update(block)

    return sha256.hexdigest()


# Load previously saved hashes
def load_hashes():

    if HASH_FILE.exists():

        with open(HASH_FILE, "r") as file:

            return json.load(file)

    return {}


# Save updated hashes
def save_hashes(hashes):

    with open(HASH_FILE, "w") as file:

        json.dump(hashes, file, indent=4)


# ==========================================
# 4. PDF LOADER USING PYMUPDF
# ==========================================

def load_pdf(file_path):

    pages = []

    doc = fitz.open(file_path)

    for page_number, page in enumerate(doc, start=1):

        # Extract digital PDF text
        text = page.get_text().strip()

        # OCR fallback for scanned PDF pages
        if len(text) < 50:

            try:

                images = convert_from_path(
                    str(file_path),
                    first_page=page_number,
                    last_page=page_number
                )

                if images:

                    text = pytesseract.image_to_string(
                        images[0]
                    )

            except Exception as error:

                print(
                    f"OCR error in {file_path.name}, "
                    f"page {page_number}: {error}"
                )

        if text.strip():

            pages.append({
                "text": text,
                "page": page_number
            })

    doc.close()

    return pages


# ==========================================
# 5. PDF INGESTION
# ==========================================

def ingest_pdfs(hashes):

    pdf_files = sorted(
        PDF_DIR.glob("*.pdf")
    )

    results = []

    processed_files = 0
    total_chunks = 0
    skipped_files = 0

    print("\n========== PDF INGESTION ==========")

    for file_path in pdf_files:

        file_hash = calculate_hash(file_path)

        relative_path = str(
            file_path.relative_to(BASE_DIR)
        )

        # Check unchanged file
        if hashes.get(relative_path) == file_hash:

            print(
                f"Skipping unchanged PDF: {file_path.name}"
            )

            skipped_files += 1
            continue

        # Load PDF pages
        pages = load_pdf(file_path)

        file_chunks = []

        # Process every page
        for page_data in pages:

            text = page_data["text"]

            chunks = splitter.split_text(text)

            for chunk_number, chunk in enumerate(
                chunks, start=1
            ):

                record = {

                    "text": chunk,

                    "metadata": {

                        "source": file_path.name,

                        "source_type": "PDF",

                        "file_path": relative_path,

                        "page": page_data["page"],

                        "chunk_id": chunk_number

                    }

                }

                file_chunks.append(record)

        results.extend(file_chunks)

        total_chunks += len(file_chunks)

        processed_files += 1

        # Update hash after successful processing
        hashes[relative_path] = file_hash

        print(
            f"PDF: {file_path.name} "
            f"-> {len(file_chunks)} chunks"
        )

    return (
        results,
        processed_files,
        total_chunks,
        skipped_files
    )


# ==========================================
# 6. CSV ROW TO TEXT CONVERSION
# ==========================================

def csv_row_to_text(row):

    text_lines = []

    for column, value in row.items():

        text_lines.append(
            f"{column}: {value}"
        )

    return "\n".join(text_lines)


# ==========================================
# 7. CSV INGESTION
# ==========================================

def ingest_csvs(hashes):

    csv_files = sorted(
        CSV_DIR.glob("*.csv")
    )

    results = []

    processed_files = 0
    total_chunks = 0
    skipped_files = 0

    print("\n========== CSV INGESTION ==========")

    for file_path in csv_files:

        file_hash = calculate_hash(file_path)

        relative_path = str(
            file_path.relative_to(BASE_DIR)
        )

        # Check unchanged file
        if hashes.get(relative_path) == file_hash:

            print(
                f"Skipping unchanged CSV: {file_path.name}"
            )

            skipped_files += 1
            continue

        # Read CSV
        df = pd.read_csv(file_path)

        file_chunks = []

        # Convert every row into text
        for row_number, (_, row) in enumerate(
            df.iterrows(), start=1
        ):

            row_text = csv_row_to_text(row)

            chunks = splitter.split_text(row_text)

            for chunk_number, chunk in enumerate(
                chunks, start=1
            ):

                record = {

                    "text": chunk,

                    "metadata": {

                        "source": file_path.name,

                        "source_type": "CSV",

                        "file_path": relative_path,

                        "row": row_number,

                        "chunk_id": chunk_number

                    }

                }

                file_chunks.append(record)

        results.extend(file_chunks)

        total_chunks += len(file_chunks)

        processed_files += 1

        # Update hash after successful processing
        hashes[relative_path] = file_hash

        print(
            f"CSV: {file_path.name} "
            f"-> {len(file_chunks)} chunks"
        )

    return (
        results,
        processed_files,
        total_chunks,
        skipped_files
    )


# ==========================================
# 8. SAVE CHUNKS WITHOUT DUPLICATES
# ==========================================

def save_chunks(new_chunks):

    existing_chunks = []

    # Read existing JSONL chunks
    if OUTPUT_FILE.exists():

        with open(
            OUTPUT_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            for line in file:

                if line.strip():

                    existing_chunks.append(
                        json.loads(line)
                    )

    # Find files that were reprocessed
    updated_sources = {

        chunk["metadata"]["file_path"]

        for chunk in new_chunks

    }

    # Remove old chunks from reprocessed files
    existing_chunks = [

        chunk for chunk in existing_chunks

        if chunk["metadata"]["file_path"]
        not in updated_sources

    ]

    # Combine old unchanged chunks and new chunks
    all_chunks = existing_chunks + new_chunks

    # Save JSONL
    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        for chunk in all_chunks:

            file.write(
                json.dumps(
                    chunk,
                    ensure_ascii=False
                ) + "\n"
            )

    return len(all_chunks)


# ==========================================
# 9. MAIN INGESTION PIPELINE
# ==========================================

def main():

    start_time = time.time()

    print("\n")
    print("=" * 50)
    print("     MULTI-SOURCE RAG INGESTION")
    print("=" * 50)

    # Load previous hashes
    hashes = load_hashes()

    # PDF ingestion
    (
        pdf_chunks,
        pdf_files,
        pdf_count,
        pdf_skipped
    ) = ingest_pdfs(hashes)

    # CSV ingestion
    (
        csv_chunks,
        csv_files,
        csv_count,
        csv_skipped
    ) = ingest_csvs(hashes)

    # Combine newly generated chunks
    new_chunks = pdf_chunks + csv_chunks

    # Save all chunks
    total_stored = save_chunks(new_chunks)

    # Save updated hashes
    save_hashes(hashes)

    # Calculate execution time
    elapsed = time.time() - start_time

    total_skipped = pdf_skipped + csv_skipped

    # ======================================
    # INGESTION SUMMARY
    # ======================================

    print("\n")
    print("=" * 50)
    print("           INGESTION SUMMARY")
    print("=" * 50)

    print("\nPDF SOURCE")

    print("Files processed:", pdf_files)

    print("Chunks created:", pdf_count)

    print("\nCSV SOURCE")

    print("Files processed:", csv_files)

    print("Chunks created:", csv_count)

    print("\nTOTAL SUMMARY")

    print("Total files processed:", pdf_files + csv_files)

    print("Total new chunks:", len(new_chunks))

    print("Total chunks stored:", total_stored)

    print("Skipped unchanged:", total_skipped)

    print(f"Time taken: {elapsed:.2f} seconds")

    print("\nOUTPUT FILES")

    print("Hash file:", HASH_FILE)

    print("Chunks file:", OUTPUT_FILE)

    print("\n")
    print("=" * 50)
    print("       INGESTION COMPLETED")
    print("=" * 50)


# ==========================================
# 10. RUN THE PROGRAM
# ==========================================

if __name__ == "__main__":

    main()
