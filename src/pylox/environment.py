from typing import Final, cast

from pylox.runtime_error import RuntimeErr
from pylox.token import Token


class Environment:
    enclosing: Final[Environment | None]
    _values: Final[dict[str, object]]

    def __init__(self, enclosing: Environment | None = None) -> None:
        self.enclosing = enclosing
        self._values = {}

    def get(self, name: Token) -> object:
        if name.lexeme in self._values:
            return self._values.get(name.lexeme)

        if self.enclosing is not None:
            return self.enclosing.get(name)

        raise RuntimeErr(name, "Undefined variable '" + name.lexeme + "'.")

    def assign(self, name: Token, value: object) -> None:
        if name.lexeme in self._values:
            self._values[name.lexeme] = value
            return

        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return

        raise RuntimeErr(name, f"Undefined variable '{name.lexeme}'.")

    def define(self, name: str, value: object) -> None:
        self._values[name] = value

    def ancestor(self, distance: int) -> Environment:
        environment = self
        for i in range(distance):
            environment = cast(Environment, environment.enclosing)

        return environment

    def get_at(self, distance: int, name: str) -> object:
        return self.ancestor(distance)._values.get(name)

    def assign_at(self, distance: int, name: Token, value: object) -> None:
        self.ancestor(distance)._values[name.lexeme] = value
