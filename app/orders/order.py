from dataclasses import dataclass

from app.orders.status import Status

NOT_FOUND = "not found"


@dataclass
class Order:
    item: str
    quantity: int
    status: Status

EMPTY = Order("empty", -1, Status.CANCELLED)


