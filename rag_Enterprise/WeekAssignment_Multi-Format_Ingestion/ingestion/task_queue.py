
import queue
import threading
import uuid

from ingestion.ingestion_pipeline import run_ingestion

task_queue = queue.Queue()
task_status = {}


def worker():
    while True:
        task_id = task_queue.get()

        try:
            task_status[task_id] = "PROCESSING"

            run_ingestion()

            task_status[task_id] = "COMPLETED"

        except Exception as error:
            task_status[task_id] = f"FAILED: {str(error)}"

        finally:
            task_queue.task_done()


worker_thread = threading.Thread(
    target=worker,
    daemon=True
)

worker_thread.start()


def add_ingestion_task():
    task_id = str(uuid.uuid4())

    task_status[task_id] = "QUEUED"

    task_queue.put(task_id)

    return task_id


def get_task_status(task_id):
    return task_status.get(task_id, "TASK NOT FOUND")
