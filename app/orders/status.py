from enum import Enum


class Status(Enum):
    NEW = "new"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"