import json
import logging

from app.agent import safety
from app.agent.llm import ask_model
from app.agent.tools import run_tool
from app.metrics import TOOL_CALLS
from app.orders.order_service import OrderService
from app.tool_call import ToolCall

SYSTEM = "You are an orders assistant. Reply briefly, in the user's language, using only tool results."
MAX_STEPS = 5
log = logging.getLogger(__name__)


def execute(call, service: OrderService, tag: str) -> dict:
    order_id = json.loads(call.function.arguments)["order_id"]
    result = run_tool(ToolCall(call.function.name, order_id), service)
    log.info("tool %s(%s) -> %s", call.function.name, order_id, result)
    TOOL_CALLS.labels(call.function.name).inc()
    return {"role": "tool", "tool_call_id": call.id, "content": safety.wrap(tag, result)}


def written_call(content: str | None) -> bool:
    """A tool call that came as plain text: the server now and then fails to read one. It is not an answer."""
    return (content or "").rstrip().endswith("</tool_call>")


def run_agent(text: str, service: OrderService) -> str:
    log.info("question: %s", text)
    tag = safety.boundary()
    messages = [{"role": "system", "content": safety.system_prompt(SYSTEM, tag)}, {"role": "user", "content": text}]
    for _ in range(MAX_STEPS):
        message = ask_model(messages)
        if not message.tool_calls:
            if written_call(message.content):  # costs a step, so it cannot go on forever
                log.warning("the model wrote a tool call as text, asking again")
                continue
            log.info("answer: %s", message.content)
            return message.content
        messages.append(message)
        messages += [execute(call, service, tag) for call in message.tool_calls]
    return "not enough steps"
