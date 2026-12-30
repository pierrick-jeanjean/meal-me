import json
from decimal import Decimal

import pytest

from meal_me.application.ports import (
    ChatMessage,
    RecipeGeneration,
    RecipeGenerationError,
)
from meal_me.application.use_cases import ChatWithRecipeAssistantUseCase
from meal_me.domain import Ingredient, Recipe
from meal_me.infrastructure.adapters.in_memory_chat_history_repository import (
    InMemoryChatHistoryRepository,
)


def recipes() -> list[Recipe]:
    return [
        Recipe(
            name=f"AI recipe {index}",
            ingredients=[Ingredient(name="ingredient", amount=Decimal("100"), unit="g")],
            steps=["Cook the ingredients."],
        )
        for index in range(1, 3)
    ]


class FakeRecipeGenerator:
    def __init__(self, generation: RecipeGeneration) -> None:
        self.generation = generation
        self.calls: list[tuple[int, list[ChatMessage]]] = []

    def generate(self, meal_count: int, messages: list[ChatMessage]) -> RecipeGeneration:
        self.calls.append((meal_count, list(messages)))
        return RecipeGeneration(self.generation.message, self.generation.recipes[:meal_count])


def test_chat_use_case_keeps_context_and_stores_generated_recipes() -> None:
    available_recipes = recipes()
    generator = FakeRecipeGenerator(RecipeGeneration("Here are tailored meals.", available_recipes))
    history = InMemoryChatHistoryRepository()
    use_case = ChatWithRecipeAssistantUseCase(generator, history)

    first_response = use_case.execute("session-1", 2, "Vegetarian, please.")
    second_response = use_case.execute("session-1", 1, "Avoid mushrooms.")

    assert first_response.recipes == available_recipes
    assert second_response.recipes == available_recipes[:1]
    assert generator.calls[0] == (
        2,
        [ChatMessage(role="user", content="Vegetarian, please.")],
    )
    second_call_messages = generator.calls[1][1]
    assert [message.role for message in second_call_messages] == [
        "user",
        "assistant",
        "user",
    ]
    assistant_content = json.loads(second_call_messages[1].content)
    assert assistant_content["message"] == "Here are tailored meals."
    assert assistant_content["recipes"][0]["name"] == "AI recipe 1"
    assert second_call_messages[-1].content == "Avoid mushrooms."
    assert [message.role for message in history.get_messages("session-1")] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]


@pytest.mark.parametrize(
    ("session_id", "meal_count", "message"),
    [
        ("", 1, "Vegetarian"),
        ("session-1", 0, "Vegetarian"),
        ("session-1", 1, "   "),
    ],
)
def test_chat_use_case_rejects_invalid_input(
    session_id: str,
    meal_count: int,
    message: str,
) -> None:
    generator = FakeRecipeGenerator(RecipeGeneration("Reply", recipes()))
    history = InMemoryChatHistoryRepository()
    use_case = ChatWithRecipeAssistantUseCase(generator, history)

    with pytest.raises(ValueError):
        use_case.execute(session_id, meal_count, message)

    assert generator.calls == []


@pytest.mark.parametrize(
    ("meal_count", "generated_recipes", "error"),
    [
        (2, recipes()[:1], "exactly 2 recipes"),
        (1, [], "exactly 1 recipe"),
    ],
)
def test_chat_use_case_rejects_wrong_recipe_count_without_saving_history(
    meal_count: int,
    generated_recipes: list[Recipe],
    error: str,
) -> None:
    generator = FakeRecipeGenerator(RecipeGeneration("Reply", generated_recipes))
    history = InMemoryChatHistoryRepository()
    use_case = ChatWithRecipeAssistantUseCase(generator, history)

    with pytest.raises(RecipeGenerationError, match=error):
        use_case.execute("session-1", meal_count, "Vegetarian")

    assert history.get_messages("session-1") == []


def test_chat_use_case_rejects_an_empty_assistant_reply() -> None:
    generator = FakeRecipeGenerator(RecipeGeneration(" ", recipes()[:1]))
    history = InMemoryChatHistoryRepository()
    use_case = ChatWithRecipeAssistantUseCase(generator, history)

    with pytest.raises(RecipeGenerationError, match="empty"):
        use_case.execute("session-1", 1, "Vegetarian")

    assert history.get_messages("session-1") == []
