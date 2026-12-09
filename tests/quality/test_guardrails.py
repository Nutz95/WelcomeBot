"""Fail the suite when SOLID python_guardrails find violations."""

from pathlib import Path

import pytest
from python_guardrails import assert_roots_clean


def test_source_guardrails() -> None:
    root = Path(__file__).resolve().parents[2]
    required_python = [root / "welcomebot", root / "maixcam"]
    missing = [str(path) for path in required_python if not path.is_dir()]
    if missing:
        pytest.fail(f"expected python roots missing: {', '.join(missing)}")
    assert_roots_clean(
        size_roots=[root / "welcomebot", root / "maixcam", root / "tests"],
        python_roots=required_python,
    )
