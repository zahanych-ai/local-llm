import operator
import re

TOKEN = re.compile(
    r"\s*(?:"
    r"(?P<float>\d+\.\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+)"
    r"|(?P<int>\d+)"
    r"|(?P<name>[A-Za-z_]\w*)"
    r"|(?P<symbol>\*\*|//|[-+*/%(),])"
    r")"
)
OPERATORS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "//": operator.floordiv,
    "%": operator.mod,
}
FUNCTIONS = {"min": min, "max": max, "abs": abs}


def evaluate(s, env=None):
    parser = Parser(tokenize(s.rstrip()), env or {})
    value = parser.sum()
    parser.expect("")
    return value


def tokenize(text):
    tokens, position = [], 0
    while position < len(text):
        match = TOKEN.match(text, position)
        if not match:
            raise ValueError(f"unexpected character at {position}")
        tokens.append((match.lastgroup, match[match.lastgroup]))
        position = match.end()
    return [*tokens, ("end", "")]


class Parser:
    """Recursive descent, with one method per level of precedence."""

    def __init__(self, tokens, names):
        self.tokens = tokens
        self.names = names
        self.position = 0

    def sum(self):
        return self.left_to_right(("+", "-"), self.product)

    def product(self):
        return self.left_to_right(("*", "/", "//", "%"), self.unary)

    def unary(self):
        if self.accept("-"):
            return -self.unary()
        if self.accept("+"):
            return +self.unary()
        base = self.atom()
        return base ** self.unary() if self.accept("**") else base

    def atom(self):
        kind, text = self.take()
        if kind == "int":
            return int(text)
        if kind == "float":
            return float(text)
        if text == "(":
            value = self.sum()
            self.expect(")")
            return value
        if text in FUNCTIONS and self.accept("("):
            return self.call(text)
        if text in self.names:
            return self.names[text]
        raise ValueError(f"unexpected {text!r}")

    def call(self, name):
        arguments = [self.sum()]
        while self.accept(","):
            arguments.append(self.sum())
        self.expect(")")
        if name == "abs":
            if len(arguments) != 1:
                raise ValueError("abs takes one argument")
            return abs(arguments[0])
        return FUNCTIONS[name](arguments)

    def left_to_right(self, symbols, operand):
        value = operand()
        while symbol := self.accept(*symbols):
            value = OPERATORS[symbol](value, operand())
        return value

    def take(self):
        token = self.tokens[self.position]
        self.position += 1
        return token

    def accept(self, *symbols):
        """Take the next token if it is one of these symbols, else return None."""
        return self.take()[1] if self.tokens[self.position][1] in symbols else None

    def expect(self, symbol):
        if self.accept(symbol) is None:
            raise ValueError(f"expected {symbol or 'the end'!r}")
