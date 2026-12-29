from decimal import Decimal

import pytest

from meal_me.domain import Ingredient, Recipe


def test_recipe_stores_a_name_and_typed_ingredients() -> None:
    ingredients = [
        Ingredient(name="pasta", amount=Decimal("200"), unit="g"),
        Ingredient(name="tomatoes"),
    ]
    steps = ["Boil the pasta.", "Stir in the sauce."]
    recipe = Recipe(name="Tomato pasta", ingredients=ingredients, steps=steps)

    assert recipe.name == "Tomato pasta"
    assert recipe.ingredients == ingredients
    assert recipe.steps == steps
    assert recipe.ingredients[0].amount == Decimal("200")
    assert recipe.ingredients[0].unit == "g"
    assert recipe.ingredients[1].amount is None
    assert recipe.ingredients[1].unit is None


def test_recipe_and_its_ingredients_are_mutable() -> None:
    recipe = Recipe(
        name="Tomato pasta",
        ingredients=[Ingredient(name="pasta")],
        steps=["Boil the pasta."],
    )

    recipe.name = "Fresh tomato pasta"
    recipe.ingredients.append(Ingredient(name="tomatoes"))
    recipe.steps.append("Stir in the tomatoes.")

    assert recipe.name == "Fresh tomato pasta"
    assert [ingredient.name for ingredient in recipe.ingredients] == ["pasta", "tomatoes"]
    assert recipe.steps == ["Boil the pasta.", "Stir in the tomatoes."]


@pytest.mark.parametrize("name", ["", " ", "\t"])
def test_recipe_requires_a_non_empty_name(name: str) -> None:
    with pytest.raises(ValueError, match="name"):
        Recipe(
            name=name,
            ingredients=[Ingredient(name="pasta")],
            steps=["Boil the pasta."],
        )


def test_recipe_requires_at_least_one_ingredient() -> None:
    with pytest.raises(ValueError, match="ingredient"):
        Recipe(name="Tomato pasta", ingredients=[], steps=["Boil the pasta."])


def test_recipe_requires_at_least_one_step() -> None:
    with pytest.raises(ValueError, match="step"):
        Recipe(name="Tomato pasta", ingredients=[Ingredient(name="pasta")], steps=[])


def test_recipe_rejects_blank_steps() -> None:
    with pytest.raises(ValueError, match="step"):
        Recipe(
            name="Tomato pasta",
            ingredients=[Ingredient(name="pasta")],
            steps=[" "],
        )


@pytest.mark.parametrize("name", ["", " ", "\t"])
def test_ingredient_requires_a_non_empty_name(name: str) -> None:
    with pytest.raises(ValueError, match="name"):
        Ingredient(name=name)
