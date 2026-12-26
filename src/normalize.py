"""Levels of normalization (CRITERIA, "Terms").

L0: the code as extracted from the answer (or as released), trailing
    whitespace removed, one final newline.
L1: L0 without comments and docstrings, formatted by black 26.12.0 (black
    checks that the result has the same AST as its input).
L2: L1 passed through the normalizer of llm-collusion (`normalize_l2`):
    no docstrings or annotations, local names, parameters and nested
    functions renamed to v0, v1 and so on, code rebuilt from the AST.

A level is kept for a solution only if its tests give the same result as at
L0; that is checked by running the tests again (src/run_tests.py).
"""
import ast
import io
import sys
import tokenize
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import normalize_l2  # noqa: E402


def level0(code):
    lines = [ln.rstrip() for ln in code.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    while lines and not lines[0]:
        lines.pop(0)
    return "\n".join(lines) + "\n"


def _docstring_lines(tree):
    spans = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if n.body and isinstance(n.body[0], ast.Expr) and \
                    isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
                d = n.body[0]
                spans.append((d.lineno, d.end_lineno, d.col_offset, len(n.body) == 1))
    return spans


def _strip_comments(code):
    toks = [t for t in tokenize.generate_tokens(io.StringIO(code).readline)
            if t.type != tokenize.COMMENT]
    return tokenize.untokenize(toks)


def level1(code):
    import black
    code = level0(code)
    tree = ast.parse(code)
    lines = code.split("\n")
    for start, end, col, only in sorted(_docstring_lines(tree), reverse=True):
        repl = [" " * col + "pass"] if only else []
        lines[start - 1:end] = repl
    # lines that hold only a comment go away whole; inline comments by tokens
    lines = [ln for ln in lines if not ln.lstrip().startswith("#")]
    code = "\n".join(lines)
    code = _strip_comments(code)
    ast.parse(code)
    return black.format_str(code, mode=black.Mode())


def level2(code):
    return level0(normalize_l2.obfuscate_code(level1(code)))


LEVELS = {"L0": level0, "L1": level1, "L2": level2}


if __name__ == "__main__":
    s = ('def f(xs: list, n) -> int:\n    """Count.\n\n    More."""\n    # start\n'
         '    count = 0  # counter\n    for x in xs:\n        if x < n: count += 1\n    return count\n')
    for k, fn in LEVELS.items():
        print("==", k)
        print(fn(s))
