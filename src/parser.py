"""Syntax parser for variant 29."""
from lark import Lark, Transformer, v_args
from lark.exceptions import LarkError


GRAMMAR = r"""
    start: statement*

    statement: NAME "is" value

    ?value: NUMBER                  -> number
          | STRING                  -> string
          | array
          | dictionary
          | expression              -> expression_value

    array: "(" [value ("," value)* [","]] ")"
    dictionary: "{" [pair ("," pair)* [","]] "}"
    pair: NAME "=>" value

    expression: "$" expr "$"
    ?expr: sum
    ?sum: product
        | sum "+" product           -> add
        | sum "-" product           -> subtract
    ?product: atom
        | product "*" atom          -> multiply
        | product "/" atom          -> divide
    ?atom: SIGNED_NUMBER            -> expr_number
         | NAME                     -> variable
         | "max" "(" expr "," expr ("," expr)* ")" -> maximum
         | "(" expr ")"

    NAME: /[a-zA-Z]+/
    NUMBER: /[+-]?\d+\.\d+/
    STRING: /@"([^"\\]|\\.)*"/s
    SIGNED_NUMBER: /[+-]?(?:\d+\.\d+|\d+)/

    COMMENT: /(?s:#\[.*?\]#)/
    %ignore COMMENT
    %import common.WS
    %ignore WS
"""

class BuildAst(Transformer):
    """Convert the Lark parse tree into simple Python values and AST tuples."""

    def start(self, items):
        return list(items)

    def statement(self, items):
        return ("assignment", str(items[0]), items[1])

    def number(self, items):
        return float(str(items[0]))

    def string(self, items):
        import json
        raw = str(items[0])[1:]
        return json.loads(raw)

    def array(self, items):
        return list(items)

    def pair(self, items):
        return (str(items[0]), items[1])

    def dictionary(self, items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"Повторяющийся ключ словаря: {key}")
            result[key] = value
        return result

    def expression(self, items):
        return items[0]

    def expression_value(self, items):
        return items[0]

    def expr_number(self, items):
        return ("number", float(str(items[0])))

    def variable(self, items):
        return ("variable", str(items[0]))

    def add(self, items):
        return ("add", items[0], items[1])

    def subtract(self, items):
        return ("subtract", items[0], items[1])

    def multiply(self, items):
        return ("multiply", items[0], items[1])

    def divide(self, items):
        return ("divide", items[0], items[1])

    def maximum(self, items):
        return ("max", list(items))


_parser = Lark(GRAMMAR, parser="lalr", start="start")


def parse(source):
    """Parse source text and return assignment ASTs."""
    try:
        tree = _parser.parse(source)
        return BuildAst().transform(tree)
    except LarkError as exc:
        raise ValueError(f"Синтаксическая ошибка: {exc}") from exc
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError(f"Ошибка разбора: {exc}") from exc
