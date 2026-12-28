"""The migrations themselves, on the throwaway Postgres from conftest."""
from alembic import command
from sqlalchemy import func, select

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
