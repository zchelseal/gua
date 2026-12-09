from calculation import HEXAGRAM_LINES, CastResult


def format_toss(round: int, toss: tuple[int, ...]) -> str:
    coins = " ".join("H" if coin == 3 else "T" for coin in toss)
    return f"Line {round}: {coins}"


def render_hexagrams(c: CastResult) -> str:
    """
    Render the primary (本卦) and transformed (变卦) hexagrams side by side
    ○ marks moving yang (9); × marks moving yin (6).
    """
    transformed = c.primary ^ c.moving_lines
    rows = ["Primary           Transformed"]

    for i in reversed(range(HEXAGRAM_LINES)):
        yang = (c.primary >> i) & 1
        moving = (c.moving_lines >> i) & 1
        changed_yang = (transformed >> i) & 1

        primary_line = "─────────" if yang else "──── ────"
        transformed_line = "─────────" if changed_yang else "──── ────"

        marker = ("○" if yang else "×") if moving else " "
        rows.append(f"{primary_line} {marker}       {transformed_line}")

    return "\n".join(rows)
