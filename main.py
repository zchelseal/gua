from logging import raiseExceptions

from hexagrams import load_hexagrams, lookup_hexagram
import random
import sys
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


def toss_3_coins() -> tuple[int, ...]:
    # 3 denotes head (yang) and 2 denotes tails (yin)
    # Note: why not 1 and 0? because 3 and 2 follows the IChing divination convention
    return tuple(random.randint(2, 3) for _ in range(3))


def format_toss(round: int, toss: tuple[int, ...]) -> str:
    coins = " ".join("H" if coin == 3 else "T" for coin in toss)
    return f"Line {round}: {coins}"


def render_hexagram(hg: Hexagram) -> str:
    """
    Render the primary (本卦) and transformed (变卦) hexagrams side by side
    ○ marks moving yang (9); × marks moving yin (6).
    """
    transformed = hg.primary ^ hg.moving_lines
    rows = ["Primary           Transformed"]

    for i in reversed(range(HEXAGRAM_LINES)):
        yang = (hg.primary >> i) & 1
        moving = (hg.moving_lines >> i) & 1
        changed_yang = (transformed >> i) & 1

        primary_line = "─────────" if yang else "──── ────"
        transformed_line = "─────────" if changed_yang else "──── ────"

        marker = ("○" if yang else "×") if moving else " "
        rows.append(f"{primary_line} {marker}       {transformed_line}")

    return "\n".join(rows)


def run_tests():  # TODO: refactor
    # uniform lines test all-yin/yang & all-moving/stable cases
    assert calculate_hexagram((7,) * 6) == Hexagram(0b111111, 0)
    assert calculate_hexagram((8,) * 6) == Hexagram(0b000000, 0)
    assert calculate_hexagram((9,) * 6) == Hexagram(0b111111, 0b111111)
    assert calculate_hexagram((6,) * 6) == Hexagram(0b000000, 0b111111)

    # mixed lines test whether each toss maps to the correct bit position
    assert calculate_hexagram((7, 8, 9, 7, 6, 8)) == Hexagram(0b001101, 0b010100)

    assert format_toss(1, (2, 3, 2)) == "Line 1: T H T"

    # render hexagrams that include 2 moving yin lines and 1 moving yang line
    hg = calculate_hexagram((6, 7, 8, 7, 6, 9))
    rendered = render_hexagram(hg)

    assert rendered.count("○") == 1
    assert rendered.count("×") == 2
    assert len(rendered.splitlines()) == HEXAGRAM_LINES + 1

    # basic look up of hexagrams (all moving yang lines: 乾 -> 坤)
    hg = calculate_hexagram((9,) * HEXAGRAM_LINES)
    hexagrams = load_hexagrams()

    assert lookup_hexagram(hg.primary, hexagrams)["name"] == "乾"
    assert lookup_hexagram(hg.primary ^ hg.moving_lines, hexagrams)["name"] == "坤"


if __name__ == "__main__":
    run_tests()

    totals = []

    input("Enter the question you have in mind:")
    print("Now we're going to toss 3 coins, 6 times in total.")

    while len(totals) < HEXAGRAM_LINES:
        answer = input("Press Enter to toss, or 'q' to quit: ").strip().lower()

        if answer == "q":
            print("Goodbye!")
            sys.exit(0)
        if answer:
            print("Invalid input :(")
            continue

        toss = toss_3_coins()
        totals.append(sum(toss))
        print(format_toss(len(totals), toss))

    # Now that all 6 lines have been generated, calculate the hexagram
    hg = calculate_hexagram(tuple([9, 9, 9, 9, 9, 9]))
    print("Here are your hexagrams")
    print(render_hexagram(hg))

    # load their corresponding text
    hexagrams = load_hexagrams()
    primary = lookup_hexagram(hg.primary, hexagrams)
    if not primary:  # shouldn't happen in theory
        print("This hexagram hasn't been added to the reference data yet.")
        sys.exit(1)
    print("Primary hexagram (本卦):")
    print(f"#{primary['number']} {primary['name']}: {primary['judgment']}")

    if hg.moving_lines == 0:
        print("No moving lines. Your transformed hexagon is the same as primary hexagram; focus on its judgment.")
        sys.exit(1)

    transformed = lookup_hexagram(hg.primary ^ hg.moving_lines, hexagrams)
    print("Transformed hexagram (变卦):")
    print(f"#{transformed['number']} {transformed['name']}: {transformed['judgment']}")
    # TODO: look up moving lines
