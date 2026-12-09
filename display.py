from calculation import HEXAGRAM_LINES, CastResult
from reference import Hexagram


def format_toss(round: int, toss: tuple[int, ...]) -> str:
    coins = " ".join("H" if coin == 3 else "T" for coin in toss)
    return f"Line {round}: {coins}"


def format_hexagram(hexagram: Hexagram) -> str:
    """Format a hexagram's name and judgment in Chinese and English."""
    return "\n".join([
        f"#{hexagram.number} {hexagram.name} — {hexagram.name_en}",
        "卦辞 · Judgment",
        hexagram.judgment,
        hexagram.judgment_en,
    ])


def render_hexagrams(c: CastResult) -> str:
    """
    Render the primary (本卦) and transformed (变卦) hexagrams side by side
    ○ marks moving yang (9); × marks moving yin (6).
    """
    has_changes = c.moving_lines != 0
    transformed = c.primary ^ c.moving_lines

    rows = [
        "Primary 本卦         Transformed 变卦"
        if has_changes else "Primary 本卦"
    ]

    for i in reversed(range(HEXAGRAM_LINES)):
        yang = (c.primary >> i) & 1
        moving = (c.moving_lines >> i) & 1

        primary_line = "─────────" if yang else "──── ────"

        if has_changes:
            changed_yang = (transformed >> i) & 1
            transformed_line = "─────────" if changed_yang else "──── ────"
            marker = ("○" if yang else "×") if moving else " "
            rows.append(f"{primary_line} {marker}       {transformed_line}")
        else:
            rows.append(primary_line)

    return "\n".join(rows)
