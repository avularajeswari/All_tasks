# Multi-Format Document Ingestion Pipeline

## Project Overview

This project implements a multi-format document ingestion pipeline for an Enterprise RAG (Retrieval-Augmented Generation) system.

It extracts text from PDF, scanned PDF, Word and Excel documents, splits the extracted text into chunks, attaches metadata, and uses SHA-256 hashing to detect modified documents.

It also provides a FastAPI endpoint for triggering background ingestion tasks.

## Features

- PDF text extraction using PyMuPDF.
- OCR fallback for scanned PDFs using EasyOCR.
- Word document processing using python-docx.
- Excel processing using pandas and openpyxl.
- Support for multiple Excel sheets.
- Text chunking with overlap.
- Metadata attachment to every chunk.
- SHA-256 document hashing.
- Skip unchanged documents.
- Re-index modified documents.
- Background task queue using Python queue and threading.
- FastAPI endpoint for ingestion.

## Project Structure

```text
WeekAssignment_Multi-Format_Ingestion/
│
├── data/
│   ├── documents/
│   │   ├── Employee Handbook.docx
│   │   ├── leave_data.xlsx
│   │   ├── policy1.pdf
│   │   └── policy2_scanned.pdf
│   │
│   └── file_hashes.json
│
├── ingestion/
│   ├── __init__.py
│   ├── document_loader.py
│   ├── chunking.py
│   ├── hashing.py
│   ├── ingestion_pipeline.py
│   └── task_queue.py
│
├── main.py
├── test_loader.py
├── test_chunking.py
├── test_hashing.py
├── requirements.txt
└── README.md
```

## Technologies Used

- Python
- PyMuPDF
- EasyOCR
- python-docx
- Pandas
- OpenPyXL
- FastAPI
- Uvicorn
- SHA-256
- Python Queue and Threading

## Installation

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Project

### 1. Test document loading

```bash
python test_loader.py
```

### 2. Test chunking and metadata

```bash
python test_chunking.py
```

### 3. Test document hashing

```bash
python test_hashing.py
```

### 4. Run the ingestion pipeline

```bash
python -m ingestion.ingestion_pipeline
```

### 5. Start the FastAPI server

```bash
uvicorn main:app --reload
```

Open Swagger documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API status |
| POST | `/ingest` | Start background ingestion |
| GET | `/tasks/{task_id}` | Check task status |

## Metadata Structure

Every generated chunk contains metadata such as:

```json
{
  "source": "policy1.pdf",
  "page_or_section": "Page 1",
  "created_date": "2026-12-09T10:27:03+00:00",
  "last_synced_at": "2026-12-09T11:09:03+00:00",
  "allowed_roles": [
    "employee",
    "manager",
    "hr",
    "admin"
  ],
  "chunk_index": 0
}
```

## Document Change Detection

SHA-256 hashing is used to identify document changes.

- First run: New documents are indexed.
- Second run: Unchanged documents are skipped.
