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
