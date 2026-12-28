from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.routing import APIRouter

from app.api.dependency import order_service
from app.orders.order import Order, EMPTY
from app.orders.order_service import OrderService
from app.orders.status import Status
from app.orders.status_answer import StatusAnswer

router = APIRouter(prefix="/orders")
Service = Annotated[OrderService, Depends(order_service)]


@router.get("/{order_id}", response_model=Order)
def get_order(service: Service, order_id: int) -> Order:
    order = service.find_order(order_id)
    if order == EMPTY:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.post("/{order_id}/cancel", response_model=Order)
def cancel_order(service: Service, order_id: int) -> Order:
    match service.cancel_order(order_id):
        case StatusAnswer.ALREADY_SHIPPED:
            raise HTTPException(status_code=409, detail="Conflict order was shipped")
        case StatusAnswer.NOT_FOUND:
            raise HTTPException(status_code=404, detail="Order not found")
        case _:
            return service.find_order(order_id)
