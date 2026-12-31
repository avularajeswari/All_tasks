
import os
import logging
from pathlib import Path

import redis
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text

from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore

from database import engine, create_tables, get_db, User
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token
)
from celery_app import celery
from tasks import process_document


# JSON logging
logging.basicConfig(
    level=logging.INFO,
    format='{"level":"%(levelname)s","message":"%(message)s"}'
)

logger = logging.getLogger("rag_api")

app = FastAPI(title="Production RAG API")

security = HTTPBearer()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.on_event("startup")
def startup():
    create_tables()
    logger.info("RAG API started")


# Request model
class UserRequest(BaseModel):
    username: str
    password: str


class QuestionRequest(BaseModel):
    question: str


# JWT authentication
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    username = verify_access_token(credentials.credentials)

    if not username:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    return username


# Health endpoint
@app.get("/health")
def health_check():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        redis_client = redis.Redis.from_url(
            os.getenv("REDIS_URL", "redis://localhost:6379/0")
        )
        redis_client.ping()

        from qdrant_client import QdrantClient

        qdrant = QdrantClient(
            url=os.getenv("QDRANT_URL", "http://localhost:6333")
        )
        qdrant.get_collections()

        return {
            "status": "healthy",
            "database": "connected",
            "redis": "connected",
            "qdrant": "connected"
        }

    except Exception:
        logger.exception("Health check failed")
        raise HTTPException(
            status_code=503,
            detail="One or more services are unavailable"
        )


# User registration
@app.post("/register")
def register(
    user_data: UserRequest,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.username == user_data.username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    user = User(
        username=user_data.username,
        hashed_password=hash_password(user_data.password)
    )

    db.add(user)
    db.commit()

    return {"message": "User registered successfully"}


# User login
@app.post("/login")
def login(
    user_data: UserRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.username == user_data.username
    ).first()

    if not user or not verify_password(
        user_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password"
        )

    token = create_access_token(user.username)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# Upload PDF
@app.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    username: str = Depends(get_current_user)
):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    safe_name = Path(file.filename).name
    destination = UPLOAD_DIR / safe_name

    try:
        with destination.open("wb") as output:
            while chunk := file.file.read(1024 * 1024):
                output.write(chunk)

        task = process_document.delay(str(destination.resolve()))

        return {
            "message": "Document submitted for processing",
            "task_id": task.id,
            "filename": safe_name
        }

    except Exception:
        destination.unlink(missing_ok=True)
        logger.exception("Document upload failed")
        raise HTTPException(
            status_code=500,
            detail="Document upload failed"
        )


# Ask a question
@app.post("/ask")
def ask_question(
    request: QuestionRequest,
    username: str = Depends(get_current_user)
):

    try:
        embeddings = OllamaEmbeddings(
            model=os.getenv(
                "OLLAMA_EMBEDDING_MODEL",
                "nomic-embed-text"
            ),
            base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434"
            )
        )

        vector_store = QdrantVectorStore.from_existing_collection(
            embedding=embeddings,
            collection_name=os.getenv(
                "QDRANT_COLLECTION",
                "rag_documents"
            ),
            url=os.getenv(
                "QDRANT_URL",
                "http://localhost:6333"
            )
        )

        documents = vector_store.similarity_search(
            request.question,
            k=5
        )

        if not documents:
            return {
                "question": request.question,
                "answer": "No relevant documents found."
            }

        context = "\n\n".join(
            document.page_content for document in documents
        )

        llm = ChatOllama(
            model=os.getenv(
                "OLLAMA_LLM_MODEL",
                "llama3.2:3b"
            ),
            base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434"
            ),
            temperature=0
        )

        prompt = f"""
Answer using only the provided context.
If the answer is unavailable, say so.

Context:
{context}

Question:
{request.question}

Answer:
"""

        response = llm.invoke(prompt)

        return {
            "question": request.question,
            "answer": response.content,
            "sources": [
                document.metadata for document in documents
            ]
        }

    except Exception:
        logger.exception("Question answering failed")
        raise HTTPException(
            status_code=503,
            detail="RAG question answering is temporarily unavailable"
        )
