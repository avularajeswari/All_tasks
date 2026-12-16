
from fastapi import FastAPI

from app.api.pending_actions import router
from app.database.database import create_tables
from app.database import models


app = FastAPI(
    title="Pending Action Approval System",
    description="Human approval workflow for AI agent tools",
    version="1.0.0"
)


# Register API routes
app.include_router(router)


# Create database tables when application starts
@app.on_event("startup")
def startup_event():
    create_tables()


@app.get("/")
def home():
    return {
        "message": "Pending Action Approval System is running"
    }
