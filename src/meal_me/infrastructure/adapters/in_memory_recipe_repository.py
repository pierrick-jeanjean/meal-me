"""In-memory implementation of the recipe repository port."""

from meal_me.domain import Recipe


class InMemoryRecipeRepository:
    def __init__(self) -> None:
        self._recipes: list[Recipe] = []

    def list_recipes(self) -> list[Recipe]:
        return list(self._recipes)
