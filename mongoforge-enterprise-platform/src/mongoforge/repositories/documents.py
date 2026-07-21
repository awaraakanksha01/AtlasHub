from abc import ABC, abstractmethod
from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from mongoforge.domain.models import DocumentCreate, DocumentRecord, Page


class DocumentRepository(ABC):
    @abstractmethod
    async def create(self, payload: DocumentCreate, idempotency_key: str) -> DocumentRecord: ...

    @abstractmethod
    async def get(self, tenant_id: str, document_id: str) -> DocumentRecord | None: ...

    @abstractmethod
    async def list(self, tenant_id: str, page_size: int, cursor: str | None) -> Page: ...


class MongoDocumentRepository(DocumentRepository):
    def __init__(self, database: AsyncDatabase[dict[str, Any]]) -> None:
        self._documents: AsyncCollection[dict[str, Any]] = database["documents"]
        self._idempotency: AsyncCollection[dict[str, Any]] = database["idempotency_keys"]

    async def ensure_indexes(self) -> None:
        await self._documents.create_index(
            [("tenant_id", ASCENDING), ("created_at", DESCENDING), ("_id", DESCENDING)],
            name="tenant_created_id",
        )
        await self._documents.create_index(
            [("tenant_id", ASCENDING), ("tags", ASCENDING)],
            name="tenant_tags",
        )
        await self._idempotency.create_index(
            [("tenant_id", ASCENDING), ("key", ASCENDING)],
            unique=True,
            name="tenant_idempotency_key",
        )

    async def create(self, payload: DocumentCreate, idempotency_key: str) -> DocumentRecord:
        now = datetime.now(UTC)
        marker = {
            "tenant_id": payload.tenant_id,
            "key": idempotency_key,
            "created_at": now,
        }
        try:
            await self._idempotency.insert_one(marker)
        except DuplicateKeyError:
            existing = await self._idempotency.find_one(
                {"tenant_id": payload.tenant_id, "key": idempotency_key}
            )
            if existing and existing.get("document_id"):
                found = await self.get(payload.tenant_id, str(existing["document_id"]))
                if found:
                    return found
            raise

        data = payload.model_dump()
        data.update({"version": 1, "created_at": now, "updated_at": now})
        result = await self._documents.insert_one(data)
        await self._idempotency.find_one_and_update(
            {"tenant_id": payload.tenant_id, "key": idempotency_key},
            {"$set": {"document_id": result.inserted_id}},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_model({**data, "_id": result.inserted_id})

    async def get(self, tenant_id: str, document_id: str) -> DocumentRecord | None:
        if not ObjectId.is_valid(document_id):
            return None
        doc = await self._documents.find_one(
            {"_id": ObjectId(document_id), "tenant_id": tenant_id}
        )
        return self._to_model(doc) if doc else None

    async def list(self, tenant_id: str, page_size: int, cursor: str | None) -> Page:
        query: dict[str, Any] = {"tenant_id": tenant_id}
        if cursor and ObjectId.is_valid(cursor):
            query["_id"] = {"$lt": ObjectId(cursor)}
        cursor_obj = self._documents.find(query).sort([("_id", DESCENDING)]).limit(page_size + 1)
        rows = [row async for row in cursor_obj]
        has_more = len(rows) > page_size
        rows = rows[:page_size]
        next_cursor = str(rows[-1]["_id"]) if has_more and rows else None
        return Page(items=[self._to_model(row) for row in rows], next_cursor=next_cursor)

    @staticmethod
    def _to_model(document: dict[str, Any]) -> DocumentRecord:
        payload = {**document, "id": str(document["_id"])}
        payload.pop("_id", None)
        return DocumentRecord.model_validate(payload)
