from sqlalchemy.orm.session import Session

from app.orders.order_entity import OrderEntity
from app.orders.status import Status


class OrderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def find(self, order_id: int) -> OrderEntity | None:
        entity = self.session.query(OrderEntity).filter_by(id=order_id).first()
        return entity

    def upsert(self, order: OrderEntity):
        self.session.merge(order)
        self.session.commit()

    def update_status(self, order_id: int, new_status: Status) -> OrderEntity | None:
        entity = self.find(order_id)
        if entity is None:
            return None
        entity.status = new_status
        self.session.merge(entity)
        self.session.commit()
        return entity

    def remove(self, order_id: int):
        self.session.delete(order_id)
        self.session.commit()
