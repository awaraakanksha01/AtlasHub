from datetime import UTC, datetime
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

TenantId = Annotated[
    str,
    StringConstraints(min_length=2, max_length=64, pattern=r"^[a-z0-9_-]+$"),
]


class DocumentCreate(BaseModel):
    tenant_id: TenantId
    title: Annotated[str, StringConstraints(min_length=1, max_length=200)]
    content: Annotated[str, StringConstraints(min_length=1, max_length=100_000)]
    tags: list[str] = Field(default_factory=list, max_length=25)


class DocumentRecord(DocumentCreate):
    id: str
    version: int = 1
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Page(BaseModel):
    items: list[DocumentRecord]
    next_cursor: str | None = None
