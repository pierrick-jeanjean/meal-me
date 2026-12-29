"""Recipe domain model."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Ingredient:
    name: str
    amount: Decimal | None = None
    unit: str | None = None

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Ingredient name must not be empty.")


@dataclass
class Recipe:
    name: str
    ingredients: list[Ingredient]
    steps: list[str]

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Recipe name must not be empty.")
        if not self.ingredients:
            raise ValueError("Recipe must have at least one ingredient.")
        if not self.steps:
            raise ValueError("Recipe must have at least one step.")
        if any(not step.strip() for step in self.steps):
            raise ValueError("Recipe steps must not be empty.")
