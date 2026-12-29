"""HTTP presentation adapter."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from uvicorn import run as run_server

from meal_me.application.ports import RecipeRepository
from meal_me.application.use_cases import ListRecipesUseCase

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).with_name("templates")))


def create_http_app(repository: RecipeRepository) -> FastAPI:
    app = FastAPI(title="MealMe")
    list_recipes = ListRecipesUseCase(repository)

    @app.get("/", response_class=HTMLResponse)
    def home(request: Request) -> HTMLResponse:
        return TEMPLATES.TemplateResponse(
            request,
            "index.html",
            {"recipes": list_recipes.execute()},
        )

    @app.get("/api/recipes")
    def recipes_api() -> list[dict[str, object]]:
        return [
            {
                "name": recipe.name,
                "ingredients": [
                    {
                        "name": ingredient.name,
                        "amount": str(ingredient.amount) if ingredient.amount is not None else None,
                        "unit": ingredient.unit,
                    }
                    for ingredient in recipe.ingredients
                ],
                "steps": recipe.steps,
            }
            for recipe in list_recipes.execute()
        ]

    return app


def main() -> None:
    run_server("meal_me.bootstrap:app", host="127.0.0.1", port=8000, reload=True)
