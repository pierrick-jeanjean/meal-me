import os
from pathlib import Path

import pytest

from meal_me.presentation.cli import main


def test_main_loads_required_project_environment(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("MEAL_ME_TEST_SETTING", raising=False)
    (tmp_path / ".env").write_text("MEAL_ME_TEST_SETTING=from-file\n", encoding="utf-8")

    main([])

    assert os.environ["MEAL_ME_TEST_SETTING"] == "from-file"


def test_main_fails_clearly_when_project_environment_is_missing(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as error:
        main([])

    assert error.value.code == 2
    assert f"Required environment file not found: {tmp_path / '.env'}" in capsys.readouterr().err


def test_main_preserves_existing_process_environment(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MEAL_ME_TEST_SETTING", "from-process")
    (tmp_path / ".env").write_text("MEAL_ME_TEST_SETTING=from-file\n", encoding="utf-8")

    main([])

    assert os.environ["MEAL_ME_TEST_SETTING"] == "from-process"
