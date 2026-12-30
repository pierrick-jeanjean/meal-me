"""Port for storing per-session recipe chat history."""

from typing import Protocol

from meal_me.application.ports.recipe_generator import ChatMessage


class ChatHistoryRepository(Protocol):
    def get_messages(self, session_id: str) -> list[ChatMessage]: ...

    def save_messages(self, session_id: str, messages: list[ChatMessage]) -> None: ...
