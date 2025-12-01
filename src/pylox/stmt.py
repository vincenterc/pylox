from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from pylox.expr import Expr


R = TypeVar("R")


class Visitor(ABC, Generic[R]):
    @abstractmethod
    def visit_expression_stmt(self, stmt: Expression) -> R: ...
    @abstractmethod
    def visit_print_stmt(self, stmt: Print) -> R: ...


class Stmt(ABC):
    @abstractmethod
    def accept(self, visitor: Visitor[R]) -> R: ...


class Expression(Stmt):
    def __init__(self, expression: Expr):
        self.expression = expression

    def accept(self, visitor: Visitor[R]) -> R:
        return visitor.visit_expression_stmt(self)


class Print(Stmt):
    def __init__(self, expression: Expr):
        self.expression = expression

    def accept(self, visitor: Visitor[R]) -> R:
        return visitor.visit_print_stmt(self)
