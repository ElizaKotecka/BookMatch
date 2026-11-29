"""Pakiet `application` (odpowiednik biblioteki `EShop.Application`) nie może zależeć od Django."""

import ast
from pathlib import Path

import pytest

APPLICATION_DIR = Path(__file__).resolve().parents[2] / "application"
FORBIDDEN_PREFIXES = ("django", "rest_framework", "drf_spectacular", "catalog", "bookmatch")


def _imported_modules(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            modules.append(node.module)
    return modules


@pytest.mark.parametrize(
    "source_file",
    sorted(APPLICATION_DIR.rglob("*.py")),
    ids=lambda p: str(p.relative_to(APPLICATION_DIR)),
)
def test_application_module_has_no_web_framework_imports(source_file):
    # Act
    forbidden = [m for m in _imported_modules(source_file) if m.split(".")[0] in FORBIDDEN_PREFIXES]

    # Assert
    assert forbidden == []
