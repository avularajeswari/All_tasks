
from celery_app import celery
from processor import process_document


@celery.task(bind=True, name="ingest_document")
def ingest_document(self, path):

    try:
        # Update task status
        self.update_state(
            state="STARTED",
            meta={"message": "Document processing started"}
        )

        # Process document
        result = process_document(path)

        return {
            "status": "SUCCESS",
            "message": "Document ingested successfully",
            "filename": result["filename"],
            "chunks": result["chunks"],
            "embeddings": result["embeddings"]
        }

    except Exception as error:
        print("Ingestion error:", str(error))
        raise
