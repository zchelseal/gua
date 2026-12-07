from typing import NamedTuple

HEXAGRAM_LINES = 6


class Hexagram(NamedTuple):
    """
    Represent a hexagram using two 6-bit integers.

    primary: 本卦. Each bit represents yin (0) or yang (1).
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


def calculate_hexagram(totals: tuple[int, ...]) -> Hexagram:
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

    return Hexagram(primary, moving_lines)


if __name__ == "__main__":
    hg = calculate_hexagram((7, 8, 9, 7, 6, 8))
    print(f"{hg.primary:06b}", f"{hg.moving_lines:06b}")

    # uniform lines test all-yin/yang & all-moving/stable cases
    assert calculate_hexagram((7,) * 6) == Hexagram(0b111111, 0)
    assert calculate_hexagram((8,) * 6) == Hexagram(0b000000, 0)
    assert calculate_hexagram((9,) * 6) == Hexagram(0b111111, 0b111111)
    assert calculate_hexagram((6,) * 6) == Hexagram(0b000000, 0b111111)

    # mixed lines test whether each toss maps to the correct bit position
    assert calculate_hexagram((7, 8, 9, 7, 6, 8)) == Hexagram(0b001101, 0b010100)
