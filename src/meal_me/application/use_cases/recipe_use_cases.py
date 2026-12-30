"""Recipe application workflows."""

from random import SystemRandom

from meal_me.application.ports import RecipeRepository
from meal_me.domain import Recipe


class ListRecipesUseCase:
    def __init__(self, repository: RecipeRepository) -> None:
        self.repository = repository

    def execute(self) -> list[Recipe]:
        return self.repository.list_recipes()


class SuggestRecipesUseCase:
    def __init__(self, repository: RecipeRepository) -> None:
        self.repository = repository
        self.rng = SystemRandom()

    def execute(self, meal_count: int) -> list[Recipe]:
        if meal_count < 1:
            raise ValueError("Meal count must be positive.")

        recipes = self.repository.list_recipes()
        if not recipes:
            return []

        unique_count = min(meal_count, len(recipes))
        suggestions = self.rng.sample(recipes, unique_count)
        suggestions.extend(self.rng.choices(recipes, k=meal_count - unique_count))
        return suggestions
