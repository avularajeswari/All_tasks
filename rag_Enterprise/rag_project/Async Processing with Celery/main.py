import os
import uuid
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from celery.result import AsyncResult

from celery_app import celery
from tasks import ingest_document

app = FastAPI(title="RAG Async Document Ingestion")

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# POST API: Upload document and queue Celery task
@app.post("/ingest", status_code=202)
async def ingest(file: UploadFile = File(...)):

    allowed_extensions = {".pdf", ".docx", ".xlsx", ".txt"}

    filename = os.path.basename(file.filename or "")
    extension = os.path.splitext(filename)[1].lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    file_path = os.path.abspath(
        os.path.join(UPLOAD_FOLDER, unique_filename)
    )

    try:
        with open(file_path, "wb") as destination:
            shutil.copyfileobj(file.file, destination)
    finally:
        await file.close()

    # Send task to Celery worker
    task = ingest_document.delay(file_path)

    return JSONResponse(
        status_code=202,
        content={"task_id": task.id}
    )


# GET API: Check task status
@app.get("/ingest/{task_id}")
def get_ingestion_status(task_id: str):

    task_result = AsyncResult(task_id, app=celery)

    status = task_result.status

    response = {"status": status}

    if status == "SUCCESS":
        response["result"] = task_result.result

    elif status == "FAILURE":
        response["error"] = str(task_result.result)

    return response


# Health check API
@app.get("/health")
def health():
    return {"message": "FastAPI is running"}
