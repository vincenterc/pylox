from enum import Enum
from typing import Final

from pylox import expr, stmt
from pylox.error_handler import ErrorHandler
from pylox.interpreter import Interpreter
from pylox.token import Token


class Resolver(expr.Visitor[None], stmt.Visitor[None]):
    _FunctionType = Enum("_FunctionType", "NONE FUNCTION INITIALIZER METHOD")
    _ClassType = Enum("_ClassType", "NONE CLASS SUBCLASS")

    _interpreter: Final[Interpreter]
    _scopes: Final[list[dict[str, bool]]]
    _current_function = _FunctionType.NONE
    _current_class = _ClassType.NONE

    def __init__(self, interpreter: Interpreter):
        self._interpreter = interpreter
        self._scopes = []

    def resolve(self, statements: list[stmt.Stmt]) -> None:
        for statement in statements:
            self._resolve(statement)

    def visit_block_stmt(self, stmt: stmt.Block) -> None:
        self._begin_scope()
        self.resolve(stmt.statements)
        self._end_scope()

    def visit_class_stmt(self, stmt: stmt.Class) -> None:
        enclosingClass = self._current_class
        self._current_class = self._ClassType.CLASS

        self._declare(stmt.name)
        self._define(stmt.name)

        if (
            stmt.superclass is not None
            and stmt.name.lexeme == stmt.superclass.name.lexeme
        ):
            ErrorHandler.parse_error(
                stmt.superclass.name, "A class can't inherit from itself."
            )

        if stmt.superclass is not None:
            self._current_class = self._ClassType.SUBCLASS
            self._resolve(stmt.superclass)

        if stmt.superclass is not None:
            self._begin_scope()
            self._scopes[-1]["super"] = True

        self._begin_scope()
        self._scopes[-1]["this"] = True

        for method in stmt.methods:
            declaration = self._FunctionType.METHOD
            if method.name.lexeme == "init":
                declaration = self._FunctionType.INITIALIZER

            self._resolve_function(method, declaration)

        self._end_scope()

        if stmt.superclass is not None:
            self._end_scope()

        self._current_class = enclosingClass

    def visit_expression_stmt(self, stmt: stmt.Expression) -> None:
        self._resolve(stmt.expression)

    def visit_function_stmt(self, stmt: stmt.Function) -> None:
        self._declare(stmt.name)
        self._define(stmt.name)

        self._resolve_function(stmt, self._FunctionType.FUNCTION)

    def visit_if_stmt(self, stmt: stmt.If) -> None:
        self._resolve(stmt.condition)
        self._resolve(stmt.then_branch)
        if stmt.else_branch is not None:
            self._resolve(stmt.else_branch)

    def visit_print_stmt(self, stmt: stmt.Print) -> None:
        self._resolve(stmt.expression)

    def visit_return_stmt(self, stmt: stmt.Return) -> None:
        if self._current_function == self._FunctionType.NONE:
            ErrorHandler.parse_error(stmt.keyword, "Can't return from top-level code.")

        if stmt.value is not None:
            if self._current_function == self._FunctionType.INITIALIZER:
                ErrorHandler.parse_error(
                    stmt.keyword, "Can't return a value from an initializer."
                )

            self._resolve(stmt.value)

    def visit_var_stmt(self, stmt: stmt.Var) -> None:
        self._declare(stmt.name)
        if stmt.initializer is not None:
            self._resolve(stmt.initializer)
        self._define(stmt.name)

    def visit_while_stmt(self, stmt: stmt.While) -> None:
        self._resolve(stmt.condition)
        self._resolve(stmt.body)

    def visit_assign_expr(self, expr: expr.Assign) -> None:
        self._resolve(expr.value)
        self._resolve_local(expr, expr.name)

    def visit_binary_expr(self, expr: expr.Binary) -> None:
        self._resolve(expr.left)
        self._resolve(expr.right)

    def visit_call_expr(self, expr: expr.Call) -> None:
        self._resolve(expr.callee)

        for argument in expr.arguments:
            self._resolve(argument)

    def visit_get_expr(self, expr: expr.Get) -> None:
        self._resolve(expr.obj)

    def visit_grouping_expr(self, expr: expr.Grouping) -> None:
        self._resolve(expr.expression)

    def visit_literal_expr(self, expr: expr.Literal) -> None:
        return

    def visit_logical_expr(self, expr: expr.Logical) -> None:
        self._resolve(expr.left)
        self._resolve(expr.right)

    def visit_set_expr(self, expr: expr.Set) -> None:
        self._resolve(expr.value)
        self._resolve(expr.obj)

    def visit_super_expr(self, expr: expr.Super) -> None:
        if self._current_class == self._ClassType.NONE:
            ErrorHandler.parse_error(
                expr.keyword, "Can't use 'super' outside of a class."
            )
        elif self._current_class != self._ClassType.SUBCLASS:
            ErrorHandler.parse_error(
                expr.keyword, "Can't use 'super' in a class with no superclass."
            )

        self._resolve_local(expr, expr.keyword)

    def visit_this_expr(self, expr: expr.This) -> None:
        if self._current_class == self._ClassType.NONE:
            ErrorHandler.parse_error(
                expr.keyword, "Can't use 'this' outside of a class."
            )
            return None

        self._resolve_local(expr, expr.keyword)

    def visit_unary_expr(self, expr: expr.Unary) -> None:
        self._resolve(expr.right)

    def visit_variable_expr(self, expr: expr.Variable) -> None:
        if self._scopes and self._scopes[-1].get(expr.name.lexeme) is False:
            ErrorHandler.parse_error(
                expr.name, "Can't read local variable in its own initializer."
            )

        self._resolve_local(expr, expr.name)

    def _resolve(self, node: stmt.Stmt | expr.Expr) -> None:
        node.accept(self)

    def _resolve_function(self, function: stmt.Function, type: _FunctionType) -> None:
        enclosing_function = self._current_function
        self._current_function = type

        self._begin_scope()
        for param in function.params:
            self._declare(param)
            self._define(param)
        self.resolve(function.body)
        self._end_scope()
        self._current_function = enclosing_function

    def _begin_scope(self) -> None:
        self._scopes.append({})

    def _end_scope(self) -> None:
        self._scopes.pop()

    def _declare(self, name: Token) -> None:
        if not self._scopes:
            return

        scope = self._scopes[-1]
        if name.lexeme in scope:
            ErrorHandler.parse_error(
                name, "Already a variable with this name in this scope."
            )

        scope[name.lexeme] = False

    def _define(self, name: Token) -> None:
        if not self._scopes:
            return
        self._scopes[-1][name.lexeme] = True

    def _resolve_local(self, expr: expr.Expr, name: Token) -> None:
        for i in range(len(self._scopes) - 1, -1, -1):
            if name.lexeme in self._scopes[i]:
                self._interpreter.resolve(expr, len(self._scopes) - 1 - i)
                return
