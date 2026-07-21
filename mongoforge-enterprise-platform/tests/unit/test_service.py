from datetime import UTC, datetime

import pytest

from mongoforge.domain.models import DocumentCreate, DocumentRecord, Page
from mongoforge.repositories.documents import DocumentRepository
from mongoforge.services.documents import DocumentService


class FakeRepository(DocumentRepository):
    async def create(self, payload: DocumentCreate, idempotency_key: str) -> DocumentRecord:
        assert idempotency_key
        return DocumentRecord(
            id="507f1f77bcf86cd799439011",
            **payload.model_dump(),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )

    async def get(self, tenant_id: str, document_id: str) -> DocumentRecord | None:
        del tenant_id, document_id
        return None

    async def list(self, tenant_id: str, page_size: int, cursor: str | None) -> Page:
        del tenant_id, page_size, cursor
        return Page(items=[])


@pytest.mark.asyncio
async def test_service_creates_document() -> None:
    service = DocumentService(FakeRepository())
    result = await service.create(
        DocumentCreate(tenant_id="acme", title="Title", content="Body"),
        "request-123",
    )
    assert result.id == "507f1f77bcf86cd799439011"
