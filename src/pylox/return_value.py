from typing import Final


class Return(RuntimeError):
    value: Final[object]

    def __init__(self, value: object):
        self.value = value
