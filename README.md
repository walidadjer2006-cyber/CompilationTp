# Nour: a mini interactive programming language

## Run
    pip install -r requirements.txt
    streamlit run app.py
    python -m unittest -v

Docker: `docker build -t nour .` then `docker run -p 8501:8501 nour`, open http://localhost:8501

## Language
- Types: `int`, `float`, `bool`, `string`
- Keywords: int float bool string if else while read print true false and or not
- Comments start with `#`. Every simple statement ends with `;`
- `int` can be assigned to `float`, not the reverse. Each block has its own scope.

## Grammar (EBNF, LL(1))
    program  → { stmt }
    stmt     → type ID [ "=" expr ] ";"
             | ID "=" expr ";"
             | "read" ID ";"
             | "print" expr ";"
             | "if" "(" expr ")" block [ "else" block ]
             | "while" "(" expr ")" block
    block    → "{" { stmt } "}"
    type     → "int" | "float" | "bool" | "string"
    expr     → and { "or" and }
    and      → equality { "and" equality }
    equality → relation { ("==" | "!=") relation }
    relation → sum { ("<" | "<=" | ">" | ">=") sum }
    sum      → term { ("+" | "-") term }
    term     → unary { ("*" | "/" | "%") unary }
    unary    → ("not" | "-") unary | factor
    factor   → INT | FLOAT | STRING | "true" | "false" | ID | "(" expr ")"

## Architecture
    app.py (Streamlit) → compiler.py → lexer.py → parser.py → semantic.py
