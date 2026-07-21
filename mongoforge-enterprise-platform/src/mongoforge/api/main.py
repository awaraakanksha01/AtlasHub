from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from time import perf_counter

import structlog
from fastapi import FastAPI, Request

from mongoforge.api.routes.documents import router as documents_router
from mongoforge.api.routes.health import router as health_router
from mongoforge.config import get_settings
from mongoforge.db.client import MongoClientManager
from mongoforge.logging import configure_logging
from mongoforge.metrics import API_REQUESTS
from mongoforge.repositories.documents import MongoDocumentRepository
from mongoforge.services.documents import DocumentService

settings = get_settings()
configure_logging(settings.log_level)
log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    async with MongoClientManager(settings) as mongo:
        repository = MongoDocumentRepository(mongo.database())
        await repository.ensure_indexes()
        app.state.mongo = mongo
        app.state.document_service = DocumentService(repository)
        yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(documents_router)


@app.middleware("http")
async def request_observability(request: Request, call_next):
    started = perf_counter()
    response = await call_next(request)
    duration_ms = round((perf_counter() - started) * 1000, 2)
    API_REQUESTS.labels(request.method, request.url.path, response.status_code).inc()
    log.info(
        "request_completed",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=duration_ms,
    )
    return response
