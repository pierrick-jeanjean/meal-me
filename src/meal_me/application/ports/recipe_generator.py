"""Ports for generating recipes from a conversational prompt."""

from dataclasses import dataclass
from typing import Literal, Protocol

from meal_me.domain import Recipe


@dataclass(frozen=True)
class ChatMessage:
    role: Literal["user", "assistant"]
    content: str


@dataclass(frozen=True)
class RecipeGeneration:
    message: str
    recipes: list[Recipe]


class RecipeGenerationError(RuntimeError):
    """Raised when the recipe generator cannot return valid recipes."""


class RecipeGenerator(Protocol):
    def generate(
        self,
        meal_count: int,
        messages: list[ChatMessage],
    ) -> RecipeGeneration: ...
