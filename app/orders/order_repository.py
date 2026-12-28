from app.orders.order import Order, EMPTY
from app.orders.status import Status


class OrderRepository:
    def __init__(self) -> None:
        self._orders: dict[int, Order] = {
            1: Order("Keyboard", 10, Status.NEW),
            2: Order("Mouse", 2, Status.NEW),
            3: Order("Monitor", 100, Status.SHIPPED),
        }

    def find(self, order_id: int) -> Order | None:
        return self._orders.get(order_id, EMPTY)