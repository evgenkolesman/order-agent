from enum import Enum


class StatusAnswer(Enum):
    NOT_FOUND = "not found"
    ALREADY_SHIPPED = "already shipped"
    CANCELLED_RES = "cancelled"