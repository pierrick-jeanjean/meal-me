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
    http/                 # FastAPI web application and templates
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

The domain currently includes a mutable `Recipe` model with a name, a list of
typed `Ingredient` values, and an ordered list of preparation steps. Each
ingredient has a name and optional amount and unit. Recipe and ingredient names
cannot be blank, recipes must have at least one ingredient and one non-blank
step.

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

Start the web server with `meal-me`, then open
<http://127.0.0.1:8000>.

For development with automatic reload:

```powershell
uvicorn meal_me.bootstrap:app --reload
```

Recipes are currently read-only. The in-memory repository resets whenever the
server restarts. A future persistence adapter can replace it without changing
the domain or application layers.

Use the meal-count form on the home page to generate recipe suggestions. Recipes
are selected randomly without repeats when possible; if the requested count is
larger than the available recipe catalog, suggestions may repeat to match it.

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
