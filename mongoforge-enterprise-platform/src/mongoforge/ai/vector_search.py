from typing import Any, Protocol, Sequence

from mongoforge.domain.models import DocumentRecord


class Embedder(Protocol):
    async def embed_query(self, text: str) -> Sequence[float]: ...


class VectorSearchService:
    def __init__(self, collection: Any, embedder: Embedder, index_name: str) -> None:
        self._collection = collection
        self._embedder = embedder
        self._index_name = index_name

    async def search(
        self,
        tenant_id: str,
        query: str,
        limit: int = 5,
    ) -> list[DocumentRecord]:
        vector = list(await self._embedder.embed_query(query))
        pipeline = [
            {
                "$vectorSearch": {
                    "index": self._index_name,
                    "path": "embedding",
                    "queryVector": vector,
                    "numCandidates": max(limit * 20, 100),
                    "limit": limit,
                    "filter": {"tenant_id": tenant_id},
                }
            },
            {
                "$project": {
                    "tenant_id": 1,
                    "title": 1,
                    "content": 1,
                    "tags": 1,
                    "version": 1,
                    "created_at": 1,
                    "updated_at": 1,
                }
            },
        ]
        results: list[DocumentRecord] = []
        async for row in self._collection.aggregate(pipeline):
            row["id"] = str(row.pop("_id"))
            results.append(DocumentRecord.model_validate(row))
        return results
