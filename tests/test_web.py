import pytest
from fastapi.testclient import TestClient

import meal_me.presentation.http as http
from meal_me.bootstrap import create_app


def test_home_page_lists_recipes() -> None:
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    assert "MealMe" in response.text
    assert "Add a recipe" not in response.text
    assert "No recipes yet." in response.text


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


def test_recipes_api_returns_empty_json() -> None:
    client = TestClient(create_app())

    response = client.get("/api/recipes")

    assert response.status_code == 200
    assert response.json() == []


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
