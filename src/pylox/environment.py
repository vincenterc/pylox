from typing import Final

from pylox.runtime_error import RuntimeErr
from pylox.token import Token


class Environment:
    _values: Final[dict[str, object]]

    def __init__(self) -> None:
        self._values = {}

    def get(self, name: Token) -> object:
        if name.lexeme in self._values:
            return self._values.get(name.lexeme)

        raise RuntimeErr(name, "Undefined variable '" + name.lexeme + "'.")

    def define(self, name: str, value: object) -> None:
        self._values[name] = value
