import ast
from importlib.metadata import version
from pathlib import Path

import meal_me
import meal_me.application
import meal_me.application.ports
import meal_me.application.use_cases
import meal_me.bootstrap
import meal_me.domain
import meal_me.infrastructure
import meal_me.infrastructure.adapters
import meal_me.presentation
import meal_me.presentation.http


def test_installed_package_version_matches_project_metadata() -> None:
    assert meal_me.__version__ == version("meal-me")


def test_application_and_domain_do_not_import_infrastructure() -> None:
    source_root = Path(__file__).parents[1] / "src" / "meal_me"
    forbidden_import_roots = ("meal_me.infrastructure", "meal_me.presentation")

    for package in ("domain", "application"):
        package_root = source_root / package
        for python_file in package_root.rglob("*.py"):
            tree = ast.parse(python_file.read_text(encoding="utf-8"), filename=str(python_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imported_modules = tuple(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom):
                    imported_modules = (node.module or "",)
                else:
                    continue

                assert not any(
                    module == root or module.startswith(f"{root}.")
                    for module in imported_modules
                    for root in forbidden_import_roots
                )
