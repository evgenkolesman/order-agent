"""The migrations themselves, on the throwaway Postgres from conftest."""
from alembic import command
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.orders.order_entity import OrderEntity


def count_orders(engine) -> int:
    with engine.connect() as connection:
        return connection.scalar(select(func.count()).select_from(OrderEntity))


def test_version_1_creates_empty_table(alembic_config, engine):
    command.upgrade(alembic_config, "0001")
    assert count_orders(engine) == 0


def test_version_2_adds_sample_orders(alembic_config, engine):
    command.upgrade(alembic_config, "head")
    assert count_orders(engine) == 20


def test_downgrade_and_upgrade_again(alembic_config, engine):
    command.upgrade(alembic_config, "head")
    command.downgrade(alembic_config, "base")
    command.upgrade(alembic_config, "head")
    assert count_orders(engine) == 20


def test_models_match_migrations(alembic_config):
    command.upgrade(alembic_config, "head")
    command.check(alembic_config)  # raises if a model has no migration


def test_upgrade_keeps_data_written_by_users(alembic_config, engine):
    """The sample orders are tidy, real data is not: every migration after the first has to cope with it."""
    command.upgrade(alembic_config, "0001")  # the table as it was first made
    awkward = [("Keyboard", 1), ("Keyboard", 1), ("", 0), ("x" * 1000, 2147483647)]
    insert = text("INSERT INTO orders_schema.orders (item, quantity, status) "
                  "VALUES (:item, :quantity, 'NEW') RETURNING id")
    with engine.begin() as connection:
        ids = [connection.scalar(insert, {"item": item, "quantity": quantity}) for item, quantity in awkward]

    command.upgrade(alembic_config, "head")

    with Session(engine) as session:  # read with the models of today
        orders = [session.get(OrderEntity, order_id) for order_id in ids]
        assert [(order.item, order.quantity) for order in orders] == awkward
