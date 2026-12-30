"""HTTP presentation adapter."""

from pathlib import Path
from secrets import token_urlsafe

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, field_validator
from uvicorn import run as run_server

from meal_me.application.ports import (
    ChatHistoryRepository,
    RecipeGenerationError,
    RecipeGenerator,
)
from meal_me.application.use_cases import ChatWithRecipeAssistantUseCase

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).with_name("templates")))
CHAT_COOKIE_NAME = "meal_me_chat"


class RecipeChatRequest(BaseModel):
    meals: int = Field(ge=1)
    message: str = Field(min_length=1, max_length=2000)

    @field_validator("message")
    @classmethod
    def require_nonblank_message(cls, message: str) -> str:
        normalized_message = message.strip()
        if not normalized_message:
            raise ValueError("Chat message must not be empty.")
        return normalized_message


def create_http_app(
    recipe_generator: RecipeGenerator,
    chat_history: ChatHistoryRepository,
) -> FastAPI:
    app = FastAPI(title="MealMe")
    chat_with_assistant = ChatWithRecipeAssistantUseCase(recipe_generator, chat_history)

    @app.get("/", response_class=HTMLResponse)
    def home(
        request: Request,
        meals: int | None = Query(default=None, ge=1),
    ) -> HTMLResponse:
        return TEMPLATES.TemplateResponse(
            request,
            "index.html",
            {
                "recipes": [],
                "meal_count": meals,
            },
        )

    @app.post("/api/chat")
    def recipe_chat(
        chat_request: RecipeChatRequest,
        request: Request,
        response: Response,
    ) -> dict[str, str]:
        session_id = request.cookies.get(CHAT_COOKIE_NAME)
        if not session_id:
            session_id = token_urlsafe(32)
            response.set_cookie(
                CHAT_COOKIE_NAME,
                session_id,
                max_age=60 * 60 * 24 * 30,
                httponly=True,
                samesite="lax",
            )

        try:
            generation = chat_with_assistant.execute(
                session_id,
                chat_request.meals,
                chat_request.message,
            )
        except RecipeGenerationError as error:
            raise HTTPException(status_code=502, detail=str(error)) from error

        recipe_cards = TEMPLATES.get_template("recipe_cards.html").render(
            recipes=generation.recipes
        )
        return {"message": generation.message, "recipes_html": recipe_cards}

    return app


def main() -> None:
    run_server("meal_me.bootstrap:app", host="127.0.0.1", port=8000, reload=True)
