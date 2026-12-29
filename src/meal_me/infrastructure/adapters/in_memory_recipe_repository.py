"""In-memory implementation of the recipe repository port."""

from decimal import Decimal

from meal_me.domain import Ingredient, Recipe


class InMemoryRecipeRepository:
    def __init__(self) -> None:
        self._recipes: list[Recipe] = [
            Recipe(
                name="Tomato pasta",
                ingredients=[
                    Ingredient(name="pasta", amount=Decimal("200"), unit="g"),
                    Ingredient(name="tomato sauce", amount=Decimal("300"), unit="ml"),
                    Ingredient(name="basil"),
                ],
                steps=[
                    "Cook the pasta according to the package directions.",
                    "Warm the tomato sauce in a pan.",
                    "Drain the pasta, then toss it with the sauce and basil.",
                ],
            ),
            Recipe(
                name="Chicken rice bowl",
                ingredients=[
                    Ingredient(name="chicken breast", amount=Decimal("250"), unit="g"),
                    Ingredient(name="rice", amount=Decimal("150"), unit="g"),
                    Ingredient(name="broccoli", amount=Decimal("200"), unit="g"),
                ],
                steps=[
                    "Cook the rice according to the package directions.",
                    "Cook the chicken until fully cooked.",
                    "Steam the broccoli until tender, then serve with the chicken and rice.",
                ],
            ),
            Recipe(
                name="Berry overnight oats",
                ingredients=[
                    Ingredient(name="rolled oats", amount=Decimal("60"), unit="g"),
                    Ingredient(name="milk", amount=Decimal("150"), unit="ml"),
                    Ingredient(name="berries", amount=Decimal("100"), unit="g"),
                ],
                steps=[
                    "Combine the oats and milk in a container.",
                    "Refrigerate overnight.",
                    "Top with berries before serving.",
                ],
            ),
        ]

    def list_recipes(self) -> list[Recipe]:
        return list(self._recipes)
