import pytest
from pymongo.errors import AutoReconnect

from mongoforge.db.retry import RetryPolicy, with_retry


@pytest.mark.asyncio
async def test_retries_transient_failure_until_success() -> None:
    calls = 0

    async def operation() -> str:
        nonlocal calls
        calls += 1
        if calls < 3:
            raise AutoReconnect("temporary")
        return "ok"

    result = await with_retry(
        operation,
        RetryPolicy(max_attempts=3, base_delay_seconds=0, max_delay_seconds=0),
    )

    assert result == "ok"
    assert calls == 3


@pytest.mark.asyncio
async def test_does_not_retry_non_transient_error() -> None:
    calls = 0

    async def operation() -> str:
        nonlocal calls
        calls += 1
        raise ValueError("invalid input")

    with pytest.raises(ValueError):
        await with_retry(operation)

    assert calls == 1
