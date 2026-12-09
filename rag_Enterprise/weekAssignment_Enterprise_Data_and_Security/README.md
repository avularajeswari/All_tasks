
# Enterprise Data and Security

## Project Overview
A secure enterprise application combining RAG,
SQL tools, role-based access control and data
synchronization.

## Technologies
- Python
- SQLite
- SQLAlchemy (installed; not required by current SQL tools)
- Sentence Transformers
- LangChain Text Splitters

## Features

### 1. SQL Tools
- get_leave_balance(emp_id)
- count_employees(department)
- Parameterized SQL queries
- Read-only database connections

### 2. RAG
- Document loading
- Text chunking
- Semantic search
- Source attribution

### 3. Role-Based Access Control
- Employee can access employee policy.
- HR can access employee and HR policies.
- Employee cannot retrieve HR-only documents.

### 4. Question Routing
- Policy questions -> RAG
- Data questions -> SQL
- Mixed questions -> Both

### 5. Security
- Read-only SQLite connections
- DROP TABLE protection test
- Role-based document filtering

### 6. Connector
- Google Drive sandbox design
- 60-minute sync interval
- last_synced_at tracking
- Freshness checking

## Run Project

python main.py

## Run Security Tests

python -m tests.test_security

## Run Connector

python -m connectors.drive_sync

## Run Routing Tests

python -m routing.router
