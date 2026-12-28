"""sample orders

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-28 12:39:13.254122

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0002'
down_revision: Union[str, Sequence[str], None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


orders = sa.table(
    "orders",
    sa.column("item"),
    sa.column("quantity"),
    sa.column("status"),
    schema="orders_schema",
)

# The database keeps enum NAMES. No ids: Postgres numbers the rows itself.
ROWS = [
    ("Keyboard", 10, "NEW"), ("Mouse", 2, "NEW"), ("Monitor", 100, "SHIPPED"),
    ("Laptop", 1, "NEW"), ("Webcam", 4, "CANCELLED"), ("Headset", 6, "SHIPPED"),
    ("Dock", 3, "NEW"), ("Cable", 50, "SHIPPED"), ("Charger", 15, "NEW"),
    ("Speaker", 2, "CANCELLED"), ("Microphone", 5, "NEW"), ("Tablet", 1, "SHIPPED"),
    ("Printer", 2, "NEW"), ("Scanner", 1, "CANCELLED"), ("Router", 8, "SHIPPED"),
    ("Switch", 4, "NEW"), ("SSD", 20, "NEW"), ("RAM", 32, "SHIPPED"),
    ("Chair", 7, "CANCELLED"), ("Desk", 5, "NEW"),
]


def upgrade() -> None:
    names = ("item", "quantity", "status")
    op.bulk_insert(orders, [dict(zip(names, row)) for row in ROWS])


def downgrade() -> None:
    items = [item for item, _, _ in ROWS]
    op.execute(orders.delete().where(orders.c.item.in_(items)))
