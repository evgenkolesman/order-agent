def spec(name: str, description: str) -> dict:
    order_id = {"type": "integer", "description": "order number"}
    parameters = {"type": "object", "properties": {"order_id": order_id}, "required": ["order_id"]}
    function = {"name": name, "description": description, "parameters": parameters}
    return {"type": "function", "function": function}


TOOLS = [spec("find_order", "Show an order by its number"),
         spec("cancel_order", "Cancel an order by its number, only when the user asks for it")]