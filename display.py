from calculation import HEXAGRAM_LINES, CastResult
from reference import Hexagram
from reading import Reading, SelectedPassage


def format_toss(round: int, toss: tuple[int, ...]) -> str:
    coins = " ".join("H" if coin == 3 else "T" for coin in toss)
    return f"Line {round}: {coins}"


def format_hexagram(hexagram: Hexagram) -> str:
    """Format a hexagram's number and bilingual name."""
    return f"#{hexagram.number} {hexagram.name} — {hexagram.name_en}"


def format_passages(
        reading: Reading,
        passages: tuple[SelectedPassage, ...],
) -> str:
    """Format selected passages in interpretation priority order."""
    rows = ["Selected passages (占辞)"]

    for passage in passages:
        if passage.source == "primary":
            hg = reading.primary
            source = "本卦 · Primary"
        else:
            hg = reading.transformed
            source = "变卦 · Transformed"

        match passage.type:
            case "judgment":
                label = "卦辞 · Judgment"
            case "line":
                assert passage.line_index is not None
                label = f"爻辞 · Line {passage.line_index + 1}"
            case "special":
                label = "用九" if hg.name == "乾" else "用六"

        rows.extend([
            "",
            f"{source} — {hg.name}",
            label,
            passage.text,
            passage.text_en,
        ])

    return "\n".join(rows)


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
