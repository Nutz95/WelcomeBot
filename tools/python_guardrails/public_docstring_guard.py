"""Require docstrings on public classes, functions, and methods."""

import ast
from pathlib import Path

from python_guardrails.guard_violation import GuardViolation
from python_guardrails.scan_paths import (
    DEFAULT_SKIPPED_PARTS,
    iter_python_files,
    preceding_lines_contain_marker,
)

SOLID_PUBLIC_DOCSTRING_MARKER = "solid-public-docstring:"


class PublicDocstringGuard:
    """Fail when a public API symbol has no docstring."""

    def __init__(
        self,
        skipped_parts: frozenset[str] | None = None,
        skip_tests: bool = True,
    ) -> None:
        self._skipped_parts = skipped_parts or DEFAULT_SKIPPED_PARTS
        self._skip_tests = skip_tests

    def check(self, roots: list[Path]) -> list[GuardViolation]:
        """Scan roots and return missing-docstring violations."""
        violations: list[GuardViolation] = []
        for path in iter_python_files(
            roots,
            skipped_parts=self._skipped_parts,
            skip_tests=self._skip_tests,
        ):
            violations.extend(self._check_file(path))
        return violations

    def _check_file(self, path: Path) -> list[GuardViolation]:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        try:
            tree = ast.parse(source, filename=str(path))
        except SyntaxError as error:
            return [GuardViolation(path=path, kind="syntax_error", detail=str(error))]

        found: list[GuardViolation] = []
        for node in ast.walk(tree):
            api_node = self._is_public_api_node(node)
            if api_node is None:
                continue
            if preceding_lines_contain_marker(
                lines, int(api_node.lineno or 0), SOLID_PUBLIC_DOCSTRING_MARKER
            ):
                continue
            if ast.get_docstring(api_node) is not None:
                continue
            found.append(
                GuardViolation(
                    path=path,
                    kind="missing_public_docstring",
                    detail=(
                        f"line {api_node.lineno}: public {type(api_node).__name__} "
                        f"{api_node.name} needs a docstring"
                    ),
                )
            )
        return found

    def _is_public_api_node(
        self, node: ast.AST
    ) -> ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef | None:
        if isinstance(node, ast.ClassDef) and self._is_public_name(node.name):
            return node
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and self._is_public_name(
            node.name
        ):
            return node
        return None

    def _is_public_name(self, name: str) -> bool:
        return not name.startswith("_")
