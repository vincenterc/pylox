from typing import TYPE_CHECKING, Final

from pylox.lox_callable import LoxCallable
from pylox.lox_function import LoxFunction
from pylox.lox_instance import LoxInstance


if TYPE_CHECKING:
    from pylox.interpreter import Interpreter


class LoxClass(LoxCallable):
    name: Final[str]
    superclass: Final[LoxClass | None]
    _methods: Final[dict[str, LoxFunction]]

    def __init__(
        self, name: str, superclass: LoxClass | None, methods: dict[str, LoxFunction]
    ):
        self.superclass = superclass
        self.name = name
        self._methods = methods

    def find_method(self, name: str) -> LoxFunction | None:
        if name in self._methods:
            return self._methods.get(name)

        if self.superclass is not None:
            return self.superclass.find_method(name)

        return None

    def __str__(self) -> str:
        return self.name

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        instance = LoxInstance(self)
        initializer = self.find_method("init")
        if initializer is not None:
            initializer.bind(instance).call(interpreter, arguments)

        return instance

    def arity(self) -> int:
        initiailizer = self.find_method("init")
        if initiailizer is None:
            return 0
        return initiailizer.arity()
