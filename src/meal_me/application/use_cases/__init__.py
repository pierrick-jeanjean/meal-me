"""Application use cases."""

from meal_me.application.use_cases.recipe_use_cases import (
    ListRecipesUseCase,
    SuggestRecipesUseCase,
)

__all__ = ["ListRecipesUseCase", "SuggestRecipesUseCase"]
