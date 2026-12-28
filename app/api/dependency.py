from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.orders.order_repository import OrderRepository
from app.orders.order_service import OrderService


@lru_cache
def order_repository() -> OrderRepository:
    return OrderRepository()


def order_service(
    repository: Annotated[OrderRepository, Depends(order_repository)],
) -> OrderService:
    return OrderService(repository)