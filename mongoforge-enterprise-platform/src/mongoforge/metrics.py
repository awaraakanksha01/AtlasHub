from prometheus_client import Counter, Histogram

MONGO_COMMANDS = Counter(
    "mongoforge_mongo_commands_total",
    "MongoDB commands observed by command name and outcome",
    ["command", "outcome"],
)
MONGO_COMMAND_DURATION = Histogram(
    "mongoforge_mongo_command_duration_seconds",
    "MongoDB command latency",
    ["command"],
)
MONGO_POOL_EVENTS = Counter(
    "mongoforge_mongo_pool_events_total",
    "MongoDB connection-pool events",
    ["event"],
)
API_REQUESTS = Counter(
    "mongoforge_api_requests_total",
    "API requests",
    ["method", "path", "status"],
)
