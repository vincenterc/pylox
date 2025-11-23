__all__ = ["had_error", "error"]

had_error = False


def error(line: int, message: str) -> None:
    _report(line, "", message)


def _report(line: int, where: str, message: str) -> None:
    print(f"[line {line}] Error{where}: {message}")
    had_error = True
