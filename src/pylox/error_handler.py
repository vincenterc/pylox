from typing import ClassVar

from pylox.runtime_error import RuntimeErr
from pylox.token import Token
from pylox.token_type import TokenType


class ErrorHandler:
    had_error: ClassVar[bool] = False
    had_runtime_error: ClassVar[bool] = False

    @classmethod
    def error(cls, line: int, message: str) -> None:
        cls._report(line, "", message)

    @classmethod
    def parse_error(cls, token: Token, message: str) -> None:
        if token.type == TokenType.EOF:
            cls._report(token.line, " at end", message)
        else:
            cls._report(token.line, f" at '{token.lexeme}'", message)

    @classmethod
    def runtime_error(cls, error: RuntimeErr) -> None:
        print(f"{error}\n[line {error.token.line}]")
        cls.had_runtime_error = True

    @classmethod
    def _report(cls, line: int, where: str, message: str) -> None:
        print(f"[line {line}] Error{where}: {message}")
        cls.had_error = True
