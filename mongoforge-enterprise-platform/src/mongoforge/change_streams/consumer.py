from collections.abc import Awaitable, Callable
from typing import Any

from pymongo.asynchronous.collection import AsyncCollection

EventHandler = Callable[[dict[str, Any]], Awaitable[None]]


class ChangeStreamConsumer:
    def __init__(
        self,
        source: AsyncCollection[dict[str, Any]],
        checkpoints: AsyncCollection[dict[str, Any]],
        consumer_name: str,
    ) -> None:
        self._source = source
        self._checkpoints = checkpoints
        self._consumer_name = consumer_name

    async def run(self, handler: EventHandler) -> None:
        checkpoint = await self._checkpoints.find_one({"_id": self._consumer_name})
        kwargs: dict[str, Any] = {"full_document": "updateLookup"}
        if checkpoint and checkpoint.get("resume_token"):
            kwargs["resume_after"] = checkpoint["resume_token"]

        async with self._source.watch(**kwargs) as stream:
            async for event in stream:
                await handler(event)
                await self._checkpoints.update_one(
                    {"_id": self._consumer_name},
                    {"$set": {"resume_token": event["_id"]}},
                    upsert=True,
                )
