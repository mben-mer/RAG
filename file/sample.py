"""Sample module used to test the Python chunker.

It is never imported: it only contains tricky cases for the chunker.
"""

import os
from typing import List

MAX_LORAS = 8


# Loads a LoRA adapter from disk.
def load_lora(path: str) -> str:
    # check the path first
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    return path


@staticmethod
@property
def decorated() -> int:
    return 1


async def fetch(url: str) -> str:
    return url


class LoRAManager:
    """Keeps track of loaded LoRA adapters."""

    max_loras = MAX_LORAS

    def __init__(self) -> None:
        self.loras: List[str] = []

    @property
    def count(self) -> int:
        return len(self.loras)

    def add(self, lora: str) -> None:
        def _check(name: str) -> bool:
            return bool(name)

        if _check(lora):
            self.loras.append(lora)


def long_function() -> int:
    total = 0
    total += 1
    total += 2
    total += 3
    total += 4

    total += 5
    total += 6
    total += 7
    total += 8

    total += 9
    total += 10
    total += 11
    total += 12

    total += 13
    total += 14
    total += 15
    total += 16
    return total


if __name__ == "__main__":
    print(load_lora("adapter"))
