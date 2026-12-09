
# Multi-Source Ingestion - Enterprise RAG

## Project Description

This project implements multi-source data ingestion
for an Enterprise RAG pipeline.

## Data Sources

1. PDF Policy Documents
2. Employee CSV Data
3. Leave Records CSV Data

## Technologies Used

- Python
- PyMuPDF
- Pandas
- LangChain Text Splitters
- SHA-256 Hashing
- Tesseract OCR

## Features

- PDF text extraction
- OCR for scanned PDFs
- CSV row-to-text conversion
- Text chunking
- Metadata generation
- Incremental file hashing
- Skip unchanged files
- Ingestion summary

## How to Run

Install dependencies:

pip install -r requirements.txt

Run ingestion:

python src/ingest.py

## Output

- extracted_data/file_hashes.json
- extracted_data/ingested_chunks.jsonl
