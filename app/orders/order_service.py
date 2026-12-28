from app.orders.order import EMPTY, to_order
from app.orders.order_repository import OrderRepository
from app.orders.status import Status
from app.orders.status_answer import StatusAnswer


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository


    def find_order(self, order_id):
        order_entity = self._repository.find(order_id)
        if  order_entity is None:
            return EMPTY
        return to_order(order_entity)

    def cancel_order(self, order_id) -> StatusAnswer:
        search_order = self.find_order(order_id)
        if search_order == EMPTY:
            return StatusAnswer.NOT_FOUND
        if search_order.status == Status.SHIPPED:
            return StatusAnswer.ALREADY_SHIPPED
        self._repository.update_status(order_id, Status.CANCELLED)
        return StatusAnswer.CANCELLED_RES
