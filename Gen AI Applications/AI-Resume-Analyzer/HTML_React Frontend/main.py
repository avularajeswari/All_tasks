
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List
import shutil
import os
import uuid

app = FastAPI(title="AI Resume Analyzer")

# CORS configuration
# Allow only your actual frontend origin in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class ChatRequest(BaseModel):
    message: str
    document_ids: List[str] = []


class EmailRequest(BaseModel):
    message: str
    answer: str
    sources: List[str] = []


# 1. Upload document API
@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    allowed_extensions = {".pdf", ".docx", ".txt"}

    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF, DOCX, or TXT file."
        )

    document_id = str(uuid.uuid4())
    file_path = os.path.join(
        UPLOAD_DIR,
        document_id + extension
    )

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        return {
            "document_id": document_id,
            "filename": file.filename,
            "message": "Document uploaded successfully!"
        }
    finally:
        await file.close()


# 2. Chat API
@app.post("/chat")
async def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    # Replace this section with your existing AI chatbot logic.
    answer = (
        "This is a sample AI response. "
        "Connect your existing RAG or chatbot function here."
    )

    sources = [
        "Resume Document",
        "Uploaded Reference Document"
    ]

    return {
        "answer": answer,
        "sources": sources
    }


# 3. Draft email API
@app.post("/draft-email")
async def draft_email(request: EmailRequest):

    # Replace with your existing email generation function.
    email = f"""Subject: Follow-up Regarding Your Query

Dear Sir/Madam,

{request.answer}

Please let me know if you need any additional information.

Best regards,
Your Name
"""

    return {
        "draft": email
    }


# Serve frontend
app.mount(
    "/",
    StaticFiles(directory="static", html=True),
    name="static"
)
