from dataclasses import dataclass


@dataclass
class ToolCall:
    name: str
    order_id: int