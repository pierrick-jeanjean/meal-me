"""Composition root for constructing and wiring application components."""

from fastapi import FastAPI

from meal_me.infrastructure.adapters.in_memory_recipe_repository import (
    InMemoryRecipeRepository,
)
from meal_me.presentation.http import create_http_app


def create_app() -> FastAPI:
    repository = InMemoryRecipeRepository()
    return create_http_app(repository)


app = create_app()
