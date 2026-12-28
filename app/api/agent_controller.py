from typing import Annotated

from fastapi import Body, APIRouter, Depends

from app.agent.agent import run_agent
from app.agent.answer import Answer
from app.api.dependency import order_service
from app.orders.order_service import OrderService

router = APIRouter(prefix="/agent")


@router.post("")
def ask(
    text: Annotated[str, Body(embed=True)],
    service: Annotated[OrderService, Depends(order_service)],
) -> Answer:
    return Answer(run_agent(text, service))