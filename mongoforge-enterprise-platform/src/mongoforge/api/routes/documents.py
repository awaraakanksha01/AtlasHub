from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status

from mongoforge.api.dependencies import document_service
from mongoforge.domain.models import DocumentCreate, DocumentRecord, Page
from mongoforge.services.documents import DocumentService, IdempotencyConflict

router = APIRouter(prefix="/v1/documents", tags=["documents"])


@router.post("", response_model=DocumentRecord, status_code=status.HTTP_201_CREATED)
async def create_document(
    payload: DocumentCreate,
    service: Annotated[DocumentService, Depends(document_service)],
    idempotency_key: Annotated[str, Header(min_length=8, max_length=128)],
) -> DocumentRecord:
    try:
        return await service.create(payload, idempotency_key)
    except IdempotencyConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/{document_id}", response_model=DocumentRecord)
async def get_document(
    document_id: str,
    tenant_id: Annotated[str, Query(min_length=2, max_length=64)],
    service: Annotated[DocumentService, Depends(document_service)],
) -> DocumentRecord:
    result = await service.get(tenant_id, document_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return result


@router.get("", response_model=Page)
async def list_documents(
    tenant_id: Annotated[str, Query(min_length=2, max_length=64)],
    service: Annotated[DocumentService, Depends(document_service)],
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: str | None = None,
) -> Page:
    return await service.list(tenant_id, page_size, cursor)
