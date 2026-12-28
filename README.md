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

## Run everything with Docker Compose

You need Docker with Compose and, for `/agent`, an OpenAI-compatible model server.

```sh
cp .env.example .env          # set LLM_BASE_URL and LLM_MODEL for your model
docker compose up -d --build
```

Compose starts the database, applies the migrations, then starts the application,
Prometheus and Grafana.

| What                | Address                                                      |
|---------------------|--------------------------------------------------------------|
| API and Swagger UI  | http://localhost:8930/docs                                   |
| Metrics             | http://localhost:8930/metrics                                |
| Prometheus          | http://localhost:9091                                        |
| Grafana             | http://localhost:3001 (`admin` / `admin`), dashboard is home |
| PostgreSQL          | `localhost:5440`                                             |

```sh
docker compose logs -f app    # what the agent is doing
docker compose down           # stop, keep the data
docker compose down -v        # stop and delete the database
```

The database password is set when the volume is created. If you change it later,
`migrate` fails with "password authentication failed": run `docker compose down -v`.

With Docker inside WSL, run these commands through `wsl` from the project folder, and if
`localhost` does not answer, use the WSL IP address.

## Logs and metrics

The log shows each question, each tool call with its result, the request to the model and
the answer.

`/metrics` has the usual HTTP metrics plus two of our own: `agent_tool_calls_total` (by tool)
and `llm_request_seconds` (time of one model call). The Grafana dashboard is in
`docker/grafana/dashboards/orders.json`.

## Running it without Docker

You need uv, a PostgreSQL server, an OpenAI-compatible model server (for `/agent`) and
Docker (for the tests).

1. Copy the settings file and point `DATABASE_URL` at your server. Every variable is required.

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

## CI/CD

`.github/workflows/ci.yml` runs on every pull request and every push to `master`:

- `test`: all tests, including migrations and integration tests on PostgreSQL containers
  started by Testcontainers;
- `compose`: builds the image, starts the whole Docker Compose stack, asks the application for
  an order and checks Prometheus and Grafana. `/agent` is not called: there is no model in CI;
- `image`: only on `master` and only when both are green, publishes the image to GitHub
  Container Registry as `ghcr.io/<owner>/order-agent`, tagged `latest` and with the commit hash.

No secrets have to be set up: the workflow uses the token GitHub gives it.

## Layout

```
app/
  api/        HTTP routers and dependency wiring
  agent/      model call, tool descriptions, tools, agent loop
  orders/     domain object, entity, repository, service
  db/         SQLAlchemy base and session
  tests/      unit, API, agent, migration and integration tests
  config.py   settings read from .env
  metrics.py  our own Prometheus metrics
migrations/   Alembic versions
docker/       database init script, Prometheus and Grafana settings
main.py       application entry point
Dockerfile, compose.yaml
```

## Known issues

- `OrderRepository.remove` passes an id to `session.delete`, so it does not work. No endpoint
  uses it; `test_remove` is marked as an expected failure.

## License

[MIT](LICENSE)
