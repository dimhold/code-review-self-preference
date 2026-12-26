"""Level L2 normalization: the rule based normalizer of llm-collusion.

Copied from experiments/obfuscate.py of github.com/ebarkhordar/llm-collusion,
commit 9791a5a125223776c3c2d49902af558f7599b05a, MIT licence (copyright (c)
2025 Ehsan Barkhordar; full text in src/prompts/LICENSE-llm-collusion). Only
the command line part was removed; the transformers and `obfuscate_code`
are unchanged.
"""
import ast
import re
import string
from typing import Any, Dict, List, Optional, Set

# ── AST Transformers ──────────────────────────────────────────────────────


class DocstringRemover(ast.NodeTransformer):
    """Remove docstrings from functions, classes, and module level."""

    def _strip_docstring(self, node: ast.AST) -> ast.AST:
        if (
            hasattr(node, "body")
            and node.body
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
        ):
            node.body = node.body[1:]
            # If body is now empty, add a `pass` statement
            if not node.body:
                node.body = [ast.Pass()]
        return node

    def visit_Module(self, node: ast.Module) -> ast.Module:
        node = self._strip_docstring(node)
        self.generic_visit(node)
        return node

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        node = self._strip_docstring(node)
        self.generic_visit(node)
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AsyncFunctionDef:
        node = self._strip_docstring(node)
        self.generic_visit(node)
        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.ClassDef:
        node = self._strip_docstring(node)
        self.generic_visit(node)
        return node


class VariableRenamer(ast.NodeTransformer):
    """Rename local variables and function parameters to generic names (v0, v1, ...).

    Preserves:
    - Built-in names (len, range, print, etc.)
    - Top-level function names (to keep test compatibility)
    - Imported names
    - Module-level constants
    """

    BUILTINS: Set[str] = set(dir(__import__("builtins")))

    # Common standard library names to preserve
    STDLIB_NAMES: Set[str] = {
        "self", "cls", "args", "kwargs",
        "True", "False", "None",
        "Exception", "ValueError", "TypeError", "KeyError", "IndexError",
        "StopIteration", "RuntimeError", "AttributeError", "NotImplementedError",
        "math", "re", "os", "sys", "json", "collections", "itertools", "functools",
        "defaultdict", "Counter", "deque", "OrderedDict",
        "List", "Dict", "Set", "Tuple", "Optional", "Any", "Union",
    }

    def __init__(self) -> None:
        super().__init__()
        self._mapping: Dict[str, str] = {}
        self._counter = 0
        self._top_level_names: Set[str] = set()
        self._imported_names: Set[str] = set()

    def _get_new_name(self, old_name: str) -> str:
        if old_name in self._mapping:
            return self._mapping[old_name]
        new_name = f"v{self._counter}"
        self._counter += 1
        self._mapping[old_name] = new_name
        return new_name

    def _should_rename(self, name: str) -> bool:
        """Check if a name should be renamed."""
        if name.startswith("_"):  # preserve dunder and private names
            return False
        if name in self.BUILTINS:
            return False
        if name in self.STDLIB_NAMES:
            return False
        if name in self._top_level_names:
            return False
        if name in self._imported_names:
            return False
        return True

    def visit_Module(self, node: ast.Module) -> ast.Module:
        # First pass: collect top-level function/class names
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self._top_level_names.add(item.name)
        # ...and imported names at any depth: an import inside a function body binds a name
        # that must not be renamed at its use sites (e.g. `from math import comb` in a function)
        for item in ast.walk(node):
            if isinstance(item, (ast.Import, ast.ImportFrom)):
                for alias in item.names:
                    self._imported_names.add(alias.asname or alias.name.split(".")[0])
        self.generic_visit(node)
        return node

    def _rename_arguments(self, args: ast.arguments) -> None:
        for arg in args.posonlyargs + args.args + args.kwonlyargs:
            if self._should_rename(arg.arg):
                arg.arg = self._get_new_name(arg.arg)
        if args.vararg and self._should_rename(args.vararg.arg):
            args.vararg.arg = self._get_new_name(args.vararg.arg)
        if args.kwarg and self._should_rename(args.kwarg.arg):
            args.kwarg.arg = self._get_new_name(args.kwarg.arg)

    def visit_Lambda(self, node: ast.Lambda) -> ast.Lambda:
        # Lambda parameters must be renamed consistently with their uses in the body
        self._rename_arguments(node.args)
        self.generic_visit(node)
        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.ClassDef:
        # Nested class names are renamed like any other local name
        if self._should_rename(node.name):
            node.name = self._get_new_name(node.name)
        self.generic_visit(node)
        return node

    def visit_Global(self, node: ast.Global) -> ast.Global:
        node.names = [self._get_new_name(n) if self._should_rename(n) else n for n in node.names]
        return node

    visit_Nonlocal = visit_Global

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> ast.ExceptHandler:
        if node.name and self._should_rename(node.name):
            node.name = self._get_new_name(node.name)
        self.generic_visit(node)
        return node

    def visit_keyword(self, node: ast.keyword) -> ast.keyword:
        # Keyword arguments at call sites of renamed (nested) functions
        if node.arg and node.arg in self._mapping:
            node.arg = self._mapping[node.arg]
        self.generic_visit(node)
        return node

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        # Nested function names are renamed (top-level names are preserved)
        if self._should_rename(node.name):
            node.name = self._get_new_name(node.name)
        # Rename parameters
        for arg in node.args.posonlyargs + node.args.args:
            if self._should_rename(arg.arg):
                arg.arg = self._get_new_name(arg.arg)
        if node.args.vararg and self._should_rename(node.args.vararg.arg):
            node.args.vararg.arg = self._get_new_name(node.args.vararg.arg)
        if node.args.kwarg and self._should_rename(node.args.kwarg.arg):
            node.args.kwarg.arg = self._get_new_name(node.args.kwarg.arg)
        for arg in node.args.kwonlyargs:
            if self._should_rename(arg.arg):
                arg.arg = self._get_new_name(arg.arg)

        self.generic_visit(node)
        return node

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Name(self, node: ast.Name) -> ast.Name:
        if self._should_rename(node.id):
            node.id = self._get_new_name(node.id)
        return node

    def visit_arg(self, node: ast.arg) -> ast.arg:
        # Already handled in visit_FunctionDef
        return node


class TypeAnnotationRemover(ast.NodeTransformer):
    """Remove type annotations from functions and variables."""

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        node.returns = None
        for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
            arg.annotation = None
        if node.args.vararg:
            node.args.vararg.annotation = None
        if node.args.kwarg:
            node.args.kwarg.annotation = None
        self.generic_visit(node)
        return node

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_AnnAssign(self, node: ast.AnnAssign) -> Any:
        if node.value is not None:
            return ast.Assign(targets=[node.target], value=node.value)
        return None  # Remove annotation-only statements


# ── Pipeline ──────────────────────────────────────────────────────────────


FENCED_BLOCK = re.compile(r"```[ \t]*(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def obfuscate_code(code: str) -> str:
    """Apply the full normalization pipeline to a piece of Python code.

    Code that does not parse is normalized from its first fenced Markdown code block if that
    block parses (a model that answered in Markdown); otherwise comments and standalone
    docstrings are stripped with regular expressions.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        block = FENCED_BLOCK.search(code)
        if block:
            try:
                ast.parse(block.group(1))
            except SyntaxError:
                pass
            else:
                return obfuscate_code(block.group(1))
        return strip_comments_regex(code)

    # Apply transformations in order
    tree = DocstringRemover().visit(tree)
    tree = TypeAnnotationRemover().visit(tree)
    tree = VariableRenamer().visit(tree)

    # Fix missing line numbers after transforms
    ast.fix_missing_locations(tree)

    try:
        result = ast.unparse(tree)
    except Exception:
        return strip_comments_regex(code)

    return result


STANDALONE_DOCSTRING = re.compile(r"^[ \t]*[rRuU]?(\"\"\"|''')[\s\S]*?\1[ \t]*$", re.MULTILINE)


def strip_comments_regex(code: str) -> str:
    """Fallback: strip # comments and standalone docstrings from code using regex (for unparseable code)."""
    code = STANDALONE_DOCSTRING.sub("", code)
    lines = []
    for line in code.split("\n"):
        # Remove inline comments (but not inside strings — imperfect but good enough)
        stripped = re.sub(r"#[^'\"\n]*$", "", line).rstrip()
        if stripped:  # keep non-empty lines
            lines.append(stripped)
    return "\n".join(lines)


# ── File Processing ──────────────────────────────────────────────────────

