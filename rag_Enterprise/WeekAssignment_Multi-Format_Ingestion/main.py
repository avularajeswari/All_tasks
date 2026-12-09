
from fastapi import FastAPI, HTTPException

from ingestion.task_queue import (
    add_ingestion_task,
    get_task_status
)

app = FastAPI(
    title="Multi-Format Document Ingestion API"
)


@app.get("/")
def home():
    return {
        "message": "Document Ingestion API is running!"
    }


@app.post("/ingest")
def ingest_documents():

    task_id = add_ingestion_task()

    return {
        "message": "Ingestion task added successfully",
        "task_id": task_id,
        "status": "QUEUED"
    }


@app.get("/tasks/{task_id}")
def check_task(task_id: str):

    status = get_task_status(task_id)

    if status == "TASK NOT FOUND":
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "task_id": task_id,
        "status": status
    }
