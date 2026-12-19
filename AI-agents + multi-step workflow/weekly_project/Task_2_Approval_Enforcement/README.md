# Task 2 – Approval Enforcement Tests

## Project Overview

This project demonstrates approval enforcement and safety guardrails in an email automation workflow.

The main objective is to ensure that an email cannot be sent without approval, prevent duplicate email processing, and handle failures safely.

## Project Structure

Task_2_Approval_Enforcement/
│
├── main.py
├── approval_manager.py
├── email_sender.py
├── api.py
├── workflow.py
├── mock_crm.py
├── storage.py
│
├── test_approval.py
├── test_api.py
├── test_restart.py
├── test_crm_failure.py
│
├── test_report.md
├── README.md
└── approval_system.db

## Technologies Used

- Python
- SQLite
- FastAPI
- Pytest
- HTTPX
- Python subprocess

## Implemented Safety Features

### 1. Approval Enforcement

- Every new draft starts with pending approval.
- Only approved drafts can be processed.
- The email sender checks approval before recording a delivery.
- Unapproved email sending is blocked.

### 2. API Protection

- The `/send` API endpoint checks approval.
- Direct API requests without approval return HTTP 403 Forbidden.
- This prevents bypassing approval through the API.

### 3. Restart and Duplicate Protection

- SQLite stores approval and sending status.
- Successfully processed drafts are recorded in the database.
- A second process cannot process the same draft again.
- Database transactions protect the mock delivery record against duplicate processing.

### 4. CRM Failure Handling

- A mock CRM service is used to test CRM availability.
- When the CRM is unavailable, logging returns `False`.
- Failed CRM logging does not add an entry to the CRM's logged-email list.

## Running the Project

Install dependencies:

pip install fastapi uvicorn pytest httpx

Run all tests:
pytest -v

Run individual tests:

pytest -v test_approval.py
pytest -v test_api.py
pytest -v test_restart.py
pytest -v test_crm_failure.py

## Test Results

All 5 tests passed in the latest test run.

See `test_report.md` for the detailed test report.

## Safety Rules

1. Never send an email without approval.
2. Never allow an API request to bypass approval.
3. Never process the same draft twice.
4. Do not mark CRM logging successful when the CRM is unavailable.
5. Keep approval and sending status in persistent storage.
6. Test failure scenarios, not only successful workflows.

## Important Implementation Notes

- Email delivery is simulated using SQLite. This project does not send real emails through an external email provider.
- The restart test checks duplicate prevention across separate Python processes. It does not simulate forcibly terminating a process during an actual send.
- The CRM failure test uses an in-memory mock CRM and does not persist CRM logging status in SQLite.

## Concepts Demonstrated

- Safety by Design
- Approval Enforcement
- API Security
- Database Transactions
- Failure Testing
- Restart Safety
- Duplicate Prevention
- Automated Testing
