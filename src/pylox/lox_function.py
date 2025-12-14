from typing import TYPE_CHECKING, Final

from pylox.environment import Environment
from pylox.lox_callable import LoxCallable
from pylox.lox_instance import LoxInstance
from pylox.return_value import Return


if TYPE_CHECKING:
    from pylox.interpreter import Interpreter
    from pylox.stmt import Function


class LoxFunction(LoxCallable):
    _declaration: Final[Function]
    _closure: Final[Environment]

    def __init__(self, declaration: Function, closure: Environment):
        self._closure = closure
        self._declaration = declaration

    def bind(self, instance: LoxInstance) -> LoxFunction:
        environment = Environment(self._closure)
        environment.define("this", instance)
        return LoxFunction(self._declaration, environment)

    def __str__(self) -> str:
        return f"<fn {self._declaration.name.lexeme}>"

    def arity(self) -> int:
        return len(self._declaration.params)

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        environment = Environment(self._closure)
        for param, arg in zip(self._declaration.params, arguments):
            environment.define(param.lexeme, arg)

        try:
            interpreter.execute_block(self._declaration.body, environment)
        except Return as return_value:
            return return_value.value
        return None
