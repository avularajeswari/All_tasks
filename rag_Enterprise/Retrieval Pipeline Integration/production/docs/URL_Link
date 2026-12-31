# RAG Enterprise – Deployment Runbook

## 1. Purpose

This document explains how to deploy, verify, monitor, and roll back the RAG Enterprise application.

The deployment process covers GitHub, AWS EC2, Docker Compose, and AWS CloudWatch.

## 2. Architecture

The application contains the following services:

- FastAPI – provides REST API endpoints.
- PostgreSQL – stores application and user information.
- Qdrant – stores vector embeddings.
- Redis – message broker and caching service.
- Celery Worker – processes background tasks.

## 3. Prerequisites

Before deployment, ensure the following are available:

### Local machine

- Git installed.
- Docker Desktop installed.
- GitHub repository access.
- Production code committed to GitHub.
- `.env` file configured locally.

### AWS server

- AWS account access.
- EC2 Linux instance.
- SSH access to EC2.
- Docker Engine installed.
- Docker Compose plugin installed.
- Security group configured.
- IAM role with CloudWatch logging permissions.
- Sufficient EC2 memory and disk space.

### Required network access

- SSH port 22 restricted to authorized IP addresses.
- Application port 8000 available only as required by the deployment.
- HTTPS port 443 when a domain and HTTPS reverse proxy are configured.

## 4. Environment Variables

Create a `.env` file in the production directory.

Use `.env.example` as the reference.

Required configuration includes:

| Variable | Purpose |
|---|---|
| DATABASE_URL | PostgreSQL connection |
| QDRANT_URL | Qdrant server URL |
| QDRANT_COLLECTION | Vector collection name |
| REDIS_URL | Redis connection |
| OLLAMA_BASE_URL | Ollama server URL |
| OLLAMA_LLM_MODEL | Language model |
| OLLAMA_EMBEDDING_MODEL | Embedding model |
| JWT_SECRET_KEY | JWT authentication secret |

Example Docker service addresses:

- PostgreSQL: `postgres:5432`
- Qdrant: `http://qdrant:6333`
- Redis: `redis://redis:6379/0`

Important security rules:

- Never commit `.env` to GitHub.
- Never expose passwords or API keys in logs.
- Use strong JWT secrets.
- Keep `.env.example` free of real credentials.

## 5. Deployment Procedure

### Step 1: Push the latest code to GitHub

Open PowerShell in the repository.

```powershell
cd C:\Users\ADMIN\Desktop\All_tasks
```

Check the current branch:

```bash
git branch
```

Switch to the production branch:

```bash
git checkout feature/production
```

Check the changed files:

```bash
git status
```

Add and commit changes:

```bash
git add .
git commit -m "Update RAG production deployment"
```

Push to GitHub:

```bash
git push origin feature/production
```

Verify that the latest commit is visible on GitHub.

### Step 2: Connect to AWS EC2

Open the AWS Management Console.

1. Navigate to EC2.
2. Select the production EC2 instance.
3. Start the instance if it is stopped.
4. Wait until the instance is running and status checks pass.
5. Note its public IP address.
6. Connect using SSH.

Example:

```bash
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
```

Replace the username if your EC2 operating system uses a different default username.

### Step 3: Prepare the server

Check Docker:

```bash
docker --version
docker compose version
```

Check available disk space:

```bash
df -h
```

Check memory:

```bash
free -h
```

If Docker is not installed, install Docker Engine and the Docker Compose plugin using the official instructions for your Linux distribution.

### Step 4: Get the latest code

Navigate to the project directory.

For an existing Git checkout:

```bash
cd /path/to/All_tasks
git fetch origin
git checkout feature/production
git pull --ff-only origin feature/production
```

Navigate to the production directory:

```bash
cd "rag_Enterprise/Retrieval Pipeline Integration/production"
```

If the repository has not been cloned yet, clone it first:

```bash
git clone -b feature/production https://github.com/avularajeswari/All_tasks.git
```

### Step 5: Configure environment variables

Create the production environment file:

```bash
nano .env
```

Enter the required production environment variables.

Verify that:

- Database credentials are correct.
- Service hostnames match Docker Compose service names.
- JWT secret is configured.
- Ollama is reachable from the EC2 environment.

Do not copy real credentials into GitHub or this runbook.

### Step 6: Build and start the application

Validate the Compose configuration:

```bash
docker compose config -q
```

Build the application:

```bash
docker compose build
```

Start all services:

```bash
docker compose up -d
```

Check the containers:

```bash
docker compose ps
```

Expected services:

- rag_api
- rag_worker
- rag_postgres
- rag_qdrant
- rag_redis

Verify that PostgreSQL and Redis become healthy and that the API and worker remain running.

### Step 7: Check the application URL

Test the health endpoint from the EC2 server:

```bash
curl -i http://localhost:8000/health
```

If successful, test from an authorized external machine:

```bash
curl -i http://YOUR_EC2_PUBLIC_IP:8000/health
```

Replace the IP with the actual EC2 public IP.

The live URL for this deployment is:

`http://YOUR_EC2_PUBLIC_IP:8000`

If a domain and HTTPS reverse proxy are configured, use the actual HTTPS URL instead.

## 6. Smoke Tests

After deployment, perform these tests.

| Test | Command or action | Expected result |
|---|---|---|
| API health | `curl http://localhost:8000/health` | HTTP 200 |
| Containers | `docker compose ps` | All required services running |
| PostgreSQL | Check container health | Healthy |
| Redis | Check container health | Healthy |
| Qdrant | `curl http://localhost:6333/healthz` | Successful response |
| API documentation | Open `/docs` | Swagger UI loads |
| Authentication | Test login through `/docs` | Valid login succeeds |
| RAG question | Submit a question through the authenticated API | Relevant response returned |

Do not declare deployment successful until the API, database, vector database, worker, and application tests have passed.

## 7. Rollback Procedure

If the new deployment fails, restore the previous working application version.

### Step 1: Identify the previous commit

On the EC2 server:

```bash
cd /path/to/All_tasks
git log --oneline -5
```

Identify the previous working commit SHA.

### Step 2: Stop the current application

```bash
cd "rag_Enterprise/Retrieval Pipeline Integration/production"
docker compose down
```

Do not use `docker compose down -v`, because it can delete persistent volume data.

### Step 3: Restore the previous code

```bash
cd /path/to/All_tasks
git checkout PREVIOUS_WORKING_COMMIT_SHA
```

Replace the placeholder with the actual commit SHA.

### Step 4: Rebuild and restart

```bash
cd "rag_Enterprise/Retrieval Pipeline Integration/production"
docker compose build
docker compose up -d
```

### Step 5: Verify rollback

```bash
docker compose ps
curl -i http://localhost:8000/health
```

Check application logs and repeat the smoke tests.

Important: If a deployment changes database schemas, database rollback must be handled separately using a tested migration strategy. Restoring application code alone does not reverse database changes.

## 8. CloudWatch Logs Monitoring

AWS CloudWatch is used to monitor application and server logs.

### Prerequisites

- CloudWatch logging must be configured for the EC2 host and/or Docker containers.
- The EC2 IAM role must have the required CloudWatch permissions.
- A CloudWatch log group and log streams must exist.
- Docker logging configuration or the CloudWatch Agent must be installed and configured.

The EC2 instance has previously used the IAM role:

`EC2-CloudWatch-Logs-Role`

Verify that its current permissions include the required CloudWatch Logs actions.

### View logs in AWS Console

1. Open AWS Management Console.
2. Search for CloudWatch.
3. Open CloudWatch.
4. Select Logs.
5. Open Log groups.
6. Select the configured production log group.
7. Open the relevant log stream.
8. Review recent errors and application activity.

### View logs using AWS CLI

Check AWS CLI availability:

```bash
aws --version
```

List log groups:

```bash
aws logs describe-log-groups
```

Follow application logs:

```bash
aws logs tail /rag-enterprise/production --follow --since 10m
```

Replace the example log group with the actual configured log group.

### Check Docker logs

API logs:

```bash
docker compose logs --tail=100 api
```

Worker logs:

```bash
docker compose logs --tail=100 worker
```

Follow live logs:

```bash
docker compose logs -f
```

### How to read logs

Look for:

- `INFO` – normal application activity.
- `WARNING` – possible configuration or performance problems.
- `ERROR` – application or service failures.
- `Traceback` – Python exception details.
- Database connection errors – PostgreSQL connectivity problems.
- Authentication errors – JWT or login configuration problems.

## 9. Troubleshooting

| Failure | Possible reason | Solution |
|---|---|---|
| 1. SSH connection refused | Incorrect IP, security group, or SSH configuration | Verify EC2 state, public IP, SSH key, and port 22 rules. |
| 2. Docker containers fail to start | Invalid Compose configuration or missing environment variables | Run `docker compose config` and inspect `.env`. |
| 3. API health endpoint fails | API startup exception or database connection failure | Check `docker compose logs api` and verify PostgreSQL connectivity. |
| 4. Qdrant connection failure | Incorrect Qdrant URL or service unavailable | Verify `QDRANT_URL`, container health, and port 6333 connectivity. |
| 5. CloudWatch logs are missing | IAM permissions or logging configuration problem | Verify the EC2 role, log group, agent, and Docker logging configuration. |

## 10. Post-Deployment Checklist

- [ ] Latest code pushed to GitHub.
- [ ] EC2 instance running.
- [ ] Docker Compose configuration validated.
- [ ] Environment variables configured securely.
- [ ] PostgreSQL healthy.
- [ ] Qdrant running.
- [ ] Redis healthy.
- [ ] FastAPI running.
- [ ] Celery worker running.
- [ ] Health endpoint returns HTTP 200.
- [ ] Authentication tested.
- [ ] RAG question tested.
- [ ] CloudWatch logs verified.
- [ ] Rollback procedure documented.
- [ ] Peer testing completed.

## 11. Deployment Completion

Record the following information after a successful deployment:

- Deployment date: [Actual date]
- Git commit SHA: [Actual commit]
- EC2 public IP/domain: [Actual address]
- Live application URL: [Actual URL]
- Smoke test result: [Pass/Fail]
- CloudWatch log group: [Actual log group]
- Rollback version: [Previous working commit]

**Deployment status:** [Pending / Successful / Failed]