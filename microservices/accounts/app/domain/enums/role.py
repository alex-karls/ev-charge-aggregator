from enum import Enum


class RoleName(str, Enum):
    consumer = "consumer"
    provider = "provider"
    operator = "operator"
