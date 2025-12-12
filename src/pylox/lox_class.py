from typing import TYPE_CHECKING, Final

from pylox.lox_callable import LoxCallable
from pylox.lox_instance import LoxInstance


if TYPE_CHECKING:
    from pylox.interpreter import Interpreter


class LoxClass(LoxCallable):
    name: Final[str]

    def __init__(self, name: str):
        self.name = name

    def __str__(self) -> str:
        return self.name

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        return LoxInstance(self)

    def arity(self) -> int:
        return 0
