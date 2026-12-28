# order-agent

A small learning microservice: a REST API for orders, PostgreSQL behind it, and an LLM agent
that understands requests such as "cancel order 2" and acts on them.

## How it works

```
HTTP  ->  FastAPI router  ->  OrderService  ->  OrderRepository  ->  PostgreSQL
                                   ^
POST /agent  ->  agent loop  ->  tools
                     |
                     +->  LLM (any OpenAI-compatible server with tool calling)
```

The agent loop (`app/agent/agent.py`):

1. Send the user's text and the list of tools to the model.
2. If the model asks for a tool, run it through `OrderService` and send the result back.
3. Repeat until the model answers in plain text, at most 5 steps.

The model only chooses the tool. The business rules stay in the service: a shipped order
cannot be cancelled, whatever the model decides.

## Stack

Python 3.14, FastAPI, SQLAlchemy 2, Alembic, pydantic-settings, the `openai` client library,
pytest with Testcontainers, [uv](https://docs.astral.sh/uv/).

## API

| Method and path             | Result                                                            |
|-----------------------------|-------------------------------------------------------------------|
| `GET /orders/{id}`          | 200 with the order, 404 if there is none, 422 if id is not a number |
| `POST /orders/{id}/cancel`  | 200 with the cancelled order, 404, or 409 if it is already shipped  |
| `POST /agent`               | body `{"text": "where is order 1?"}`, answer `{"text": "..."}`      |

Order statuses: `new`, `shipped`, `cancelled`. Interactive documentation is at `/docs`.

## Running it

You need uv, a PostgreSQL server, an OpenAI-compatible model server (for `/agent`) and
Docker (for the tests).

1. Copy the settings file and fill it in. Every variable is required.

   ```sh
   cp .env.example .env
   ```

2. Create the database and the schema.

   ```sh
   psql -U postgres -c "create database orders_db"
   psql -U postgres -d orders_db -c "create schema orders_schema"
   ```

3. Install the dependencies, apply the migrations, start the server.

   ```sh
   uv sync
   uv run alembic upgrade head
   uv run main.py
   ```

The server does not reload by itself: restart it after changing the code.

## Migrations

| Version | What it does              |
|---------|---------------------------|
| `0001`  | creates the `orders` table |
| `0002`  | inserts 20 sample orders   |

```sh
uv run alembic current        # where the database is now
uv run alembic history        # all versions
uv run alembic downgrade -1   # undo the last one
```

A new one: change the model, then `uv run alembic revision --autogenerate -m "what changed"`,
read the generated file, and apply it.

## Tests

```sh
uv run pytest
```

The tests start their own PostgreSQL container, so your database is not touched.
`DOCKER_HOST` in `.env` tells them where Docker is.

## Layout

```
app/
  api/        HTTP routers and dependency wiring
  agent/      model call, tool descriptions, tools, agent loop
  orders/     domain object, entity, repository, service
  db/         SQLAlchemy base and session
  tests/      unit, API, migration and integration tests
  config.py   settings read from .env
migrations/   Alembic versions
main.py       application entry point
```

## Known issues

- `OrderRepository.remove` passes an id to `session.delete`, so `test_remove` fails.
  No endpoint uses it.

## License

[MIT](LICENSE)
