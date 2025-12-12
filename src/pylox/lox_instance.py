from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from pylox.lox_class import LoxClass


class LoxInstance:
    _klass: LoxClass

    def __init__(self, klass: LoxClass):
        self._klass = klass

    def __str__(self) -> str:
        return f"{self._klass.name} instasnce"
