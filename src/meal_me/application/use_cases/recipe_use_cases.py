"""Recipe application workflows."""

from meal_me.application.ports import RecipeRepository
from meal_me.domain import Recipe


class ListRecipesUseCase:
    def __init__(self, repository: RecipeRepository) -> None:
        self.repository = repository

    def execute(self) -> list[Recipe]:
        return self.repository.list_recipes()
