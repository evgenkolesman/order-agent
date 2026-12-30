import json
from types import SimpleNamespace

from app.agent import agent
from app.orders.order_repository import OrderRepository
from app.orders.order_service import OrderService


def model_reply(content=None, tool=None, order_id=None):
    """Builds what the real model would send back."""
    if tool is None:
        return SimpleNamespace(content=content, tool_calls=None)
    function = SimpleNamespace(name=tool, arguments=json.dumps({"order_id": order_id}))
    return SimpleNamespace(content=None, tool_calls=[SimpleNamespace(id="1", function=function)])


def test_agent_runs_the_tool_the_model_asked_for(session, monkeypatch):
    replies = iter([model_reply(tool="cancel_order", order_id=2), model_reply("Отменил")])
    # the real model answers differently every time, so the test replaces it
    monkeypatch.setattr(agent, "ask_model", lambda messages: next(replies))
    service = OrderService(OrderRepository(session))

    assert agent.run_agent("отмени заказ 2", service) == "Отменил"
    assert service.find_order(2).status.value == "cancelled"


def test_tool_results_are_marked_as_untrusted(session, monkeypatch):
    seen = []
    replies = iter([model_reply(tool="find_order", order_id=1), model_reply("Keyboard")])

    def model(messages):
        seen.append(list(messages))
        return next(replies)

    monkeypatch.setattr(agent, "ask_model", model)

    agent.run_agent("что в заказе 1?", OrderService(OrderRepository(session)))

    system, result = seen[1][0]["content"], seen[1][-1]["content"]
    tag = result.splitlines()[0].strip("<>")
    assert tag.startswith("untrusted-")
    assert result.endswith(f"\n</{tag}>")
    assert f"<{tag}>" in system


# what the local model really sends now and then instead of a structured call
WRITTEN_CALL = "<tool_call>\n<function=find_order>\n</function>\n</tool_call>"


def test_a_tool_call_written_as_text_is_asked_again(session, monkeypatch):
    replies = iter([model_reply(WRITTEN_CALL), model_reply("вот он")])
    monkeypatch.setattr(agent, "ask_model", lambda messages: next(replies))

    assert agent.run_agent("что в заказе 1?", OrderService(OrderRepository(session))) == "вот он"

