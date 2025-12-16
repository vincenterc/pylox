import time
from typing import Final, cast

from pylox import expr, stmt
from pylox.environment import Environment
from pylox.error_handler import ErrorHandler
from pylox.lox_callable import LoxCallable
from pylox.lox_class import LoxClass
from pylox.lox_function import LoxFunction
from pylox.lox_instance import LoxInstance
from pylox.return_value import Return
from pylox.runtime_error import RuntimeErr
from pylox.token import Token
from pylox.token_type import TokenType


class Interpreter(expr.Visitor[object], stmt.Visitor[None]):
    globals: Final[Environment]
    _environment: Environment
    _locals: Final[dict[expr.Expr, int]]

    def __init__(self) -> None:
        self.globals = Environment()
        self._environment = self.globals
        self.globals.define("clock", Clock())
        self._locals = {}

    def interpret(self, statements: list[stmt.Stmt]) -> None:
        try:
            for statement in statements:
                self._execute(statement)
        except RuntimeErr as error:
            ErrorHandler.runtime_error(error)

    def visit_literal_expr(self, expr: expr.Literal) -> object:
        return expr.value

    def visit_logical_expr(self, expr: expr.Logical) -> object:
        left = self._evaluate(expr.left)

        if expr.operator.type == TokenType.OR:
            if self._is_truthy(left):
                return left
        else:
            if not self._is_truthy(left):
                return left

        return self._evaluate(expr.right)

    def visit_set_expr(self, expr: expr.Set) -> object:
        obj = self._evaluate(expr.obj)

        if not isinstance(obj, LoxInstance):
            raise RuntimeErr(expr.name, "Only instances have fields.")

        value = self._evaluate(expr.value)
        obj.set(expr.name, value)
        return value

    def visit_super_expr(self, expr: expr.Super) -> object:
        distance = self._locals[expr]
        superclass = cast(LoxClass, self._environment.get_at(distance, "super"))

        obj = cast(LoxInstance, self._environment.get_at(distance - 1, "this"))

        method = superclass.find_method(expr.method.lexeme)

        if method is None:
            raise RuntimeErr(expr.method, f"Undefined property '{expr.method.lexeme}'.")

        return method.bind(obj)

    def visit_this_expr(self, expr: expr.This) -> object:
        return self._look_up_variable(expr.keyword, expr)

    def visit_unary_expr(self, expr: expr.Unary) -> object:
        right = self._evaluate(expr.right)

        match expr.operator.type:
            case TokenType.BANG:
                return not self._is_truthy(right)
            case TokenType.MINUS:
                self._check_number_operand(expr.operator, right)
                return -cast(float, right)

        # Unreachable
        return None

    def visit_variable_expr(self, expr: expr.Variable) -> object:
        return self._look_up_variable(expr.name, expr)

    def _look_up_variable(self, name: Token, expr: expr.Expr) -> object:
        distance = self._locals.get(expr)
        if distance is not None:
            return self._environment.get_at(distance, name.lexeme)
        else:
            return self.globals.get(name)

    def _check_number_operand(self, operator: Token, operand: object) -> None:
        if isinstance(operand, float):
            return
        raise RuntimeErr(operator, "Operand must be a number.")

    def _check_number_operands(
        self, operator: Token, left: object, right: object
    ) -> None:
        if isinstance(left, float) and isinstance(right, float):
            return
        raise RuntimeErr(operator, "Operands must be numbers.")

    def _is_truthy(self, obj: object) -> bool:
        if obj is None:
            return False
        if isinstance(obj, bool):
            return obj
        return True

    def _is_equal(self, a: object, b: object) -> bool:
        return a == b

    def _stringify(self, obj: object) -> str:
        if obj is None:
            return "nil"

        if isinstance(obj, bool):
            return "true" if obj else "false"

        if isinstance(obj, float):
            text = str(obj)
            if text.endswith(".0"):
                text = text[0 : len(text) - 2]
            return text

        return str(obj)

    def visit_grouping_expr(self, expr: expr.Grouping) -> object:
        return self._evaluate(expr.expression)

    def _evaluate(self, expr: expr.Expr) -> object:
        return expr.accept(self)

    def _execute(self, stmt: stmt.Stmt) -> None:
        stmt.accept(self)

    def resolve(self, expr: expr.Expr, depth: int) -> None:
        self._locals[expr] = depth

    def execute_block(
        self, statements: list[stmt.Stmt], environment: Environment
    ) -> None:
        previous = self._environment
        try:
            self._environment = environment

            for statement in statements:
                self._execute(statement)
        finally:
            self._environment = previous

    def visit_block_stmt(self, stmt: stmt.Block) -> None:
        self.execute_block(stmt.statements, Environment(self._environment))

    def visit_class_stmt(self, stmt: stmt.Class) -> None:
        superclass: object = None
        if stmt.superclass is not None:
            superclass = self._evaluate(stmt.superclass)
            if not isinstance(superclass, LoxClass):
                raise RuntimeErr(stmt.superclass.name, "Superclass must be a class.")

        self._environment.define(stmt.name.lexeme, None)

        if stmt.superclass is not None:
            self._environment = Environment(self._environment)
            self._environment.define("super", superclass)

        methods: dict[str, LoxFunction] = {}
        for method in stmt.methods:
            function = LoxFunction(
                method, self._environment, method.name.lexeme == "init"
            )
            methods[method.name.lexeme] = function

        klass = LoxClass(stmt.name.lexeme, superclass, methods)  # type: ignore[arg-type]

        if superclass is not None:
            self._environment = cast(Environment, self._environment.enclosing)

        self._environment.assign(stmt.name, klass)

    def visit_expression_stmt(self, stmt: stmt.Expression) -> None:
        self._evaluate(stmt.expression)

    def visit_function_stmt(self, stmt: stmt.Function) -> None:
        function = LoxFunction(stmt, self._environment, False)
        self._environment.define(stmt.name.lexeme, function)

    def visit_if_stmt(self, stmt: stmt.If) -> None:
        if self._is_truthy(self._evaluate(stmt.condition)):
            self._execute(stmt.then_branch)
        elif stmt.else_branch is not None:
            self._execute(stmt.else_branch)

    def visit_print_stmt(self, stmt: stmt.Print) -> None:
        value = self._evaluate(stmt.expression)
        print(self._stringify(value))

    def visit_return_stmt(self, stmt: stmt.Return) -> None:
        value: object = None
        if stmt.value is not None:
            value = self._evaluate(stmt.value)

        raise Return(value)

    def visit_var_stmt(self, stmt: stmt.Var) -> None:
        value: object = None
        if stmt.initializer is not None:
            value = self._evaluate(stmt.initializer)

        self._environment.define(stmt.name.lexeme, value)

    def visit_while_stmt(self, stmt: stmt.While) -> None:
        while self._is_truthy(self._evaluate(stmt.condition)):
            self._execute(stmt.body)

    def visit_assign_expr(self, expr: expr.Assign) -> object:
        value = self._evaluate(expr.value)

        distance = self._locals.get(expr)
        if distance is not None:
            self._environment.assign_at(distance, expr.name, value)
        else:
            self.globals.assign(expr.name, value)

        self._environment.assign(expr.name, value)
        return value

    def visit_binary_expr(self, expr: expr.Binary) -> object:
        left = self._evaluate(expr.left)
        right = self._evaluate(expr.right)

        match expr.operator.type:
            case TokenType.BANG_EQUAL:
                return not self._is_equal(left, right)
            case TokenType.EQUAL_EQUAL:
                return self._is_equal(left, right)
            case TokenType.GREATER:
                self._check_number_operands(expr.operator, left, right)
                return cast(float, left) > cast(float, right)
            case TokenType.GREATER_EQUAL:
                self._check_number_operands(expr.operator, left, right)
                return cast(float, left) >= cast(float, right)
            case TokenType.LESS:
                self._check_number_operands(expr.operator, left, right)
                return cast(float, left) < cast(float, right)
            case TokenType.LESS_EQUAL:
                self._check_number_operands(expr.operator, left, right)
                return cast(float, left) <= cast(float, right)
            case TokenType.MINUS:
                self._check_number_operands(expr.operator, left, right)
                return cast(float, left) - cast(float, right)
            case TokenType.PLUS:
                if isinstance(left, float) and isinstance(right, float):
                    return left + right
                if isinstance(left, str) and isinstance(right, str):
                    return left + right
                raise RuntimeErr(
                    expr.operator, "Operands must be two numbers or two strings."
                )
            case TokenType.SLASH:
                self._check_number_operands(expr.operator, left, right)
                return cast(float, left) / cast(float, right)
            case TokenType.STAR:
                self._check_number_operands(expr.operator, left, right)
                return cast(float, left) * cast(float, right)

        # Unreachable.
        return None

    def visit_call_expr(self, expr: expr.Call) -> object:
        callee = self._evaluate(expr.callee)

        arguments: list[object] = []
        for argument in expr.arguments:
            arguments.append(self._evaluate(argument))

        if not isinstance(callee, LoxCallable):
            raise RuntimeErr(expr.paren, "Can only call functions and classes.")

        function = callee
        if len(arguments) != function.arity():
            raise RuntimeErr(
                expr.paren,
                f"Expected {function.arity()} arguments but got {len(arguments)} .",
            )

        return function.call(self, arguments)

    def visit_get_expr(self, expr: expr.Get) -> object:
        obj = self._evaluate(expr.obj)
        if isinstance(obj, LoxInstance):
            return obj.get(expr.name)

        raise RuntimeErr(expr.name, "Only instances have properties.")


class Clock(LoxCallable):
    def arity(self) -> int:
        return 0

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        return time.time()

    def __str__(self) -> str:
        return "<native fn>"
