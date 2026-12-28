"""Application ports for recipe persistence."""

from typing import Protocol

from meal_me.domain import Recipe


class RecipeRepository(Protocol):
    def list_recipes(self) -> list[Recipe]: ...
