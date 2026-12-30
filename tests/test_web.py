import pytest
from fastapi.testclient import TestClient

import meal_me.presentation.http as http
from meal_me.application.ports import (
    ChatMessage,
    RecipeGeneration,
    RecipeGenerationError,
)
from meal_me.bootstrap import create_app
from meal_me.domain import Ingredient, Recipe
from meal_me.infrastructure.adapters.in_memory_chat_history_repository import (
    InMemoryChatHistoryRepository,
)
from meal_me.presentation.http import create_http_app


class FakeRecipeGenerator:
    def __init__(self) -> None:
        self.calls: list[tuple[int, list[ChatMessage]]] = []

    def generate(self, meal_count: int, messages: list[ChatMessage]) -> RecipeGeneration:
        self.calls.append((meal_count, list(messages)))
        recipes = [
            Recipe(
                name=f"AI recipe {index}",
                ingredients=[Ingredient(name="beans")],
                steps=["Cook the beans."],
            )
            for index in range(1, meal_count + 1)
        ]
        return RecipeGeneration(f"Tailored for: {messages[-1].content}", recipes)


class FailingRecipeGenerator:
    def generate(self, meal_count: int, messages: list[ChatMessage]) -> RecipeGeneration:
        raise RecipeGenerationError("Ollama is unavailable.")


def test_home_page_starts_without_generated_recipes() -> None:
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    assert "MealMe" in response.text
    assert '<form class="suggestion-form" id="recipe-chat">' in response.text
    assert 'type="number"' in response.text
    assert 'name="meals"' in response.text
    assert 'min="1"' in response.text
    assert 'id="recipe-chat"' in response.text
    assert 'id="chat-message"' in response.text
    assert 'type="submit">Submit</button>' in response.text
    assert "Add a recipe" not in response.text
    assert "<h2>Recipes</h2>" in response.text
    assert '<li class="recipe-card">' not in response.text
    assert "No recipes yet." not in response.text
    assert "Tomato pasta" not in response.text


def test_home_page_uses_responsive_recipe_styles() -> None:
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    assert ".recipe-grid" in response.text
    assert "@media (max-width: 640px)" in response.text


def test_home_page_does_not_show_random_catalog_suggestions() -> None:
    client = TestClient(create_app())

    response = client.get("/?meals=2")

    assert response.status_code == 200
    assert "Meal suggestions" not in response.text
    assert '<li class="recipe-card">' not in response.text
    assert "Tomato pasta" not in response.text


def test_home_page_rejects_a_non_positive_meal_count() -> None:
    client = TestClient(create_app())

    response = client.get("/?meals=0")

    assert response.status_code == 422


def test_ai_chat_generates_recipe_cards_and_keeps_multi_turn_context() -> None:
    generator = FakeRecipeGenerator()
    client = TestClient(
        create_http_app(
            generator,
            InMemoryChatHistoryRepository(),
        )
    )

    first_response = client.post(
        "/api/chat",
        json={"meals": 2, "message": "Vegetarian, please."},
    )
    second_response = client.post(
        "/api/chat",
        json={"meals": 1, "message": "Avoid mushrooms."},
    )

    assert first_response.status_code == 200
    assert first_response.cookies.get("meal_me_chat")
    first_result = first_response.json()
    assert first_result["message"] == "Tailored for: Vegetarian, please."
    assert first_result["recipes_html"].count('<li class="recipe-card">') == 2
    assert "AI recipe 1" in first_result["recipes_html"]
    assert "Tomato pasta" not in first_result["recipes_html"]
    assert second_response.status_code == 200
    assert second_response.json()["recipes_html"].count('<li class="recipe-card">') == 1
    assert [message.role for message in generator.calls[1][1]] == [
        "user",
        "assistant",
        "user",
    ]
    assert generator.calls[1][1][-1].content == "Avoid mushrooms."


def test_ai_chat_surfaces_ollama_errors() -> None:
    client = TestClient(
        create_http_app(
            FailingRecipeGenerator(),
            InMemoryChatHistoryRepository(),
        )
    )

    response = client.post(
        "/api/chat",
        json={"meals": 1, "message": "Vegetarian, please."},
    )

    assert response.status_code == 502
    assert response.json() == {"detail": "Ollama is unavailable."}


def test_ai_chat_rejects_a_blank_message() -> None:
    client = TestClient(
        create_http_app(
            FakeRecipeGenerator(),
            InMemoryChatHistoryRepository(),
        )
    )

    response = client.post(
        "/api/chat",
        json={"meals": 1, "message": "   "},
    )

    assert response.status_code == 422


def test_create_recipe_route_is_not_available() -> None:
    client = TestClient(create_app())

    response = client.post(
        "/recipes",
        data={
            "name": "Tomato pasta",
            "ingredient_name": "pasta",
        },
    )

    assert response.status_code == 404


def test_recipe_catalog_api_is_not_available() -> None:
    client = TestClient(create_app())

    response = client.get("/api/recipes")

    assert response.status_code == 404


def test_server_entry_point(monkeypatch: pytest.MonkeyPatch) -> None:
    invocation: dict[str, object] = {}

    def fake_run(app: str, *, host: str, port: int, reload: bool) -> None:
        invocation.update(app=app, host=host, port=port, reload=reload)

    monkeypatch.setattr(http, "run_server", fake_run)

    http.main()

    assert invocation == {
        "app": "meal_me.bootstrap:app",
        "host": "127.0.0.1",
        "port": 8000,
        "reload": True,
    }
