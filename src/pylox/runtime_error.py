from typing import Final
from pylox.token import Token


class RuntimeErr(RuntimeError):
    token: Final[Token]

    def __init__(self, token: Token, message: str):
        super().__init__(message)
        self.token = token
