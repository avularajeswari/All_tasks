# Task 1 – Containerise the RAG System

## 1. Project Overview

The objective of this project is to containerise a Retrieval-Augmented Generation (RAG) application using Docker and Docker Compose.

The application allows users to upload PDF documents and ask questions based on the uploaded content.

## 2. Technologies Used

- Python
- FastAPI
- Docker and Docker Compose
- PostgreSQL
- Qdrant Vector Database
- Redis
- Celery
- Ollama
- JWT Authentication

## 3. Implementation

- Created a Dockerfile to build the application image.
- Created a Docker Compose configuration to run all services.
- Integrated FastAPI for API development.
- Configured PostgreSQL for database storage.
- Integrated Qdrant for vector storage and document retrieval.
- Configured Redis as the Celery message broker.
- Implemented Celery for asynchronous document processing.
- Implemented JWT-based user authentication.
- Configured Ollama for embeddings and language model responses.
- Configured the application to run using a non-root Docker user.

## 4. Testing and Results

The following tests were successfully completed:

1. Verified that all five Docker services were running.
2. Verified the `/health` endpoint returned a healthy response.
3. Registered and logged in a test user.
4. Uploaded a sample PDF document.
5. Verified that Celery processed the PDF successfully.
6. Extracted 2 pages and created 8 document chunks.
7. Stored document embeddings in Qdrant.
8. Tested five RAG questions and received relevant answers.

## 5. Screenshots

The following screenshots are included as evidence:

1. FastAPI Swagger API endpoints.
2. Health check showing connected services.
3. Celery worker successfully processing the PDF.
4. RAG question and generated answer.
5. Docker Compose showing all five running services.

## 6. Conclusion

Successfully containerised the RAG application using Docker Compose. FastAPI, PostgreSQL, Qdrant, Redis and Celery were integrated and verified.

The application successfully processed the uploaded PDF, stored document embeddings, retrieved relevant information and generated answers using the language model.