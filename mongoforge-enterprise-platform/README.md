# MongoForge Enterprise Platform

A production-oriented Python portfolio project for MongoDB/Python driver, backend platform, and AI-integration roles.

## Highlights

- Async PyMongo client lifecycle
- FastAPI reference service
- Repository and service layers
- Connection-pool and command monitoring
- Prometheus metrics
- Retry policies for transient failures
- Idempotent writes
- Cursor pagination
- Change-stream consumer with resume-token persistence
- Atlas Vector Search integration boundary
- LangChain-compatible embedding protocol
- Docker Compose replica-set environment
- Unit and integration tests
- Ruff, MyPy, Pytest, pre-commit, package build, and GitHub Actions

> Independent portfolio project. Not affiliated with or endorsed by MongoDB.

## Architecture

```text
FastAPI API
  -> Service layer
    -> Repository contracts
      -> MongoForge SDK
        -> Async PyMongo
        -> monitoring listeners
        -> retry and idempotency
        -> change streams
        -> vector search
```

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

Open `http://localhost:8000/docs`.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,ai]"
pre-commit install
pytest -m "not integration"
```

## Example request

```bash
curl -X POST http://localhost:8000/v1/documents   -H "Content-Type: application/json"   -H "Idempotency-Key: request-0001"   -d '{"tenant_id":"acme","title":"MongoDB Monitoring","content":"Observe driver command and pool events.","tags":["python","mongodb"]}'
```

## Enterprise engineering demonstrated

1. Centralized async client lifecycle and Stable API configuration.
2. Driver command and connection-pool telemetry.
3. Explicit retry classification instead of retrying all failures.
4. Application-level idempotency for repeated HTTP requests.
5. Tenant isolation at the repository boundary.
6. Recoverable change-stream consumption.
7. Optional Atlas Vector Search integration behind an embedding protocol.
8. CI quality gates and publishable Python package structure.
