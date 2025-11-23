import pathlib
import sys

from error_handler import had_error
from scanner import Scanner


def main(args: list[str]) -> None:
    if len(args) > 1:
        print("Usage: pylox [script]")
        sys.exit(64)
    elif len(args) == 1:
        run_file(pathlib.Path(args[0]))
    else:
        run_prompt()


def run_file(path: pathlib.Path) -> None:
    with path.open(mode="r") as f:
        run(f.read())

    if had_error:
        sys.exit(65)


def run_prompt() -> None:
    try:
        while True:
            line = input("> ")
            run(line)
            had_error = False
    except EOFError, KeyboardInterrupt:
        sys.exit(0)


def run(source: str) -> None:
    scanner = Scanner(source)
    tokens = scanner.scan_tokens()

    for token in tokens:
        print(token)
