"""Compile-time expression evaluation."""
import math


def evaluate(node, constants):
    """Evaluate an expression AST using previously declared constants."""
    if not isinstance(node, tuple):
        return node

    operation = node[0]
    if operation == "number":
        return node[1]
    if operation == "variable":
        name = node[1]
        if name not in constants:
            raise ValueError(f"Неизвестная константа: {name}")
        value = constants[name]
        if isinstance(value, (int, float)):
            return value
        raise ValueError(f"Константа {name} не является числом")

    if operation == "max":
        values = [evaluate(item, constants) for item in node[1]]
        return max(values)

    left = evaluate(node[1], constants)
    right = evaluate(node[2], constants)

    if operation == "add":
        return left + right
    if operation == "subtract":
        return left - right
    if operation == "multiply":
        return left * right
    if operation == "divide":
        if right == 0:
            raise ValueError("Деление на ноль")
        return left / right
    raise ValueError(f"Неизвестная операция: {operation}")


def resolve_value(value, constants):
    """Resolve expressions recursively inside arrays and dictionaries."""
    if isinstance(value, tuple):
        return evaluate(value, constants)
    if isinstance(value, list):
        return [resolve_value(item, constants) for item in value]
    if isinstance(value, dict):
        return {
            key: resolve_value(item, constants)
            for key, item in value.items()
        }
    return value


def compile_assignments(assignments):
    """Resolve top-level declarations in order and return TOML data."""
    constants = {}
    result = {}
    for _, name, raw_value in assignments:
        value = resolve_value(raw_value, constants)
        result[name] = value
        constants[name] = value
    return result
