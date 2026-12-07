import json
from pathlib import Path


def load_hexagrams() -> dict:
    path = Path(__file__).parent / "hexagrams.json"
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def lookup_moving_lines():  # TODO: look up text for moving lines based on primary hexagram
    pass


def lookup_hexagram(value: int, hexagrams: dict) -> dict | None:
    return hexagrams.get(f"{value:06b}")
