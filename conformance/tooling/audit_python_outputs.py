"""Conservatively flag literal canonical-output assertions in Python tests.

This audit intentionally does not infer aliases, parameterized expectations,
helper results, or dynamically constructed values. Its allowlist is exact by
path, test function, and string, and every entry requires a review reason.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_CALLS = {
    "render",
    "render_currency",
    "render_request",
    "realize",
    "realize_currency",
}

ALLOWLIST: dict[tuple[str, str, str], str] = {
    (
        "tests/test_coverage_paths.py",
        "test_generic_baseline_renderer_preserves_typed_values",
        "42",
    ): "GenericLocaleRenderer's unknown-locale identity output is a language-neutral integer passthrough.",
    (
        "tests/test_coverage_paths.py",
        "test_generic_baseline_renderer_preserves_typed_values",
        "0042",
    ): "GenericLocaleRenderer's unknown-locale identity output preserves digit lexical form.",
    (
        "tests/test_coverage_paths.py",
        "test_generic_baseline_renderer_preserves_typed_values",
        "1.20",
    ): "GenericLocaleRenderer's unknown-locale identity output preserves decimal scale.",
    (
        "tests/test_coverage_paths.py",
        "test_generic_baseline_renderer_preserves_typed_values",
        "2/3",
    ): "GenericLocaleRenderer's unknown-locale identity output preserves fraction lexical form.",
    (
        "tests/test_coverage_paths.py",
        "test_generic_baseline_renderer_preserves_typed_values",
        "42.",
    ): "GenericLocaleRenderer's unknown-locale ordinal fallback is a language-neutral numeric form.",
}


@dataclass(frozen=True)
class LiteralOutputAssertion:
    path: str
    function: str
    line: int
    expected: str


def _output_call(node: ast.AST) -> bool:
    if not isinstance(node, ast.Call):
        return False
    if isinstance(node.func, ast.Name):
        return node.func.id in OUTPUT_CALLS
    return isinstance(node.func, ast.Attribute) and node.func.attr == "render"


def _output_expression(node: ast.AST) -> bool:
    if _output_call(node):
        return True
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "text"
        and _output_call(node.value)
    )


def find_literal_output_assertions(
    source: str, *, path: str
) -> tuple[LiteralOutputAssertion, ...]:
    tree = ast.parse(source, filename=path)
    parents = {
        child: parent
        for parent in ast.walk(tree)
        for child in ast.iter_child_nodes(parent)
    }
    findings = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Assert) or not isinstance(node.test, ast.Compare):
            continue
        operands = [node.test.left, *node.test.comparators]
        for operator, left, right in zip(
            node.test.ops, operands[:-1], operands[1:], strict=True
        ):
            if not isinstance(operator, ast.Eq):
                continue
            if _output_expression(left) and isinstance(right, ast.Constant):
                expected = right.value
            elif _output_expression(right) and isinstance(left, ast.Constant):
                expected = left.value
            else:
                continue
            if not isinstance(expected, str):
                continue

            parent = node
            function = "<module>"
            while parent in parents:
                parent = parents[parent]
                if isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    function = parent.name
                    break
            findings.append(
                LiteralOutputAssertion(path, function, node.lineno, expected)
            )

    return tuple(
        sorted(findings, key=lambda item: (item.path, item.line, item.expected))
    )


def audit_test_tree(root: Path = ROOT) -> tuple[LiteralOutputAssertion, ...]:
    findings = []
    tests_root = root / "tests"
    for path in sorted(tests_root.rglob("test_*.py")):
        relative_path = path.relative_to(root).as_posix()
        for finding in find_literal_output_assertions(
            path.read_text(encoding="utf-8"), path=relative_path
        ):
            key = (finding.path, finding.function, finding.expected)
            if key not in ALLOWLIST:
                findings.append(finding)
    return tuple(findings)


def main() -> int:
    findings = audit_test_tree()
    if findings:
        for finding in findings:
            print(
                f"{finding.path}:{finding.line}: {finding.function} compares a "
                f"renderer result with {finding.expected!r}"
            )
        print(
            "Move portable linguistic expectations to conformance TOML, or add "
            "a reviewed exact allowlist entry with a reason."
        )
        return 1
    print(
        "No unreviewed literal renderer-output assertions found; "
        f"{len(ALLOWLIST)} reviewed language-neutral assertions are allowlisted."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
