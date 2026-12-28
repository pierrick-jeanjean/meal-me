"""Command-line interface adapters."""

import argparse
from collections.abc import Sequence

from meal_me.bootstrap import load_environment


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="meal-me")
    parser.parse_args(argv)
    try:
        load_environment()
    except FileNotFoundError as error:
        parser.error(str(error))
