"""Composition root for constructing and wiring application components."""

from fastapi import FastAPI

from meal_me.infrastructure.adapters.in_memory_chat_history_repository import (
    InMemoryChatHistoryRepository,
)
from meal_me.infrastructure.adapters.ollama_recipe_generator import (
    OllamaRecipeGenerator,
)
from meal_me.presentation.http import create_http_app


def create_app() -> FastAPI:
    return create_http_app(
        OllamaRecipeGenerator(),
        InMemoryChatHistoryRepository(),
    )


app = create_app()
