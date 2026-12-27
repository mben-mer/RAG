# Demo license header

import os

LIMIT = 8


# Loads one adapter.
def load_adapter(path: str) -> str:
    return os.path.abspath(path)


class AdapterManager:
    """Keeps track of loaded adapters."""

    limit = LIMIT

    def __init__(self) -> None:
        self.names: list[str] = []

    # Number of adapters.
    @property
    def count(self) -> int:
        return len(self.names)

    async def refresh(self) -> None:
        first = "step one"
        second = "step two"
        third = "step three"
        self.names.append(first)

        self.names.append(second)
        self.names.append(third)
        self.names.sort()
        self.names.reverse()


class Small:
    value = 1
