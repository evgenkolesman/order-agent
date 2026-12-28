from app.orders.order import EMPTY
from app.orders.order_repository import OrderRepository
from app.orders.status import Status
from app.orders.status_answer import StatusAnswer


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository


    def find_order(self, order_id):
        return self._repository.find(order_id)

    def cancel_order(self, order_id) -> StatusAnswer:
        search_order = self.find_order(order_id)
        if search_order == EMPTY:
            return StatusAnswer.NOT_FOUND
        if search_order.status == Status.SHIPPED:
            return StatusAnswer.ALREADY_SHIPPED
        search_order.status = Status.CANCELLED
        return StatusAnswer.CANCELLED_RES
