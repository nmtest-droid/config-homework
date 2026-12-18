"""Compile-time expression evaluation."""


def _evaluate_number(node, constants):
    return node[1]


def _evaluate_variable(node, constants):
    name = node[1]
    if name not in constants:
        raise ValueError(f"Неизвестная константа: {name}")
    value = constants[name]
    if not isinstance(value, (int, float)):
        raise ValueError(f"Константа {name} не является числом")
    return value


def _evaluate_max(node, constants):
    return max(evaluate(item, constants) for item in node[1])


def _divide(left, right):
    if right == 0:
        raise ValueError("Деление на ноль")
    return left / right


_BINARY_OPERATIONS = {
    "add": lambda left, right: left + right,
    "subtract": lambda left, right: left - right,
    "multiply": lambda left, right: left * right,
    "divide": _divide,
}

_NODE_EVALUATORS = {
    "number": _evaluate_number,
    "variable": _evaluate_variable,
    "max": _evaluate_max,
}


def _evaluate_binary(node, constants):
    operation = node[0]
    function = _BINARY_OPERATIONS.get(operation)
    if function is None:
        raise ValueError(f"Неизвестная операция: {operation}")
    left = evaluate(node[1], constants)
    right = evaluate(node[2], constants)
    return function(left, right)


def evaluate(node, constants):
    """Evaluate an expression AST using previously declared constants."""
    if not isinstance(node, tuple):
        return node
    evaluator = _NODE_EVALUATORS.get(node[0])
    if evaluator is not None:
        return evaluator(node, constants)
    return _evaluate_binary(node, constants)


def _resolve_list(value, constants):
    return [resolve_value(item, constants) for item in value]


def _resolve_dict(value, constants):
    return {
        key: resolve_value(item, constants)
        for key, item in value.items()
    }


def resolve_value(value, constants):
    """Resolve expressions recursively inside arrays and dictionaries."""
    if isinstance(value, tuple):
        return evaluate(value, constants)
    if isinstance(value, list):
        return _resolve_list(value, constants)
    if isinstance(value, dict):
        return _resolve_dict(value, constants)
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
