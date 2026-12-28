def spec(name: str, description: str) -> dict:
    order_id = {"type": "integer", "description": "номер заказа"}
    parameters = {"type": "object", "properties": {"order_id": order_id}, "required": ["order_id"]}
    function = {"name": name, "description": description, "parameters": parameters}
    return {"type": "function", "function": function}


TOOLS = [spec("find_order", "Показать заказ по номеру"),
         spec("cancel_order", "Отменить заказ по номеру")]