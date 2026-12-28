"""Our own metrics. The HTTP ones are added in main.py by the instrumentator."""
from prometheus_client import Counter, Histogram

# how many times the model asked for each tool
TOOL_CALLS = Counter("agent_tool_calls", "Tools the model asked for", ["tool"])

# how long one call to the model takes, in seconds
LLM_SECONDS = Histogram("llm_request_seconds", "Time of one model call",
                        buckets=(0.25, 0.5, 1, 2, 5, 10, 30, 60))
