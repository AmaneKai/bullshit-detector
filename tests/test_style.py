import ast
import io
import tokenize
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILES = sorted(
    path
    for path in ROOT.glob("**/*.py")
    if not {".venv", ".ruff_cache", "notebooks"} & set(path.relative_to(ROOT).parts)
)
MAX_NESTING = 3
BLOCKS = (ast.If, ast.For, ast.While, ast.With, ast.Try, ast.Match)
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)


def nesting_depth(node: ast.AST, depth: int = 0) -> int:
    deepest = depth
    for child in ast.iter_child_nodes(node):
        if isinstance(child, SCOPES):
            continue
        is_elif = isinstance(node, ast.If) and isinstance(child, ast.If) and node.orelse == [child]
        step = 1 if isinstance(child, BLOCKS) and not is_elif else 0
        deepest = max(deepest, nesting_depth(child, depth + step))
    return deepest


@pytest.mark.parametrize("path", SOURCE_FILES, ids=lambda path: str(path.relative_to(ROOT)))
def test_no_comments(path: Path) -> None:
    tokens = tokenize.generate_tokens(io.StringIO(path.read_text()).readline)
    comments = [token.start[0] for token in tokens if token.type == tokenize.COMMENT]
    assert not comments, f"comments on lines {comments}"


@pytest.mark.parametrize("path", SOURCE_FILES, ids=lambda path: str(path.relative_to(ROOT)))
def test_no_docstrings(path: Path) -> None:
    documented = [
        getattr(node, "name", "module")
        for node in ast.walk(ast.parse(path.read_text()))
        if isinstance(node, SCOPES) and ast.get_docstring(node)
    ]
    assert not documented, f"docstrings in {documented}"


@pytest.mark.parametrize("path", SOURCE_FILES, ids=lambda path: str(path.relative_to(ROOT)))
def test_nesting_stays_within_the_limit(path: Path) -> None:
    too_deep = [
        f"{node.name} (depth {nesting_depth(node)})"
        for node in ast.walk(ast.parse(path.read_text()))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and nesting_depth(node) > MAX_NESTING
    ]
    assert not too_deep, f"deeper than {MAX_NESTING} levels: {too_deep}"
