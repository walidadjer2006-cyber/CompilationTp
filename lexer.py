import re
from collections import namedtuple

Token = namedtuple("Token", "type value line col")
Error = namedtuple("Error", "phase line col message")
KEYWORDS = {"int","float","bool","string","if","else","while","read","print","true","false","and","or","not"}
SPEC = [("COMMENT", r"#[^\n]*"), ("NEWLINE", r"\n"), ("SPACE", r"[ \t\r]+"),
        ("BAD_NUMBER", r"\d+(?:\.\d+)?[A-Za-z_]\w*|\d+\.(?!\d)"),
        ("FLOAT_CONST", r"\d+\.\d+"), ("INT_CONST", r"\d+"),
        ("STRING_CONST", r'"[^"\n]*"'), ("BAD_STRING", r'"[^"\n]*'),
        ("ID", r"[A-Za-z_]\w*"), ("OPERATOR", r"==|!=|<=|>=|[+\-*/%<>=]"),
        ("SEPARATOR", r"[;(){}]"), ("BAD_CHAR", r".")]
REGEX = re.compile("|".join(f"(?P<{n}>{p})" for n, p in SPEC), re.ASCII)

def tokenize(code):
    tokens, errors, line, start = [], [], 1, 0
    for m in REGEX.finditer(code):
        kind, value, col = m.lastgroup, m.group(), m.start() - start + 1
        if kind == "NEWLINE":
            line, start = line + 1, m.end()
        elif kind in ("SPACE", "COMMENT"):
            continue
        elif kind.startswith("BAD"):
            msg = {"BAD_NUMBER": "Malformed number", "BAD_STRING": "Unterminated string",
                   "BAD_CHAR": "Illegal character"}[kind]
            errors.append(Error("Lexical", line, col, f"{msg}: {value}"))
        else:
            if kind == "ID" and value in KEYWORDS:
                kind = "KEYWORD"
            tokens.append(Token(kind, value, line, col))
    tokens.append(Token("EOF", "EOF", line, len(code) - start + 1))
    return tokens, errors
