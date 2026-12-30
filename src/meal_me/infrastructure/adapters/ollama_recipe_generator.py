"""Ollama-backed recipe generation adapter."""

import json
import os
from decimal import Decimal
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from pydantic import BaseModel, ConfigDict, ValidationError

from meal_me.application.ports import (
    ChatMessage,
    RecipeGeneration,
    RecipeGenerationError,
)
from meal_me.domain import Ingredient, Recipe


class _OllamaMessage(BaseModel):
    content: str


class _OllamaResponse(BaseModel):
    message: _OllamaMessage


class _GeneratedIngredient(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    amount: Decimal | None = None
    unit: str | None = None


class _GeneratedRecipe(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    ingredients: list[_GeneratedIngredient]
    steps: list[str]


class _GeneratedRecipes(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str
    recipes: list[_GeneratedRecipe]


class OllamaRecipeGenerator:
    def __init__(
        self,
        endpoint: str | None = None,
        model: str | None = None,
        timeout: float = 180.0,
    ) -> None:
        self.endpoint = endpoint or os.environ.get(
            "MEALME_OLLAMA_URL",
            "http://127.0.0.1:11434/api/chat",
        )
        self.model = model or os.environ.get("MEALME_OLLAMA_MODEL", "qwen3.5")
        self.timeout = timeout

    def generate(
        self,
        meal_count: int,
        messages: list[ChatMessage],
    ) -> RecipeGeneration:
        endpoint = self.endpoint
        if not endpoint.startswith(("http:", "https:")):
            raise RecipeGenerationError("Ollama endpoint must be an HTTP(S) URL.")
        if not urlsplit(endpoint).netloc:
            raise RecipeGenerationError("Ollama endpoint must be an HTTP(S) URL.")

        system_prompt = (
            "You are MealMe, a helpful recipe assistant. Follow the user's dietary "
            "requirements and preferences from the full conversation. The requested count "
            f"is {meal_count}. Generate exactly that many complete recipes. Return only "
            "a JSON object with a non-empty "
            '"message" string and a "recipes" array. Each recipe must contain a non-empty '
            '"name", an "ingredients" array of objects with "name", optional numeric '
            '"amount" or null, optional "unit" or null, and a "steps" array of non-empty '
            "strings. Do not include markdown."
        )
        payload = {
            "model": self.model,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": system_prompt},
                *[{"role": message.role, "content": message.content} for message in messages],
            ],
        }
        # The endpoint was restricted to HTTP(S) above.
        request = Request(  # noqa: S310
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:  # noqa: S310
                response_body = response.read()
        except OSError as error:
            raise RecipeGenerationError(
                "Unable to reach Ollama. Check that Ollama is running and its URL is correct."
            ) from error

        try:
            ollama_response = _OllamaResponse.model_validate_json(response_body)
        except ValidationError as error:
            raise RecipeGenerationError("Ollama returned an invalid response.") from error

        try:
            generated = _GeneratedRecipes.model_validate_json(ollama_response.message.content)
        except ValidationError as error:
            raise RecipeGenerationError("Ollama did not return valid recipe JSON.") from error

        if not generated.message.strip():
            raise RecipeGenerationError("Ollama returned an empty reply.")
        if len(generated.recipes) != meal_count:
            recipe_label = "recipe" if meal_count == 1 else "recipes"
            raise RecipeGenerationError(
                f"Ollama must generate exactly {meal_count} {recipe_label}."
            )

        try:
            recipes = [
                Recipe(
                    name=generated_recipe.name,
                    ingredients=[
                        Ingredient(
                            name=ingredient.name,
                            amount=ingredient.amount,
                            unit=ingredient.unit,
                        )
                        for ingredient in generated_recipe.ingredients
                    ],
                    steps=generated_recipe.steps,
                )
                for generated_recipe in generated.recipes
            ]
        except ValueError as error:
            raise RecipeGenerationError("Ollama returned an invalid recipe.") from error

        return RecipeGeneration(message=generated.message.strip(), recipes=recipes)
