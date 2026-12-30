"""In-memory implementation of the chat history repository port."""

from threading import Lock

from meal_me.application.ports import ChatMessage


class InMemoryChatHistoryRepository:
    def __init__(self) -> None:
        self._messages_by_session: dict[str, list[ChatMessage]] = {}
        self._lock = Lock()

    def get_messages(self, session_id: str) -> list[ChatMessage]:
        with self._lock:
            return list(self._messages_by_session.get(session_id, []))

    def save_messages(self, session_id: str, messages: list[ChatMessage]) -> None:
        with self._lock:
            self._messages_by_session[session_id] = list(messages)
