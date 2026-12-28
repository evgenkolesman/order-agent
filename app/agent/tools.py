from app.orders.order import EMPTY, Order
from app.orders.order_service import OrderService
from app.tool_call import ToolCall


def describe(order: Order) -> str:
    if order is EMPTY:
        return "заказ не найден"
    return f"{order.item}, {order.quantity} шт., статус {order.status.value}"


def run_tool(call: ToolCall, service: OrderService) -> str:
    match call.name:
        case "find_order":
            return describe(service.find_order(call.order_id))
        case "cancel_order":
            return service.cancel_order(call.order_id).value
        case _:
            return f"нет инструмента {call.name}"