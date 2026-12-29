# Libraries / Библиотеки

Versions are in `pyproject.toml` and `uv.lock`. Add a library with `uv add <name>` (`uv add --dev <name>` for tests),
install everything with `uv sync`.

Версии записаны в `pyproject.toml` и `uv.lock`. Добавить библиотеку: `uv add <имя>` (`uv add --dev <имя>` для тестов),
поставить всё: `uv sync`.

## Application / Приложение

| Library | What it does | Что делает | Where / Где |
|---|---|---|---|
| `fastapi` | web framework: routes, request validation, API docs at `/docs` | веб-фреймворк: маршруты, проверка запросов, документация на `/docs` | `app/api`, `main.py` |
| `uvicorn` | server that runs the FastAPI application | сервер, который запускает приложение FastAPI | `main.py` |
| `sqlalchemy` | ORM and SQL toolkit | ORM, как Hibernate | `app/db`, `app/orders` |
| `alembic` | database migrations for SQLAlchemy | миграции схемы, как Liquibase | `migrations` |
| `psycopg[binary]` | PostgreSQL driver; SQLAlchemy uses it | драйвер PostgreSQL, через него работает SQLAlchemy | database URL |
| `pydantic-settings` | settings from the environment and `.env` into a typed class | настройки из окружения и `.env` в типизированный класс | `app/config.py` |
| `openai` | client for OpenAI-compatible APIs; here it talks to the local model | клиент OpenAI-совместимых API; здесь ходит к локальной модели | `app/agent/llm.py` |
| `prometheus-client` | own metrics: counters and histograms | свои метрики: счётчики и гистограммы | `app/metrics.py` |
| `prometheus-fastapi-instrumentator` | ready HTTP metrics and the `/metrics` endpoint | готовые HTTP-метрики и адрес `/metrics` | `main.py` |

## Tests / Тесты

| Library | What it does | Что делает | Where / Где |
|---|---|---|---|
| `pytest` | runs the tests | запускает тесты, как JUnit | `app/tests` |
| `httpx2` | HTTP client behind FastAPI's `TestClient` | HTTP-клиент, на котором работает `TestClient` | used by FastAPI |
| `testcontainers` | real PostgreSQL in Docker for tests | настоящий PostgreSQL в Docker для тестов | `app/tests/conftest.py` |

## Docker images / Образы

| Image | Purpose | Зачем |
|---|---|---|
| `python:3.14-slim` | base of the application image | основа образа приложения |
| `postgres:14.9` | database | база данных |
| `prom/prometheus:v3.2.1` | collects the metrics | собирает метрики |
| `grafana/grafana:11.5.2` | draws the dashboards | рисует графики |
