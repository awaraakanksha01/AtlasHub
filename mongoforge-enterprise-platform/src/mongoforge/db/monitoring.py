from pymongo import monitoring

from mongoforge.metrics import MONGO_COMMAND_DURATION, MONGO_COMMANDS, MONGO_POOL_EVENTS


class CommandMetricsListener(monitoring.CommandListener):
    def started(self, event: monitoring.CommandStartedEvent) -> None:
        del event

    def succeeded(self, event: monitoring.CommandSucceededEvent) -> None:
        MONGO_COMMANDS.labels(event.command_name, "success").inc()
        MONGO_COMMAND_DURATION.labels(event.command_name).observe(
            event.duration_micros / 1_000_000
        )

    def failed(self, event: monitoring.CommandFailedEvent) -> None:
        MONGO_COMMANDS.labels(event.command_name, "failure").inc()
        MONGO_COMMAND_DURATION.labels(event.command_name).observe(
            event.duration_micros / 1_000_000
        )


class PoolMetricsListener(monitoring.ConnectionPoolListener):
    def pool_created(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("pool_created").inc()

    def pool_ready(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("pool_ready").inc()

    def pool_cleared(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("pool_cleared").inc()

    def pool_closed(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("pool_closed").inc()

    def connection_created(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("connection_created").inc()

    def connection_ready(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("connection_ready").inc()

    def connection_closed(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("connection_closed").inc()

    def connection_check_out_started(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("checkout_started").inc()

    def connection_check_out_failed(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("checkout_failed").inc()

    def connection_checked_out(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("checked_out").inc()

    def connection_checked_in(self, event) -> None:
        del event
        MONGO_POOL_EVENTS.labels("checked_in").inc()
