from pymongo.errors import DuplicateKeyError

from mongoforge.db.retry import with_retry
from mongoforge.domain.models import DocumentCreate, DocumentRecord, Page
from mongoforge.repositories.documents import DocumentRepository


class IdempotencyConflict(RuntimeError):
    pass


class DocumentService:
    def __init__(self, repository: DocumentRepository) -> None:
        self._repository = repository

    async def create(self, payload: DocumentCreate, idempotency_key: str) -> DocumentRecord:
        async def operation() -> DocumentRecord:
            try:
                return await self._repository.create(payload, idempotency_key)
            except DuplicateKeyError as exc:
                raise IdempotencyConflict("The idempotency key is already in progress") from exc

        return await with_retry(operation)

    async def get(self, tenant_id: str, document_id: str) -> DocumentRecord | None:
        return await with_retry(lambda: self._repository.get(tenant_id, document_id))

    async def list(self, tenant_id: str, page_size: int, cursor: str | None) -> Page:
        return await with_retry(lambda: self._repository.list(tenant_id, page_size, cursor))
