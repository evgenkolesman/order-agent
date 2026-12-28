import logging

import uvicorn
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.api import order_controller, agent_controller
from app.config import settings

# without this line our log.info(...) messages are not printed
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI()
app.include_router(order_controller.router)
app.include_router(agent_controller.router)
# GET /metrics for Prometheus; the scrapes themselves are not counted
Instrumentator(excluded_handlers=["/metrics"]).instrument(app).expose(app)

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


if __name__ == "__main__":
    uvicorn.run(app, host=settings.host, port=settings.port)