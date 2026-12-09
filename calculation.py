import random
from typing import NamedTuple

HEXAGRAM_LINES = 6


class CastResult(NamedTuple):
    """
    Represent the result of a set of coin tosses using two 6-bit integers.

    primary (hexagram): 本卦. Each bit represents yin (0) or yang (1).
    bit 0 (rightmost) = first toss; bit 5 (leftmost)  = sixth toss.
    ex.
        Toss order (bottom to top): yang, yin, yang, yin, yin, yin
        primary = 0b000101

    moving_lines: 动爻. Each bit indicates stable (0) or moving (1).
    bit 0 (rightmost) = bottom line (初爻); bit 5 (leftmost) = top line (上爻).

    transformed hexagram (变卦) = primary ^ moving_lines
    """
    primary: int
    moving_lines: int


def get_moving_lines(cast: CastResult) -> list[int]:
    return [
        i for i in range(HEXAGRAM_LINES)
        if (cast.moving_lines >> i) & 1
    ]


def is_yang(total: int) -> bool:
    """
    Determine yin/yang from the sum of three coin tosses.
    6 (3 yins) or 8 (1 yin) -> yin
    9 (3 yangs) or 7 (1 yang) -> yang
    Note that this isn't determined by the majority of the 3 coins.
    For more details check https://ichingreflections.com/three-coin-method/
    """
    return total % 2 == 1


def is_moving(total: int) -> bool:
    """
    Determine whether a line is moving (动爻).
    6 (3 yins) is about to become yang (moving)
    9 (3 yangs) is about to become yin (moving)
    """
    return total in (6, 9)


def calculate_cast(totals: tuple[int, ...]) -> CastResult:
    if len(totals) != HEXAGRAM_LINES:
        raise ValueError("A hexagram must have exactly six lines")

    primary, moving_lines = 0, 0
    for i, t in enumerate(totals):
        if t < 6 or t > 9:
            raise ValueError("Each line total must be between 6 and 9")

        if is_yang(t):
            primary |= 1 << i
        if is_moving(t):
            moving_lines |= 1 << i

    return CastResult(primary, moving_lines)


def toss_3_coins() -> tuple[int, ...]:
    # 3 denotes head (yang) and 2 denotes tails (yin)
    # Note: why not 1 and 0? because 3 and 2 follows the IChing divination convention
    return tuple(random.randint(2, 3) for _ in range(3))
