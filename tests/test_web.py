import re

import pytest
from fastapi.testclient import TestClient

import meal_me.presentation.http as http
from meal_me.bootstrap import create_app


def test_home_page_lists_recipes() -> None:
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    assert "MealMe" in response.text
    assert '<form class="suggestion-form" action="/" method="get">' in response.text
    assert 'type="number"' in response.text
    assert 'name="meals"' in response.text
    assert 'min="1"' in response.text
    assert "Add a recipe" not in response.text
    assert "Tomato pasta" in response.text
    assert "Chicken rice bowl" in response.text
    assert "Berry overnight oats" in response.text
    assert '<ol class="steps">' in response.text
    assert "Cook the pasta according to the package directions." in response.text
    assert re.findall(
        r'<label(?: class="recipe-select")?>\s*'
        r'<input type="checkbox" name="selected_recipes" value="([^"]+)">'
        r"\s*<strong>([^<]+)</strong>\s*</label>",
        response.text,
    ) == [
        ("Tomato pasta", "Tomato pasta"),
        ("Chicken rice bowl", "Chicken rice bowl"),
        ("Berry overnight oats", "Berry overnight oats"),
    ]


def test_home_page_uses_responsive_recipe_styles() -> None:
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    assert ".recipe-grid" in response.text
    assert "@media (max-width: 640px)" in response.text


def test_home_page_shows_suggested_recipes_as_recipe_cards() -> None:
    client = TestClient(create_app())

    response = client.get("/?meals=2")

    assert response.status_code == 200
    assert "Meal suggestions" not in response.text
    assert "<h2>Recipes</h2>" in response.text
    assert response.text.count('<li class="recipe-card">') == 2
    assert response.text.count('<ul class="ingredients">') == 2
    assert response.text.count('<ol class="steps">') == 2
    assert (
        len(
            re.findall(
                r'<label class="recipe-select">\s*'
                r'<input type="checkbox" name="selected_recipes" value="([^"]+)">'
                r"\s*<strong>([^<]+)</strong>\s*</label>",
                response.text,
            )
        )
        == 2
    )


def test_home_page_rejects_a_non_positive_meal_count() -> None:
    client = TestClient(create_app())

    response = client.get("/?meals=0")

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


def test_recipes_api_returns_static_recipes() -> None:
    client = TestClient(create_app())

    response = client.get("/api/recipes")

    assert response.status_code == 200
    assert response.json() == [
        {
            "name": "Tomato pasta",
            "ingredients": [
                {"name": "pasta", "amount": "200", "unit": "g"},
                {"name": "tomato sauce", "amount": "300", "unit": "ml"},
                {"name": "basil", "amount": None, "unit": None},
            ],
            "steps": [
                "Cook the pasta according to the package directions.",
                "Warm the tomato sauce in a pan.",
                "Drain the pasta, then toss it with the sauce and basil.",
            ],
        },
        {
            "name": "Chicken rice bowl",
            "ingredients": [
                {"name": "chicken breast", "amount": "250", "unit": "g"},
                {"name": "rice", "amount": "150", "unit": "g"},
                {"name": "broccoli", "amount": "200", "unit": "g"},
            ],
            "steps": [
                "Cook the rice according to the package directions.",
                "Cook the chicken until fully cooked.",
                "Steam the broccoli until tender, then serve with the chicken and rice.",
            ],
        },
        {
            "name": "Berry overnight oats",
            "ingredients": [
                {"name": "rolled oats", "amount": "60", "unit": "g"},
                {"name": "milk", "amount": "150", "unit": "ml"},
                {"name": "berries", "amount": "100", "unit": "g"},
            ],
            "steps": [
                "Combine the oats and milk in a container.",
                "Refrigerate overnight.",
                "Top with berries before serving.",
            ],
        },
    ]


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
