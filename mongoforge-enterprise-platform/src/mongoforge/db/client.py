from types import TracebackType
from typing import Any, Self

from pymongo import AsyncMongoClient
from pymongo.server_api import ServerApi

from mongoforge.config import Settings
from mongoforge.db.monitoring import CommandMetricsListener, PoolMetricsListener


class MongoClientManager:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self.client: AsyncMongoClient[dict[str, Any]] | None = None

    async def __aenter__(self) -> Self:
        self.client = AsyncMongoClient(
            self._settings.mongodb_uri,
            appname=self._settings.mongodb_app_name,
            maxPoolSize=self._settings.mongodb_max_pool_size,
            minPoolSize=self._settings.mongodb_min_pool_size,
            serverSelectionTimeoutMS=self._settings.mongodb_server_selection_timeout_ms,
            connectTimeoutMS=self._settings.mongodb_connect_timeout_ms,
            retryReads=True,
            retryWrites=True,
            server_api=ServerApi("1"),
            event_listeners=[CommandMetricsListener(), PoolMetricsListener()],
        )
        await self.client.admin.command("ping")
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc_type, exc, traceback
        if self.client is not None:
            await self.client.close()

    def database(self):
        if self.client is None:
            raise RuntimeError("MongoClientManager has not been started")
        return self.client[self._settings.mongodb_database]
