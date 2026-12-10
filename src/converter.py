"""Conversion from the educational language to TOML."""
import json
import math

from .parser import parse
from .evaluator import compile_assignments


def encode_value(value):
    """Encode a Python value as a TOML value."""
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("TOML не поддерживает NaN и бесконечность")
        return repr(value)
    if isinstance(value, list):
        items = ", ".join(encode_value(item) for item in value)
        return f"[{items}]"
    if isinstance(value, dict):
        items = []
        for key, item in value.items():
            items.append(f"{key} = {encode_value(item)}")
        return "{ " + ", ".join(items) + " }"
    raise ValueError(f"Неподдерживаемый тип значения: {type(value).__name__}")


def convert(source):
    """Translate source text into a TOML document."""
    assignments = parse(source)
    data = compile_assignments(assignments)
    lines = [
        f"{key} = {encode_value(value)}"
        for key, value in data.items()
    ]
    return "\n".join(lines) + ("\n" if lines else "")
