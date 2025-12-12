import pathlib
import sys
from typing import Final

from pylox.error_handler import ErrorHandler
from pylox.interpreter import Interpreter
from pylox.parser import Parser
from pylox.resolver import Resolver
from pylox.scanner import Scanner


_interpreter: Final = Interpreter()


def main() -> None:
    args = sys.argv[1:]
    if len(args) > 1:
        print("Usage: pylox [script]")
        sys.exit(64)
    elif len(args) == 1:
        _run_file(pathlib.Path(args[0]))
    else:
        _run_prompt()


def _run_file(path: pathlib.Path) -> None:
    with path.open(mode="r") as f:
        _run(f.read())

    if ErrorHandler.had_error:
        sys.exit(65)
    if ErrorHandler.had_runtime_error:
        sys.exit(70)


def _run_prompt() -> None:
    try:
        while True:
            line = input("> ")
            _run(line)
            ErrorHandler.had_error = False
    except EOFError, KeyboardInterrupt:
        sys.exit(0)


def _run(source: str) -> None:
    scanner = Scanner(source)
    tokens = scanner.scan_tokens()
    parser = Parser(tokens)
    statements = parser.parse()

    # Stop if there was a syntax error.
    if ErrorHandler.had_error:
        return

    resolver = Resolver(_interpreter)
    resolver.resolve(statements)

    # Stop if there was a resolution error.
    if ErrorHandler.had_error:
        return

    _interpreter.interpret(statements)


if __name__ == "__main__":
    main()
