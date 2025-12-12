from typing import Final


class LoxClass:
    name: Final[str]

    def __init__(self, name: str):
        self.name = name

    def __str__(self) -> str:
        return self.name
