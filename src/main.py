"""Command-line entry point."""
import argparse
import sys
from pathlib import Path

from src.converter import convert


def main():
    """Read an input file and write the generated TOML file."""
    argument_parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка, вариант 29."
    )
    argument_parser.add_argument("input", help="Путь к входному файлу")
    argument_parser.add_argument("output", help="Путь к выходному TOML-файлу")
    args = argument_parser.parse_args()

    try:
        source = Path(args.input).read_text(encoding="utf-8")
        result = convert(source)
        Path(args.output).write_text(result, encoding="utf-8")
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
