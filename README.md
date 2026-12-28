# MealMe

MealMe is a Python project. Application code lives in `src/meal_me`, with tests
in `tests/`.

## Requirements

- Python 3.11 or newer
- pip

## Set up

Create and activate a virtual environment, then install the package and its
development tools:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pre-commit install
```

On macOS or Linux, activate the environment with
`source .venv/bin/activate`.

## Development checks

```powershell
ruff check .
ruff format --check .
mypy src tests
pytest
pip-audit
pre-commit run --all-files
```

Use `ruff check --fix .` and `ruff format .` to apply lint and formatting fixes.
The CI workflow runs the checks and tests on Python 3.11, 3.12, and 3.13.
