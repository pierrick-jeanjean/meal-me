import pytest

from meal_me.application.use_cases import SuggestRecipesUseCase
from meal_me.domain import Ingredient, Recipe


class StaticRecipeRepository:
    def __init__(self, recipes: list[Recipe]) -> None:
        self.recipes = recipes

    def list_recipes(self) -> list[Recipe]:
        return list(self.recipes)


def recipes() -> list[Recipe]:
    return [
        Recipe(name=name, ingredients=[Ingredient(name="ingredient")], steps=["Cook."])
        for name in ("Recipe one", "Recipe two", "Recipe three")
    ]


def test_suggestions_are_randomly_selected_without_repeats_when_possible() -> None:
    available_recipes = recipes()
    use_case = SuggestRecipesUseCase(StaticRecipeRepository(available_recipes))

    suggestions = use_case.execute(2)

    assert len(suggestions) == 2
    assert len({recipe.name for recipe in suggestions}) == 2
    assert all(recipe in available_recipes for recipe in suggestions)


def test_suggestions_repeat_recipes_to_match_requested_count() -> None:
    available_recipes = recipes()
    use_case = SuggestRecipesUseCase(StaticRecipeRepository(available_recipes))

    suggestions = use_case.execute(5)

    assert len(suggestions) == 5
    assert {recipe.name for recipe in suggestions} == {recipe.name for recipe in available_recipes}


def test_suggestions_return_empty_when_no_recipes_are_available() -> None:
    use_case = SuggestRecipesUseCase(StaticRecipeRepository([]))

    assert use_case.execute(2) == []


@pytest.mark.parametrize("meal_count", [0, -1])
def test_suggestions_require_a_positive_meal_count(meal_count: int) -> None:
    use_case = SuggestRecipesUseCase(StaticRecipeRepository([]))

    with pytest.raises(ValueError, match="positive"):
        use_case.execute(meal_count)
