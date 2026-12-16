
# Task 2 - Pending Action Approval Flow

## Project Overview

This project implements a human approval workflow for AI agent tools.

When an agent selects a DELETE_SEND tool, the action is stored in a database with PENDING status.

The agent pauses until a human approves or rejects the action.

## Features

- Pending action storage using SQLite.
- Human approval and rejection.
- FastAPI endpoints.
- Tool execution after approval.
- Agent pause and resume.
- Execution result storage.
- Automated approval and rejection tests.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /run-agent | Start agent task |
| GET | /pending-actions | View pending actions |
| POST | /pending-actions/{id}/approve | Approve action |
| POST | /pending-actions/{id}/reject | Reject action |

## Installation

```bash
pip install -r requirements.txt
```

## Run Application

```bash
python main.py
```

## API Documentation

Open:

http://127.0.0.1:8000/docs

## Run Tests

```bash
python -m pytest -v
```

## Expected Behavior

Approval:
- Action status becomes EXECUTED.
- Email tool executes.
- Result is stored.
- Agent resumes.

Rejection:
- Action status becomes REJECTED.
- Email is not sent.
- Rejection message is returned to agent.
- Agent resumes.

## Technologies

- Python
- FastAPI
- SQLite
- SQLAlchemy
- Pytest
