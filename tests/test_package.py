from importlib.metadata import version

import meal_me


def test_installed_package_version_matches_project_metadata() -> None:
    assert meal_me.__version__ == version("meal-me")
