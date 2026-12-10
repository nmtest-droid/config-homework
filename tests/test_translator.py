"""Tests for variant 29 syntax and translation."""
import unittest

from src.converter import convert
from src.parser import parse
from src.evaluator import compile_assignments


class TranslatorTests(unittest.TestCase):
    def test_decimal_and_string(self):
        output = convert('rate is 12.5\nmessage is @"hello"')
        self.assertIn("rate = 12.5", output)
        self.assertIn('message = "hello"', output)

    def test_arrays(self):
        output = convert("ports is ( 1.5, 2.5, 3.5 )")
        self.assertIn("ports = [1.5, 2.5, 3.5]", output)

    def test_nested_dictionary(self):
        source = 'server is { host => @"localhost", port => 80.5 }'
        output = convert(source)
        self.assertIn("server =", output)
        self.assertIn("host", output)
        self.assertIn("localhost", output)

    def test_nested_values(self):
        source = (
            'config is { nodes => (1.0, 2.0), '
            'meta => { title => @"demo" } }'
        )
        output = convert(source)
        self.assertIn("nodes", output)
        self.assertIn("title", output)

    def test_constants_and_precedence(self):
        source = (
            "base is 10.0\n"
            "factor is 3.0\n"
            "result is $base + factor * 2$\n"
        )
        data = compile_assignments(parse(source))
        self.assertEqual(data["result"], 16.0)

    def test_max_function(self):
        source = "a is 2.0\nb is 8.0\nc is $max(a, b, 5)$"
        data = compile_assignments(parse(source))
        self.assertEqual(data["c"], 8.0)

    def test_multiline_comment(self):
        source = "#[\nignored text\n]#\nvalue is 4.2"
        self.assertIn("value = 4.2", convert(source))

    def test_unknown_constant(self):
        with self.assertRaises(ValueError):
            convert("result is $missing + 1$")

    def test_division_by_zero(self):
        with self.assertRaises(ValueError):
            convert("a is 1.0\nb is $a / 0$")

    def test_duplicate_dictionary_key(self):
        with self.assertRaises(ValueError):
            parse('x is { a => 1.0, a => 2.0 }')

    def test_invalid_syntax(self):
        with self.assertRaises(ValueError):
            convert("value is (1.0, 2.0")


if __name__ == "__main__":
    unittest.main()
