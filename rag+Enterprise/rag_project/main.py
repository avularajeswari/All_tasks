
import os
import json
import hashlib
from datetime import datetime

import pymupdf
from docx import Document
from openpyxl import load_workbook


# ==========================================
# CONFIGURATION
# ==========================================

DOCUMENT_FOLDER = "."

REGISTRY_FILE = "index_registry.json"
CHUNKS_FILE = "chunks.json"

PDF_CHUNK_SIZE = 500
DOCX_CHUNK_SIZE = 500
EXCEL_CHUNK_SIZE = 50

SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".xlsx")


# ==========================================
# 1. FILE HASH
# ==========================================

def file_hash(path):

    sha256 = hashlib.sha256()

    with open(path, "rb") as file:

        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


# ==========================================
# 2. LOAD REGISTRY
# ==========================================

def load_registry():

    if not os.path.exists(REGISTRY_FILE):
        return {}

    try:

        with open(REGISTRY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):

        return {}


# ==========================================
# 3. SAVE REGISTRY
# ==========================================

def save_registry(registry):

    with open(REGISTRY_FILE, "w", encoding="utf-8") as file:
        json.dump(registry, file, indent=4)


# ==========================================
# 4. CHECK RE-INDEXING
# ==========================================

def needs_reindex(path):

    registry = load_registry()

    filename = os.path.basename(path)

    if filename not in registry:
        return True

    current_hash = file_hash(path)

    old_hash = registry[filename]["hash"]

    return current_hash != old_hash


# ==========================================
# 5. PDF EXTRACTION
# ==========================================

def extract_pdf(path):

    records = []

    with pymupdf.open(path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text().strip()

            if text:

                records.append({
                    "text": text,
                    "page": page_number,
                    "section": "PDF Content"
                })

    return records


# ==========================================
# 6. WORD EXTRACTION
# ==========================================

def extract_docx(path):

    records = []

    document = Document(path)

    current_heading = "General Content"

    for paragraph in document.paragraphs:

        text = paragraph.text.strip()

        if not text:
            continue

        if paragraph.style.name.startswith("Heading"):
            current_heading = text

        records.append({
            "text": text,
            "page": 1,
            "section": current_heading
        })

    # Extract Word tables

    for table_number, table in enumerate(document.tables, start=1):

        for row in table.rows:

            row_text = " | ".join(
                cell.text.strip()
                for cell in row.cells
            )

            if row_text.strip():

                records.append({
                    "text": row_text,
                    "page": 1,
                    "section": f"Table {table_number}"
                })

    return records


# ==========================================
# 7. EXCEL EXTRACTION
# ==========================================

def extract_excel(path):

    records = []

    workbook = load_workbook(path, data_only=True)

    for sheet in workbook.worksheets:

        for row_number, row in enumerate(
            sheet.iter_rows(values_only=True),
            start=1
        ):

            values = [
                str(value)
                for value in row
                if value is not None
            ]

            if values:

                records.append({
                    "text": " | ".join(values),
                    "page": 1,
                    "section": sheet.title
                })

    workbook.close()

    return records


# ==========================================
# 8. CREATE CHUNKS
# ==========================================

def create_chunks(records, filename, created_date):

    chunks = []

    extension = os.path.splitext(filename)[1].lower()

    if extension == ".pdf":
        chunk_size = PDF_CHUNK_SIZE

    elif extension == ".docx":
        chunk_size = DOCX_CHUNK_SIZE

    elif extension == ".xlsx":
        chunk_size = EXCEL_CHUNK_SIZE

    else:
        return chunks

    for record in records:

        text = record["text"]

        for start in range(0, len(text), chunk_size):

            chunk_text = text[start:start + chunk_size]

            if not chunk_text.strip():
                continue

            chunks.append({

                "text": chunk_text,

                "metadata": {

                    "source": filename,

                    "page": record["page"],

                    "section_heading": record["section"],

                    "creation_date": created_date
                }

            })

    return chunks


# ==========================================
# 9. PROCESS DOCUMENT
# ==========================================

def process_document(path):

    filename = os.path.basename(path)

    extension = os.path.splitext(filename)[1].lower()

    created_date = datetime.fromtimestamp(
        os.path.getctime(path)
    ).strftime("%Y-%m-%d")

    if extension == ".pdf":

        records = extract_pdf(path)

    elif extension == ".docx":

        records = extract_docx(path)

    elif extension == ".xlsx":

        records = extract_excel(path)

    else:

        return []

    chunks = create_chunks(
        records,
        filename,
        created_date
    )

    return chunks


# ==========================================
# 10. LOAD EXISTING CHUNKS
# ==========================================

def load_chunks():

    if not os.path.exists(CHUNKS_FILE):
        return []

    try:

        with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):

        return []


# ==========================================
# 11. INGESTION
# ==========================================

def ingestion():

    registry = load_registry()

    all_chunks = load_chunks()

    filenames = [
        "policy.pdf",
        "leave.docx",
        "new.xlsx"
    ]

    # Include other supported documents
    for filename in sorted(os.listdir(DOCUMENT_FOLDER)):

        if filename.lower().endswith(SUPPORTED_EXTENSIONS):

            if filename not in filenames:
                filenames.append(filename)

    for filename in filenames:

        path = os.path.join(DOCUMENT_FOLDER, filename)

        if not os.path.isfile(path):
            continue

        current_hash = file_hash(path)

        # Check whether file exists in registry

        if filename in registry:

            old_hash = registry[filename].get("hash")

            if current_hash == old_hash:

                print(f"{filename} unchanged -> skipped")

                continue

            status = "changed"

        else:

            status = "new"

        # Process new or changed file

        new_chunks = process_document(path)

        # Remove old chunks from this document

        all_chunks = [

            chunk for chunk in all_chunks

            if chunk.get("metadata", {}).get("source") != filename

        ]

        # Add new chunks

        all_chunks.extend(new_chunks)

        # Update registry

        registry[filename] = {

            "hash": current_hash,

            "file_name": filename,

            "pages": len(new_chunks),

            "created_date": datetime.fromtimestamp(
                os.path.getctime(path)
            ).strftime("%Y-%m-%d"),

            "last_synced_at": datetime.now().isoformat(
                timespec="seconds"
            )

        }

        # Display result

        if status == "changed":

            print(
                f"{filename} changed -> re-indexed "
                f"({len(new_chunks)} chunks)"
            )

        else:

            print(
                f"{filename} new -> indexed "
                f"({len(new_chunks)} chunks)"
            )

    # Save registry

    save_registry(registry)

    # Save chunks

    with open(CHUNKS_FILE, "w", encoding="utf-8") as file:

        json.dump(all_chunks, file, indent=4)

    print("\nIngestion completed successfully!")


# ==========================================
# 12. RUN PROGRAM
# ==========================================

if __name__ == "__main__":

    ingestion()
