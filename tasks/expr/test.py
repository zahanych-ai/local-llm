import unittest

from solution import evaluate

VALID = [
    *("1+2*3", "-2**2", "2**-1", "2**3**2", "(1+2)*-3", "7//2*2", "-7//2", "-7%3", "10/4"),
    *(".5+1.5e3", "- - 3", "2*-3**2", "min(3,1,2)+max(4,5)", "abs(-3)**2", "8/2/2", "2-3-4"),
    *("+-+1", "1e2", "(((7)))", "min(1+1,max(0,1)*5)"),
]
INVALID = [
    *("", "1+", "(1", "1 2", "foo", "1)", "*3", "min()", "abs(1,2)", "1..2", "min(1,)x"),
    *("2 ** ", "3x", "$"),
]


class EvaluateTest(unittest.TestCase):
    def test_matches_python(self):
        for text in VALID:
            with self.subTest(text):
                result, expected = evaluate(text), eval(text)
                self.assertEqual(result, expected)
                self.assertIs(type(result), type(expected))

    def test_names(self):
        self.assertEqual(evaluate("x*y", {"x": 3, "y": 4}), 12)

    def test_rejects_invalid_input(self):
        for text in INVALID:
            with self.subTest(text), self.assertRaises(ValueError):
                evaluate(text)

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            evaluate("1/0")


unittest.main()
