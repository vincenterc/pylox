import sys
import expr

from token_class import Token
from token_type import TokenType


class AstPrinter(expr.Visitor[str]):
    def print(self, expr: expr.Expr) -> str:
        return expr.accept(self)

    def visit_binary_expr(self, expr: expr.Binary) -> str:
        return self.parenthesize(expr.operator.lexeme, expr.left, expr.right)

    def visit_grouping_expr(self, expr: expr.Grouping) -> str:
        return self.parenthesize("group", expr.expression)

    def visit_literal_expr(self, expr: expr.Literal) -> str:
        if expr.value is None:
            return "nil"
        # TODO
        return str(expr.value)

    def visit_unary_expr(self, expr: expr.Unary) -> str:
        return self.parenthesize(expr.operator.lexeme, expr.right)

    def parenthesize(self, name: str, *exprs: expr.Expr) -> str:
        builder = ""

        builder += f"({name}"
        for exp in exprs:
            builder += " "
            builder += exp.accept(self)
        builder += ")"

        return builder


def main(args: list[str]) -> None:
    expression: expr.Expr = expr.Binary(
        expr.Unary(Token(TokenType.MINUS, "-", None, 1), expr.Literal(123)),
        Token(TokenType.STAR, "*", None, 1),
        expr.Grouping(expr.Literal(45.67)),
    )

    print(AstPrinter().print(expression))


if __name__ == "__main__":
    main(sys.argv[1:])
