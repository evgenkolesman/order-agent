import uvicorn
from fastapi import FastAPI

from app.api import order_controller
from app.config import settings

app = FastAPI()
app.include_router(order_controller.router)

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


if __name__ == "__main__":
    uvicorn.run(app, host=settings.host, port=settings.port)