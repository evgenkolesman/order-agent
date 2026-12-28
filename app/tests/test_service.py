import pytest

from app.orders.order_repository import OrderRepository
from app.orders.order_service import OrderService
from app.orders.status import Status
from app.orders.status_answer import StatusAnswer


@pytest.fixture
def service(session) -> OrderService:
    return OrderService(OrderRepository(session))


def test_cancel_new(service):
    assert service.cancel_order(1) == StatusAnswer.CANCELLED_RES
    assert service.find_order(1).status == Status.CANCELLED


def test_cancel_shipped(service):
    assert service.cancel_order(3) == StatusAnswer.ALREADY_SHIPPED
    assert service.find_order(3).status == Status.SHIPPED


def test_cancel_missing(service):
    assert service.cancel_order(99) == StatusAnswer.NOT_FOUND