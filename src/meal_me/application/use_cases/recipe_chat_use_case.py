"""Recipe assistant chat workflow."""

import json

from meal_me.application.ports import (
    ChatHistoryRepository,
    ChatMessage,
    RecipeGeneration,
    RecipeGenerationError,
    RecipeGenerator,
)


class ChatWithRecipeAssistantUseCase:
    def __init__(
        self,
        generator: RecipeGenerator,
        history: ChatHistoryRepository,
    ) -> None:
        self.generator = generator
        self.history = history

    def execute(
        self,
        session_id: str,
        meal_count: int,
        message: str,
    ) -> RecipeGeneration:
        if not session_id.strip():
            raise ValueError("Chat session ID must not be empty.")
        if meal_count < 1:
            raise ValueError("Meal count must be positive.")
        if not message.strip():
            raise ValueError("Chat message must not be empty.")

        messages = self.history.get_messages(session_id)
        messages.append(ChatMessage(role="user", content=message.strip()))
        generation = self.generator.generate(meal_count, messages)
        if not generation.message.strip():
            raise RecipeGenerationError("The recipe assistant returned an empty reply.")
        if len(generation.recipes) != meal_count:
            recipe_label = "recipe" if meal_count == 1 else "recipes"
            raise RecipeGenerationError(
                f"The recipe assistant must generate exactly {meal_count} {recipe_label}."
            )

        messages.append(
            ChatMessage(
                role="assistant",
                content=self._serialize_generation(generation),
            )
        )
        self.history.save_messages(session_id, messages)
        return generation

    @staticmethod
    def _serialize_generation(generation: RecipeGeneration) -> str:
        return json.dumps(
            {
                "message": generation.message,
                "recipes": [
                    {
                        "name": recipe.name,
                        "ingredients": [
                            {
                                "name": ingredient.name,
                                "amount": (
                                    str(ingredient.amount)
                                    if ingredient.amount is not None
                                    else None
                                ),
                                "unit": ingredient.unit,
                            }
                            for ingredient in recipe.ingredients
                        ],
                        "steps": recipe.steps,
                    }
                    for recipe in generation.recipes
                ],
            },
            ensure_ascii=False,
        )
