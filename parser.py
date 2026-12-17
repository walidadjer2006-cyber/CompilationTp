"""Recursive descent parser. Builds an AST made of tuples."""
from lexer import Error

TYPES = ("int", "float", "bool", "string")
LEVELS = [("or",), ("and",), ("==", "!="), ("<", "<=", ">", ">="), ("+", "-"), ("*", "/", "%")]

class ParseError(Exception):
    pass

class Parser:
    def __init__(self, tokens):
        self.tokens, self.pos, self.errors = tokens, 0, []

    @property
    def cur(self):
        return self.tokens[self.pos]

    def is_(self, *values):
        return self.cur.type in ("KEYWORD", "OPERATOR", "SEPARATOR") and self.cur.value in values

    def advance(self):
        t = self.cur
        if t.type != "EOF":
            self.pos += 1
        return t

    def fail(self, expected):
        t = self.cur
        self.errors.append(Error("Syntax", t.line, t.col, f"Expected {expected}, found '{t.value}'"))
        raise ParseError

    def expect(self, value):
        if not self.is_(value):
            self.fail(f"'{value}'")
        return self.advance()

    def ident(self):
        if self.cur.type != "ID":
            self.fail("identifier")
        return self.advance()

    def parse(self):
        program = []
        while self.cur.type != "EOF":
            start = self.pos
            try:
                program.append(self.statement())
            except ParseError:
                self.recover(start)
        return program

    def recover(self, start):
        """Panic mode: skip to the next ';', '}' or statement keyword."""
        if self.pos == start:
            self.advance()
        while self.cur.type != "EOF":
            if self.tokens[self.pos - 1].value in (";", "}") or self.is_(*TYPES, "if", "while", "read", "print"):
                return
            self.advance()

    def statement(self):
        t = self.cur
        if self.is_(*TYPES):
            self.advance()
            name, value = self.ident(), None
            if self.is_("="):
                self.advance()
                value = self.expr()
            self.expect(";")
            return ("decl", t.value, name, value)
        if self.is_("read"):
            self.advance()
            name = self.ident()
            self.expect(";")
            return ("read", name)
        if self.is_("print"):
            self.advance()
            value = self.expr()
            self.expect(";")
            return ("print", value)
        if self.is_("if", "while"):
            self.advance()
            self.expect("(")
            cond = self.expr()
            self.expect(")")
            body, other = self.block(), []
            if t.value == "if" and self.is_("else"):
                self.advance()
                other = self.block()
            return (t.value, t, cond, body, other)
        if t.type == "ID":
            self.advance()
            self.expect("=")
            value = self.expr()
            self.expect(";")
            return ("assign", t, value)
        self.fail("a statement")

    def block(self):
        self.expect("{")
        body = []
        while not self.is_("}") and self.cur.type != "EOF":
            start = self.pos
            try:
                body.append(self.statement())
            except ParseError:
                self.recover(start)
        self.expect("}")
        return body

    def expr(self, level=0):
        if level == len(LEVELS):
            return self.unary()
        left = self.expr(level + 1)
        while self.is_(*LEVELS[level]):
            op = self.advance()
            left = ("bin", op, left, self.expr(level + 1))
        return left

    def unary(self):
        if self.is_("not", "-"):
            op = self.advance()
            return ("un", op, self.unary())
        t = self.cur
        if t.type in ("INT_CONST", "FLOAT_CONST", "STRING_CONST") or self.is_("true", "false"):
            self.advance()
            kind = {"INT_CONST": "int", "FLOAT_CONST": "float", "STRING_CONST": "string"}.get(t.type, "bool")
            return ("const", kind)
        if t.type == "ID":
            return ("var", self.advance())
        if self.is_("("):
            self.advance()
            e = self.expr()
            self.expect(")")
            return e
        self.fail("an expression")
