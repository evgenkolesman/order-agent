import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.api.dependency import db_session
from app.orders.order_entity import OrderEntity
from app.orders.status import Status
from main import app


class TestOrdersWithRealDatabase:
    """Проверяет всю цепочку: HTTP -> сервис -> репозиторий -> Postgres.

    1. Поднимается временный Postgres в Docker (фикстура engine, один на прогон).
    2. Миграции создают в нём таблицу и 20 заказов, как на настоящем сервере.
    3. Приложение вызывается прямо из теста: сервер запускать не надо.
    4. После теста миграции откатываются. Твоя orders_db не участвует.
    """

    @pytest.fixture
    def database(self, alembic_config, engine):
        # то же, что `alembic upgrade head`, только в контейнер
        command.upgrade(alembic_config, "head")
        return sessionmaker(engine)

    @pytest.fixture
    def client(self, database):
        # подмена, как @MockBean: приложение берёт сессию из контейнера
        def container_session():
            with database() as session:
                yield session

        app.dependency_overrides[db_session] = container_session
        yield TestClient(app)
        app.dependency_overrides.clear()

    def test_returns_order_created_by_migration(self, client):
        response = client.get("/orders/1")
        assert response.status_code == 200
        assert response.json()["item"] == "Keyboard"

    def test_cancel_is_written_to_database(self, client, database):
        assert client.post("/orders/2/cancel").status_code == 200
        # читаем новой сессией, мимо приложения: статус правда в базе
        with database() as session:
            assert session.get(OrderEntity, 2).status == Status.CANCELLED

    def test_shipped_order_cannot_be_cancelled(self, client):
        assert client.post("/orders/3/cancel").status_code == 409
