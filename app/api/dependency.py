from typing import Annotated, Iterator

from fastapi import Depends
from sqlalchemy.orm.session import Session

from app.db.session import SessionFactory
from app.orders.order_repository import OrderRepository
from app.orders.order_service import OrderService


def db_session() -> Iterator[Session]:
    with SessionFactory() as session:
        yield session


def order_repository(
        session: Annotated[Session, Depends(db_session)],
) -> OrderRepository:
    return OrderRepository(session)


def order_service(
        repository: Annotated[OrderRepository, Depends(order_repository)],
) -> OrderService:
    return OrderService(repository)
