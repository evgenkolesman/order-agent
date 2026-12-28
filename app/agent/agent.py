import json
import logging

from app.agent.llm import ask_model
from app.agent.tools import run_tool
from app.metrics import TOOL_CALLS
from app.orders.order_service import OrderService
from app.tool_call import ToolCall

SYSTEM = "Ты помощник по заказам. Отвечай коротко и только по данным инструментов."
MAX_STEPS = 5
log = logging.getLogger(__name__)


def execute(call, service: OrderService) -> dict:
    order_id = json.loads(call.function.arguments)["order_id"]
    result = run_tool(ToolCall(call.function.name, order_id), service)
    log.info("tool %s(%s) -> %s", call.function.name, order_id, result)
    TOOL_CALLS.labels(call.function.name).inc()
    return {"role": "tool", "tool_call_id": call.id, "content": result}


def run_agent(text: str, service: OrderService) -> str:
    log.info("question: %s", text)
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]
    for _ in range(MAX_STEPS):
        message = ask_model(messages)
        if not message.tool_calls:
            log.info("answer: %s", message.content)
            return message.content
        messages.append(message)
        messages += [execute(call, service) for call in message.tool_calls]
    return "не получилось за отведённые шаги"