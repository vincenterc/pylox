from typing import TYPE_CHECKING, Final

from pylox.environment import Environment
from pylox.lox_callable import LoxCallable

if TYPE_CHECKING:
    from pylox.interpreter import Interpreter
    from pylox.stmt import Function


class LoxFunction(LoxCallable):
    _declaration: Final[Function]

    def __init__(self, declaration: Function):
        self._declaration = declaration

    def __str__(self) -> str:
        return f"<fn {self._declaration.name.lexeme}>"

    def arity(self) -> int:
        return len(self._declaration.params)

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        environment = Environment(interpreter.globals)
        for param, arg in zip(self._declaration.params, arguments):
            environment.define(param.lexeme, arg)

        interpreter.execute_block(self._declaration.body, environment)
        return None
