import pathlib
import sys
from typing import TextIO


def main() -> None:
    args = sys.argv[1:]
    if len(args) != 1:
        print("Usage: generate_ast <output directory>")
        sys.exit(64)
    output_dir = pathlib.Path(args[0])
    define_ast(
        output_dir,
        "Expr",
        [
            "Assign   - name: Token, value: Expr",
            "Binary   - left: Expr, operator: Token, right: Expr",
            "Call     - callee: Expr, paren: Token, arguments: list[Expr]",
            "Get      - obj: Expr, name: Token",
            "Grouping - expression: Expr",
            "Literal  - value: object",
            "Logical  - left: Expr, operator: Token, right: Expr",
            "Set      - obj: Expr, name: Token, value: Expr",
            "Super    - keyword: Token, method: Token",
            "This     - keyword: Token",
            "Unary    - operator: Token, right: Expr",
            "Variable - name: Token",
        ],
        ["from pylox.token import Token\n"],
    )

    define_ast(
        output_dir,
        "Stmt",
        [
            "Block      - statements: list[Stmt]",
            "Class      - name: Token, superclass: Variable | None, methods: list[Function]",
            "Expression - expression: Expr",
            "Function   - name: Token, params: list[Token], body: list[Stmt]",
            "If         - condition: Expr, then_branch: Stmt, else_branch: Stmt | None",
            "Print      - expression: Expr",
            "Return     - keyword: Token, value: Expr | None",
            "Var        - name: Token, initializer: Expr | None",
            "While      - condition: Expr, body: Stmt",
        ],
        ["from pylox.expr import Expr, Variable\n", "from pylox.token import Token\n"],
    )


def define_ast(
    output: pathlib.Path, base_name: str, types: list[str], extra_imports: list[str]
) -> None:
    path = output / f"{base_name.lower()}.py"

    with path.open("w") as f:
        f.write("from abc import ABC, abstractmethod\n")
        f.write("from typing import Generic, TypeVar\n")
        f.write("\n")
        for extra_import in extra_imports:
            f.write(extra_import)
        f.write("\n\n")

        f.write('R = TypeVar("R")\n')
        f.write("\n\n")

        define_visitor(f, base_name, types)
        f.write("\n\n")

        f.write(f"class {base_name}(ABC):\n")
        # The base accept() method.
        f.write("    @abstractmethod\n")
        f.write("    def accept(self, visitor: Visitor[R]) -> R: ...\n")

        # The AST classes
        for type in types:
            f.write("\n\n")
            class_name = type.split("-")[0].strip()
            fields = type.split("-")[1].strip()
            define_type(f, base_name, class_name, fields)


def define_visitor(f: TextIO, base_name: str, types: list[str]) -> None:
    f.write("class Visitor(ABC, Generic[R]):\n")

    for type in types:
        type_name = type.split("-")[0].strip()
        f.write("    @abstractmethod\n")
        f.write(
            f"    def visit_{type_name.lower()}_{base_name.lower()}(self, {base_name.lower()}: {type_name}) -> R: ...\n"
        )


def define_type(f: TextIO, base_name: str, class_name: str, field_list: str) -> None:
    f.write(f"class {class_name}({base_name}):\n")

    # Constructor
    f.write(f"    def __init__(self, {field_list}):\n")

    # Store parameters in fields.
    fields = field_list.split(", ")
    for field in fields:
        name = field.split(": ")[0]
        f.write(f"        self.{name} = {name}\n")

    f.write("\n")

    # Visitor pattern.
    f.write("    def accept(self, visitor: Visitor[R]) -> R:\n")
    f.write(
        f"        return visitor.visit_{class_name.lower()}_{base_name.lower()}(self)\n"
    )


if __name__ == "__main__":
    main()
