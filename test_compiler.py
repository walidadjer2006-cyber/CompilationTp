import unittest
from compiler import analyze

VALID = {
    "declarations": "int x = 1; float y; y = x; bool b = true; string s = \"a\";",
    "arithmetic": "int x = (2 + 3) * 4 % 5; float y = x / 2.0;",
    "io": "int n; read n; print n + 1;",
    "control": "int i = 0; while (i < 3) { if (i == 1) { print i; } else { print 0; } i = i + 1; }",
}
INVALID = {
    "lexical": ["int x = 5 @;", "string s = \"abc;", "int 2abc;"],
    "syntax": ["int x = 5", "if x > 1 { print x; }", "x = (1 + ;", "while (true) { print 1;"],
    "semantic": ["x = 1;", "int x; int x;", "int x = \"a\";", "print 1 + true;", "if (5) { print 1; }"],
}

class Tests(unittest.TestCase):
    def test_valid(self):
        for name, code in VALID.items():
            with self.subTest(name):
                r = analyze(code)
                self.assertEqual(r["lexical"] + r["syntax"] + r["semantic"], [])

    def test_invalid(self):
        for phase, cases in INVALID.items():
            for code in cases:
                with self.subTest(code):
                    self.assertTrue(analyze(code)[phase])

if __name__ == "__main__":
    unittest.main()
