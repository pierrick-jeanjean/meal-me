# MealMe

MealMe is a Python project. Application code lives in `src/meal_me`, with tests
in `tests/`.

## Architecture

The project uses a strict Clean Architecture and ports-and-adapters structure:

```text
src/meal_me/
  domain/                 # Business entities, value objects, and domain rules
  application/
    ports/                # Interfaces implemented by infrastructure adapters
    use_cases/            # Application workflows
  infrastructure/
    adapters/             # External systems and persistence implementations
  presentation/
    cli/                  # CLI entry points
  bootstrap.py            # Composition root and dependency wiring
```

Dependency direction is inward:

```text
presentation -> application -> domain
infrastructure -> application -> domain
```

The `domain` and `application` packages must not import framework or infrastructure
modules. Dependencies enter the application through protocols in
`application/ports`. Implementations belong in `infrastructure/adapters`.
The composition root is the only place that constructs concrete adapters and
wires them to use cases.

The domain currently includes a mutable `Recipe` model with a name and a list of
typed `Ingredient` values. Each ingredient has a name and optional amount and
unit. Recipe and ingredient names cannot be blank, and a recipe must have at
least one ingredient.

## Requirements

- Python 3.11 or newer
- pip
- A `.env` file in the working directory when starting the CLI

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

Start the CLI with `meal-me`. It loads `.env` from the current working
directory and reports an error if the file is missing. Variables already set
in the process environment take precedence over values in `.env`.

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
