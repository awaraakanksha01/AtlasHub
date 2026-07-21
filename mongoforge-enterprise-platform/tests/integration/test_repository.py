import os

import pytest
from pymongo import AsyncMongoClient

from mongoforge.domain.models import DocumentCreate
from mongoforge.repositories.documents import MongoDocumentRepository


@pytest.mark.integration
@pytest.mark.asyncio
async def test_repository_round_trip() -> None:
    uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    database_name = os.getenv("MONGODB_DATABASE", "mongoforge_test")
    client = AsyncMongoClient(uri)
    database = client[database_name]
    await database.drop_collection("documents")
    await database.drop_collection("idempotency_keys")

    repository = MongoDocumentRepository(database)
    await repository.ensure_indexes()

    created = await repository.create(
        DocumentCreate(tenant_id="acme", title="Integration", content="MongoDB"),
        "integration-001",
    )
    loaded = await repository.get("acme", created.id)

    assert loaded is not None
    assert loaded.title == "Integration"
    await client.close()
