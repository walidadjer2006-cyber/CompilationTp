from lexer import tokenize
from parser import Parser
from semantic import Analyzer

def analyze(code):
    tokens, lex = tokenize(code)
    parser, sem = Parser(tokens), Analyzer()
    try:
        tree = parser.parse()
        if not lex and not parser.errors:
            for stmt in tree:
                sem.visit(stmt)
    except RecursionError:
        from lexer import Error
        parser.errors.append(Error("Syntax", 1, 1, "Program is nested too deeply"))
    return {"tokens": tokens[:-1], "lexical": lex, "syntax": parser.errors,
            "semantic": sem.errors, "symbols": sem.symbols}
