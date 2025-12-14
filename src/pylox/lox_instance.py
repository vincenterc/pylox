from typing import TYPE_CHECKING, Final

from pylox.runtime_error import RuntimeErr
from pylox.token import Token


if TYPE_CHECKING:
    from pylox.lox_class import LoxClass


class LoxInstance:
    _klass: LoxClass
    _fields: Final[dict[str, object]]

    def __init__(self, klass: LoxClass):
        self._klass = klass
        self._fields = {}

    def get(self, name: Token) -> object:
        if name.lexeme in self._fields:
            return self._fields.get(name.lexeme)

        method = self._klass.find_method(name.lexeme)
        if method is not None:
            return method.bind(self)

        raise RuntimeErr(name, f"Undefined property '{name.lexeme}'.")

    def set(self, name: Token, value: object) -> None:
        self._fields[name.lexeme] = value

    def __str__(self) -> str:
        return f"{self._klass.name} instasnce"
