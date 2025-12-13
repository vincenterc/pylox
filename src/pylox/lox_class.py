from typing import TYPE_CHECKING, Final

from pylox.lox_callable import LoxCallable
from pylox.lox_function import LoxFunction
from pylox.lox_instance import LoxInstance


if TYPE_CHECKING:
    from pylox.interpreter import Interpreter


class LoxClass(LoxCallable):
    name: Final[str]
    _methods: Final[dict[str, LoxFunction]]

    def __init__(self, name: str, methods: dict[str, LoxFunction]):
        self.name = name
        self._methods = methods

    def find_method(self, name: str) -> LoxFunction | None:
        return self._methods.get(name)

    def __str__(self) -> str:
        return self.name

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        return LoxInstance(self)

    def arity(self) -> int:
        return 0
