import asyncio
import random
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import TypeVar

from pymongo.errors import AutoReconnect, ConnectionFailure, NetworkTimeout, NotPrimaryError

T = TypeVar("T")
TRANSIENT_ERRORS = (AutoReconnect, ConnectionFailure, NetworkTimeout, NotPrimaryError)


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 4
    base_delay_seconds: float = 0.05
    max_delay_seconds: float = 1.0
    jitter_ratio: float = 0.2

    def delay_for(self, attempt: int) -> float:
        raw = min(self.base_delay_seconds * (2 ** (attempt - 1)), self.max_delay_seconds)
        jitter = raw * self.jitter_ratio
        return max(0.0, raw + random.uniform(-jitter, jitter))


async def with_retry(
    operation: Callable[[], Awaitable[T]],
    policy: RetryPolicy = RetryPolicy(),
    retryable: tuple[type[BaseException], ...] = TRANSIENT_ERRORS,
) -> T:
    last_error: BaseException | None = None
    for attempt in range(1, policy.max_attempts + 1):
        try:
            return await operation()
        except retryable as exc:
            last_error = exc
            if attempt == policy.max_attempts:
                break
            await asyncio.sleep(policy.delay_for(attempt))
    assert last_error is not None
    raise last_error
