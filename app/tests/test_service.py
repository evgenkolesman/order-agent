import pytest

from app.orders.order_repository import OrderRepository
from app.orders.order_service import OrderService
from app.orders.status import Status


@pytest.fixture
def service() -> OrderService:
    return OrderService(OrderRepository())


def test_cancel_new(service):
    assert service.cancel_order(1) == "cancelled"
    assert service.find_order(1).status == Status.CANCELLED


def test_cancel_shipped(service):
    assert service.cancel_order(3) == "already shipped"
    assert service.find_order(3).status == Status.SHIPPED


def test_cancel_missing(service):
    assert service.cancel_order(99) == "not found"