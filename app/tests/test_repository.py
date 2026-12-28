import pytest

from app.orders.order_repository import OrderRepository
from app.orders.status import Status


def test_find_existing(session):
    order = OrderRepository(session).find(1)
    assert order.item == "Keyboard"
    assert order.status == Status.NEW


def test_find_missing(session):
    assert OrderRepository(session).find(99) is None


def test_update_status_is_committed(session_factory):
    with session_factory() as session:
        OrderRepository(session).update_status(1, Status.CANCELLED)
    with session_factory() as session:
        assert OrderRepository(session).find(1).status == Status.CANCELLED


# known bug: remove() passes an id to session.delete. After the fix delete this mark.
@pytest.mark.xfail(strict=True, reason="OrderRepository.remove is not fixed yet")
def test_remove(session):
    repository = OrderRepository(session)
    repository.remove(1)
    assert repository.find(1) is None
