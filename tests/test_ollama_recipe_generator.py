import io
import json
from urllib.error import URLError
from urllib.request import Request

import pytest

import meal_me.infrastructure.adapters.ollama_recipe_generator as ollama
from meal_me.application.ports import ChatMessage, RecipeGenerationError


def ollama_response(content: str) -> bytes:
    return json.dumps({"message": {"content": content}}).encode()


def generated_content(recipe_count: int = 1, message: str = "Try these meals.") -> str:
    return json.dumps(
        {
            "message": message,
            "recipes": [
                {
                    "name": f"AI recipe {index}",
                    "ingredients": [
                        {"name": "beans", "amount": "100", "unit": "g"},
                    ],
                    "steps": ["Cook the beans."],
                }
                for index in range(1, recipe_count + 1)
            ],
        }
    )


def test_ollama_generator_sends_chat_context_and_parses_recipes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requests: list[tuple[Request, float]] = []

    def fake_urlopen(request: Request, *, timeout: float) -> io.BytesIO:
        requests.append((request, timeout))
        return io.BytesIO(ollama_response(generated_content()))

    monkeypatch.setattr(ollama, "urlopen", fake_urlopen)
    generator = ollama.OllamaRecipeGenerator(
        endpoint="http://localhost:11434/api/chat",
        model="test-model",
    )

    generation = generator.generate(
        1,
        [ChatMessage(role="user", content="Vegetarian meals.")],
    )

    assert generation.message == "Try these meals."
    assert generation.recipes[0].name == "AI recipe 1"
    request, timeout = requests[0]
    request_data = request.data
    assert isinstance(request_data, bytes)
    payload = json.loads(request_data)
    assert request.full_url == "http://localhost:11434/api/chat"
    assert payload["model"] == "test-model"
    assert payload["stream"] is False
    assert payload["messages"][0]["role"] == "system"
    assert "The requested count is 1." in payload["messages"][0]["content"]
    assert payload["messages"][1] == {
        "role": "user",
        "content": "Vegetarian meals.",
    }
    assert timeout > 0


def test_ollama_generator_reads_environment_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MEALME_OLLAMA_URL", "http://ollama.local/api/chat")
    monkeypatch.setenv("MEALME_OLLAMA_MODEL", "custom-model")

    generator = ollama.OllamaRecipeGenerator()

    assert generator.endpoint == "http://ollama.local/api/chat"
    assert generator.model == "custom-model"


@pytest.mark.parametrize(
    "endpoint",
    ["file:///tmp/ollama", "ollama.local/api/chat", "http:/api/chat"],
)
def test_ollama_generator_rejects_non_http_endpoints(endpoint: str) -> None:
    generator = ollama.OllamaRecipeGenerator(endpoint=endpoint)

    with pytest.raises(RecipeGenerationError, match="HTTP\\(S\\)"):
        generator.generate(1, [ChatMessage(role="user", content="Vegetarian")])


def test_ollama_generator_surfaces_connection_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_urlopen(request: Request, *, timeout: float) -> io.BytesIO:
        raise URLError("connection refused")

    monkeypatch.setattr(ollama, "urlopen", fail_urlopen)
    generator = ollama.OllamaRecipeGenerator()

    with pytest.raises(RecipeGenerationError, match="Ollama"):
        generator.generate(1, [ChatMessage(role="user", content="Vegetarian")])


@pytest.mark.parametrize(
    ("body", "meal_count", "error"),
    [
        (b'{"unexpected":true}', 1, "invalid response"),
        (ollama_response("not JSON"), 1, "valid recipe JSON"),
        (ollama_response(generated_content(message=" ")), 1, "empty reply"),
        (ollama_response(generated_content(recipe_count=2)), 1, "exactly 1 recipe"),
        (ollama_response(generated_content()), 2, "exactly 2 recipes"),
        (
            ollama_response(
                json.dumps(
                    {
                        "message": "Reply",
                        "recipes": [
                            {"name": " ", "ingredients": [{"name": "beans"}], "steps": ["Cook."]}
                        ],
                    }
                )
            ),
            1,
            "invalid recipe",
        ),
    ],
)
def test_ollama_generator_rejects_invalid_model_output(
    monkeypatch: pytest.MonkeyPatch,
    body: bytes,
    meal_count: int,
    error: str,
) -> None:
    monkeypatch.setattr(ollama, "urlopen", lambda request, *, timeout: io.BytesIO(body))
    generator = ollama.OllamaRecipeGenerator()

    with pytest.raises(RecipeGenerationError, match=error):
        generator.generate(meal_count, [ChatMessage(role="user", content="Vegetarian")])
