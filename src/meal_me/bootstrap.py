"""Composition root for constructing and wiring application components."""

from pathlib import Path

from dotenv import load_dotenv


def load_environment() -> None:
    env_file = Path.cwd() / ".env"
    if not env_file.is_file():
        raise FileNotFoundError(f"Required environment file not found: {env_file}")

    load_dotenv(dotenv_path=env_file, override=False)
