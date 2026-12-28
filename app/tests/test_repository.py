from app.orders.order import EMPTY
from app.orders.order_repository import OrderRepository
from app.orders.status import Status


def test_find_existing():
    order = OrderRepository().find(1)
    assert order.item == "Keyboard"
    assert order.status == Status.NEW


def test_find_missing():
    assert OrderRepository().find(99) == EMPTY
