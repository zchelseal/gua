from typing import Literal, NamedTuple
from calculation import CastResult, HEXAGRAM_LINES
from reference import Hexagrams, Hexagram

PassageSource = Literal["primary", "transformed"]
PassageType = Literal["judgment", "line", "special"]


class SelectedPassage(NamedTuple):
    """
    A bilingual passage selected for interpretation.

    source: primary or transformed hexagram.
    type: judgment (卦辞), line text (爻辞), or special 用九/用六.
    line_index: 0-based position for ordinary lines; None otherwise.

    Passages returned by select_passages() are ordered by priority.
    """
    source: PassageSource
    type: PassageType
    text: str
    text_en: str
    line_index: int | None = None


class ReadingLine(NamedTuple):
    """
    Represent one line (爻) in a reading, from bottom to top.

    Contains the corresponding texts from both the primary (本卦)
    and transformed (变卦) hexagrams.

    “moving” indicates whether this line changed during the cast.
    Note that even when a line is stable, its texts in the 2 hexagrams
    may differ because each hexagram carries unique line judgements (爻辞).
    """
    moving: bool
    primary: str
    primary_en: str
    transformed: str
    transformed_en: str


class Reading(NamedTuple):
    """
    Represent a complete reading produced from a single cast.

    Unlike CastResult, which stores the mathematical outcome, and
    Hexagram, which stores static reference texts, Reading combines
    both into a self-contained context for interpretation.

    primary / transformed: full hexagram reference data, including
        names, judgments, and special statements.
    lines: Exactly 6 ReadingLine objects, ordered bottom to top
        (index 0 = 初爻, index 5 = 上爻).

    Note that we intentionally preserve all (potentially relevant)
    references here regardless of which passages are ultimately
    selected by the interpretation policy. This allows the display
    layer or future LLM integration to explore additional context
    without reconstructing the reading.
    """
    cast: CastResult
    primary: Hexagram
    transformed: Hexagram
    lines: tuple[ReadingLine, ...]

    def judgment(self, source: PassageSource) -> SelectedPassage:
        hg = self.primary if source == "primary" else self.transformed
        return SelectedPassage(source, "judgment", hg.judgment, hg.judgment_en)

    def line(self, source: PassageSource, i: int) -> SelectedPassage:
        reading_line = self.lines[i]
        if source == "primary":
            text, text_en = reading_line.primary, reading_line.primary_en
        else:
            text, text_en = reading_line.transformed, reading_line.transformed_en
        return SelectedPassage(source, "line", text, text_en, i)


def build_reading(
        cast: CastResult,
        hexagrams: Hexagrams,
) -> Reading:
    """Build a complete reading from a cast and reference data."""
    primary_hg = hexagrams[cast.primary]
    transformed_hg = hexagrams[cast.primary ^ cast.moving_lines]

    lines = tuple(
        ReadingLine(
            moving=bool((cast.moving_lines >> i) & 1),
            primary=primary_hg.lines[i],
            primary_en=primary_hg.lines_en[i],
            transformed=transformed_hg.lines[i],
            transformed_en=transformed_hg.lines_en[i],
        )
        for i in range(HEXAGRAM_LINES)
    )

    return Reading(cast, primary_hg, transformed_hg, lines)


def select_passages(reading: Reading) -> tuple[SelectedPassage, ...]:
    """
    Select classical passages using Zhu Xi's divination rules
    from 易学启蒙·考变占.
    Selection depends on the number of moving lines (see comments)

    Note that these rules determine the focus of a traditional
    reading, but do not exhaust all material worth considering.
    Reading retains all 6 lines and both hexagrams for further
    exploration.

    Returned passages are ordered by priority.
    """
    moving = [i for i, line in enumerate(reading.lines) if line.moving]
    stable = [i for i, line in enumerate(reading.lines) if not line.moving]
    count = len(moving)

    match count:
        case 0:  # Primary hexagram's judgment
            return (reading.judgment("primary"),)
        case 1:  # Primary hexagram's moving line
            return (reading.line("primary", moving[0]),)
        case 2:  # Both primary moving lines, prioritizing the higher line
            return tuple(reading.line("primary", i) for i in reversed(moving))
        case 3:  # Both hexagram judgments, primary first
            return (
                reading.judgment("primary"),
                reading.judgment("transformed"),
            )
        case 4:  # Both transformed stable lines, prioritizing the lower line
            return tuple(reading.line("transformed", i) for i in stable)
        case 5:  # The transformed hexagram's only stable line
            return (reading.line("transformed", stable[0]),)
        case 6:  # 乾/坤 use 用九/用六; others use the transformed judgment
            if reading.primary.special is not None:
                return (
                    SelectedPassage(
                        "primary",
                        "special",
                        reading.primary.special,
                        reading.primary.special_en,
                    ),
                )
            return (reading.judgment("transformed"),)
        case _:
            raise ValueError(f"Number of lines moving is out of range [0,6]: {count}")
