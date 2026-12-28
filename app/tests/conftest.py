"""Shared fixtures: one Postgres container per run, clean tables per test."""
import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.schema import CreateSchema
from testcontainers.community.postgres import PostgresContainer

from app.config import settings
from app.db.base import Base
from app.orders.order_entity import OrderEntity
from app.orders.status import Status

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


def sample_orders() -> list[OrderEntity]:
    return [
        OrderEntity(id=1, item="Keyboard", quantity=10, status=Status.NEW),
        OrderEntity(id=2, item="Mouse", quantity=2, status=Status.NEW),
        OrderEntity(id=3, item="Monitor", quantity=100, status=Status.SHIPPED),
    ]


@pytest.fixture(scope="session")
def engine():
    os.environ.setdefault("DOCKER_HOST", settings.docker_host)
    with PostgresContainer("postgres:14.9", driver="psycopg") as postgres:
        engine = create_engine(postgres.get_connection_url())
        with engine.begin() as connection:
            connection.execute(CreateSchema(settings.database_schema))
        yield engine
        engine.dispose()


@pytest.fixture
def alembic_config(engine, monkeypatch):
    # migrations/env.py reads the address from settings: point it at the container
    url = engine.url.render_as_string(hide_password=False)
    monkeypatch.setattr(settings, "database_url", url)
    config = Config(str(ALEMBIC_INI))
    yield config
    command.downgrade(config, "base")


@pytest.fixture
def session_factory(engine):
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine)
    with factory.begin() as session:
        session.add_all(sample_orders())
    yield factory
    Base.metadata.drop_all(engine)


@pytest.fixture
def session(session_factory):
    with session_factory() as session:
        yield session
