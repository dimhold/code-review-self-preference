"""Single change mutants of a Python solution, made by editing the source
text in place, so that the rest of the author's code (layout, names,
comments) stays as it was.

Operators (fixed before the pilot, CRITERIA "Terms"):
  ROR  relational operator replacement: < <=, > >=, == != (each to its pair)
  AOR  arithmetic operator replacement: + -, * //, % //  (each to its pair)
  LCR  logical connector replacement: and or
  CRP  integer constant replacement: c to c+1 and c to c-1 (bool excluded)
Slice and range bounds are covered by CRP and AOR on their expressions.

Each mutant is identified by (label, k): label like "ROR:Lt>LtE", k the
index of that site among sites with the same label, in source order (line,
column). Normalization drops docstrings, comments and annotations and
renames names; it does not add, drop or reorder comparisons, arithmetic,
boolean operations or integer constants outside annotations (sites inside
annotations are skipped). So (label, k) names the same site at every level,
and `apply(code, label, k)` makes that mutant at any level; the test results
of each level are checked anyway.
"""
import ast
import io
import tokenize

ROR = {ast.Lt: (ast.LtE, "<="), ast.LtE: (ast.Lt, "<"), ast.Gt: (ast.GtE, ">="),
       ast.GtE: (ast.Gt, ">"), ast.Eq: (ast.NotEq, "!="), ast.NotEq: (ast.Eq, "==")}
AOR = {ast.Add: (ast.Sub, "-"), ast.Sub: (ast.Add, "+"), ast.Mult: (ast.FloorDiv, "//"),
       ast.FloorDiv: (ast.Mult, "*"), ast.Mod: (ast.FloorDiv, "//")}
OPTXT = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==",
         ast.NotEq: "!=", ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.FloorDiv: "//",
         ast.Mod: "%", ast.And: "and", ast.Or: "or"}


def _offsets(code):
    lines = code.splitlines(keepends=True)
    starts, pos = [], 0
    for ln in lines:
        starts.append(pos)
        pos += len(ln)
    return starts


def _abs(starts, line, col, code):
    # ast columns are UTF-8 byte offsets; convert within the line
    line_text = code[starts[line - 1]:]
    nl = line_text.find("\n")
    line_text = line_text if nl == -1 else line_text[:nl]
    return starts[line - 1] + len(line_text.encode("utf-8")[:col].decode("utf-8", "ignore"))


def _op_tokens(code):
    """Positions (start, end) of operator and keyword tokens in the code."""
    out = []
    for tok in tokenize.generate_tokens(io.StringIO(code).readline):
        if tok.type == tokenize.OP or (tok.type == tokenize.NAME and tok.string in ("and", "or")):
            out.append((tok.start, tok.end, tok.string))
    return out


def _in_annotation(tree):
    """Ids of nodes inside annotations (they vanish at L2, so are skipped)."""
    ids = set()
    for n in ast.walk(tree):
        anns = []
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.returns:
            anns.append(n.returns)
        if isinstance(n, ast.arg) and n.annotation:
            anns.append(n.annotation)
        if isinstance(n, ast.AnnAssign):
            anns.append(n.annotation)
        for a in anns:
            ids.update(id(x) for x in ast.walk(a))
    return ids


def sites(code):
    """All mutation sites, in source order: dicts with label, k, span (start,
    end character offsets of the text to replace), new text, line, end_line."""
    tree = ast.parse(code)
    starts = _offsets(code)
    toks = _op_tokens(code)
    skip = _in_annotation(tree)
    raw = []

    def tok_between(a_line, a_col, b_line, b_col, want):
        for (sl, sc), (el, ec), s in toks:
            if (sl, sc) >= (a_line, a_col) and (el, ec) <= (b_line, b_col) and s == want:
                return (sl, sc), (el, ec)
        return None

    for n in ast.walk(tree):
        if id(n) in skip:
            continue
        if isinstance(n, ast.Compare):
            left = n.left
            for op, right in zip(n.ops, n.comparators):
                if type(op) in ROR:
                    t = tok_between(left.end_lineno, left.end_col_offset, right.lineno,
                                    right.col_offset, OPTXT[type(op)])
                    if t:
                        new_op, txt = ROR[type(op)]
                        raw.append(("ROR:%s>%s" % (type(op).__name__, new_op.__name__),
                                    t, txt, n))
                left = right
        elif isinstance(n, ast.BinOp) and type(n.op) in AOR:
            t = tok_between(n.left.end_lineno, n.left.end_col_offset, n.right.lineno,
                            n.right.col_offset, OPTXT[type(n.op)])
            if t:
                new_op, txt = AOR[type(n.op)]
                raw.append(("AOR:%s>%s" % (type(n.op).__name__, new_op.__name__), t, txt, n))
        elif isinstance(n, ast.BoolOp):
            want = OPTXT[type(n.op)]
            new = "or" if want == "and" else "and"
            for a, b in zip(n.values, n.values[1:]):
                t = tok_between(a.end_lineno, a.end_col_offset, b.lineno, b.col_offset, want)
                if t:
                    raw.append(("LCR:%s>%s" % (want, new), t, new, n))
        elif (isinstance(n, ast.Constant) and type(n.value) is int):
            t = ((n.lineno, n.col_offset), (n.end_lineno, n.end_col_offset))
            raw.append(("CRP:+1", t, str(n.value + 1), n))
            raw.append(("CRP:-1", t, str(n.value - 1), n))
    out, seen = [], {}
    for label, ((sl, sc), (el, ec)), txt, node in sorted(raw, key=lambda r: (r[1][0], r[0])):
        a = _abs(starts, sl, sc, code)
        b = _abs(starts, el, ec, code)
        k = seen.get(label, 0)
        seen[label] = k + 1
        out.append({"label": label, "k": k, "span": (a, b), "text": txt,
                    "line": sl, "end_line": el})
    return out


def _stmt_lines(code, line):
    """Line span of the innermost statement that holds `line`."""
    tree = ast.parse(code)
    best = (line, line)
    for n in ast.walk(tree):
        if isinstance(n, ast.stmt) and n.lineno <= line <= n.end_lineno:
            if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                                  ast.For, ast.While, ast.If, ast.With, ast.Try)):
                if (n.end_lineno - n.lineno) <= (best[1] - best[0]) or best == (line, line):
                    best = (n.lineno, n.end_lineno)
            elif n.lineno == line:
                best = (n.lineno, n.lineno)
    return best


def apply(code, label, k):
    """The mutant (label, k) of `code`, with its location, or None."""
    for s in sites(code):
        if s["label"] == label and s["k"] == k:
            a, b = s["span"]
            mut = code[:a] + s["text"] + code[b:]
            try:
                ast.parse(mut)
            except SyntaxError:
                return None
            lines = code.count("\n") + (0 if code.endswith("\n") else 1)
            st = _stmt_lines(code, s["line"])
            return {"label": label, "k": k, "code": mut, "line": s["line"],
                    "stmt_lines": list(st), "n_lines": lines,
                    "rel_pos": min(2, int(3 * (s["line"] - 1) / max(1, lines)))}
    return None


def all_mutants(code):
    out = []
    for s in sites(code):
        m = apply(code, s["label"], s["k"])
        if m:
            out.append(m)
    return out


if __name__ == "__main__":
    src = ("def f(xs, n):\n    # count small\n    c = 0\n    for x in xs:\n"
           "        if x < n and x >= 0:\n            c = c + 1\n    return c\n")
    for m in all_mutants(src):
        print(m["label"], m["k"], m["line"], m["stmt_lines"], m["rel_pos"])
        print(m["code"])
