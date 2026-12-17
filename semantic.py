from lexer import Error

NUM = ("int", "float")

class Analyzer:
    def __init__(self):
        self.scopes, self.errors, self.symbols = [{}], [], []

    def error(self, t, msg):
        self.errors.append(Error("Semantic", t.line, t.col, msg))

    def lookup(self, t):
        for scope in reversed(self.scopes):
            if t.value in scope:
                return scope[t.value]
        self.error(t, f"Undeclared variable '{t.value}'")

    def assign(self, target, value, t):
        if target and value and target != value and not (target == "float" and value == "int"):
            self.error(t, f"Cannot assign {value} to {target} variable '{t.value}'")

    def block(self, body):
        self.scopes.append({})
        for s in body:
            self.visit(s)
        self.scopes.pop()

    def visit(self, s):
        kind = s[0]
        if kind == "decl":
            _, typ, name, value = s
            vtype = self.type_of(value) if value else None
            if name.value in self.scopes[-1]:
                self.error(name, f"Variable '{name.value}' already declared")
                return
            self.scopes[-1][name.value] = typ
            self.symbols.append({"name": name.value, "type": typ, "line": name.line})
            self.assign(typ, vtype, name)
        elif kind == "assign":
            self.assign(self.lookup(s[1]), self.type_of(s[2]), s[1])
        elif kind == "read":
            self.lookup(s[1])
        elif kind == "print":
            self.type_of(s[1])
        else:
            _, t, cond, body, other = s
            ctype = self.type_of(cond)
            if ctype and ctype != "bool":
                self.error(t, f"'{t.value}' condition must be bool, not {ctype}")
            self.block(body)
            self.block(other)

    def type_of(self, e):
        """Return the type of an expression, or None after an error."""
        if e[0] == "const":
            return e[1]
        if e[0] == "var":
            return self.lookup(e[1])
        if e[0] == "un":
            op, a = e[1], self.type_of(e[2])
            if a is None:
                return None
            if (op.value == "not" and a == "bool") or (op.value == "-" and a in NUM):
                return a
            self.error(op, f"Invalid operation: {op.value} {a}")
            return None
        op, a, b = e[1], self.type_of(e[2]), self.type_of(e[3])
        if a is None or b is None:
            return None
        o, nums = op.value, a in NUM and b in NUM
        if o in ("and", "or") and a == b == "bool":
            return "bool"
        if o in ("==", "!=") and (nums or a == b):
            return "bool"
        if o in ("<", "<=", ">", ">=") and nums:
            return "bool"
        if o == "%" and a == b == "int":
            return "int"
        if o == "+" and a == b == "string":
            return "string"
        if o in ("+", "-", "*", "/") and nums:
            return "float" if "float" in (a, b) else "int"
        self.error(op, f"Invalid operation: {a} {o} {b}")
