"""Conversion from the educational language to TOML."""
import json
import math

from .parser import parse
from .evaluator import compile_assignments


def _encode_string(value):
    return json.dumps(value, ensure_ascii=False)


def _encode_boolean(value):
    return "true" if value else "false"


def _encode_number(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("TOML не поддерживает NaN и бесконечность")
    return repr(value)


def _encode_list(value):
    items = (encode_value(item) for item in value)
    return "[" + ", ".join(items) + "]"


def _encode_dict(value):
    items = (
        f"{key} = {encode_value(item)}"
        for key, item in value.items()
    )
    return "{ " + ", ".join(items) + " }"


_VALUE_ENCODERS = {
    str: _encode_string,
    bool: _encode_boolean,
    int: _encode_number,
    float: _encode_number,
    list: _encode_list,
    dict: _encode_dict,
}


def encode_value(value):
    """Encode a Python value as a TOML value."""
    encoder = _VALUE_ENCODERS.get(type(value))
    if encoder is None:
        raise ValueError(f"Неподдерживаемый тип значения: {type(value).__name__}")
    return encoder(value)


def convert(source):
    """Translate source text into a TOML document."""
    assignments = parse(source)
    data = compile_assignments(assignments)
    lines = [f"{key} = {encode_value(value)}" for key, value in data.items()]
    return "\n".join(lines) + ("\n" if lines else "")
