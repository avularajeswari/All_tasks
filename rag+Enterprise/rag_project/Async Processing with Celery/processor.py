
import os
import json
import sqlite3

import fitz
from docx import Document
from openpyxl import load_workbook
from sentence_transformers import SentenceTransformer

# Load the embedding model only when needed
model = None

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


# 1. Load document
def load_document(path):
    extension = os.path.splitext(path)[1].lower()

    if extension == ".pdf":
        doc = fitz.open(path)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()

    elif extension == ".docx":
        doc = Document(path)
        text = "\n".join(p.text for p in doc.paragraphs)

    elif extension == ".xlsx":
        workbook = load_workbook(path, data_only=True)
        text_parts = []

        for sheet in workbook.worksheets:
            for row in sheet.iter_rows(values_only=True):
                text_parts.append(
                    " ".join(str(cell) for cell in row if cell is not None)
                )

        text = "\n".join(text_parts)

    elif extension == ".txt":
        with open(path, "r", encoding="utf-8") as file:
            text = file.read()

    else:
        raise ValueError("Unsupported file type")

    return text


# 2. Split text into chunks
def chunk_text(text):
    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


# 3. Generate embeddings
def generate_embeddings(chunks):
    global model

    if model is None:
        model = SentenceTransformer("all-MiniLM-L6-v2")

    embeddings = model.encode(chunks)

    return embeddings


# 4. Store chunks and embeddings
def store_embeddings(path, chunks, embeddings):
    connection = sqlite3.connect("rag_vectors.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            chunk_text TEXT,
            embedding TEXT
        )
    """)

    cursor.execute(
        "DELETE FROM document_chunks WHERE source = ?",
        (os.path.basename(path),)
    )

    for chunk, embedding in zip(chunks, embeddings):
        cursor.execute("""
            INSERT INTO document_chunks
            (source, chunk_text, embedding)
            VALUES (?, ?, ?)
        """, (
            os.path.basename(path),
            chunk,
            json.dumps(embedding.tolist())
        ))

    connection.commit()
    connection.close()


# Main processing function
def process_document(path):
    text = load_document(path)

    if not text.strip():
        raise ValueError("No text found in document")

    chunks = chunk_text(text)
    embeddings = generate_embeddings(chunks)

    store_embeddings(path, chunks, embeddings)

    return {
        "filename": os.path.basename(path),
        "chunks": len(chunks),
        "embeddings": len(embeddings)
    }
