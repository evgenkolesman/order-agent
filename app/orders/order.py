from dataclasses import dataclass

from app.orders.order_entity import OrderEntity
from app.orders.status import Status

NOT_FOUND = "not found"


def to_order(order_entity: OrderEntity) -> Order:
    return Order(order_entity.item, order_entity.quantity, order_entity.status)

@dataclass
class Order:
    item: str
    quantity: int
    status: Status


EMPTY = Order("empty", -1, Status.CANCELLED)

