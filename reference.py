import json
from pathlib import Path
from typing import NamedTuple


class Hexagram(NamedTuple):
    """
    Static reference data for one of the 64 hexagrams (卦).

    Note that this does not map 1:1 to CastResult.
    While CastResult represents the result of a coin casting, this
    contains the traditional hexagram number, name, and classical texts.

    lines: 6 pieces of texts ordered bottom to top (初爻 to 上爻)
    special: 用九 / 用六 for 乾 / 坤, respectively; otherwise None.
    """
    number: int
    name: str
    judgment: str
    lines: tuple[str, ...]
    special: str | None = None


Hexagrams = dict[int, Hexagram]


def load_hexagrams() -> Hexagrams:
    """
    Load the classical hexagram reference data from hexagrams.json.

    JSON keys are 6-bit binary strings, ex. "111111" for 乾.
    Convert them to integers so they can be looked up using the bitmasks
    produced by calculation.py.
    (Ignore _meta, which contains source attribution)
    """
    path = Path(__file__).parent / "hexagrams.json"
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    return {
        int(bits, 2): Hexagram(
            number=entry["number"],
            name=entry["name"],
            judgment=entry["judgment"],
            lines=tuple(entry["lines"]),
            special=entry.get("special"),
        )
        for bits, entry in data.items()
        if bits != "_meta"
    }
