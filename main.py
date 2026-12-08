import sys

from calculation import HEXAGRAM_LINES, CastResult, calculate_cast, toss_3_coins
from reference import load_hexagrams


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


def main() -> int:
    totals = []

    input("Enter the question you have in mind:")
    print("Now we're going to toss 3 coins, 6 times in total.")

    while len(totals) < HEXAGRAM_LINES:
        answer = input("Press Enter to toss, or 'q' to quit: ").strip().lower()

        if answer == "q":
            print("Goodbye!")
            return 0
        if answer:
            print("Invalid input :(")
            continue

        toss = toss_3_coins()
        totals.append(sum(toss))
        print(format_toss(len(totals), toss))

    # Now that all 6 lines have been generated, calculate the hexagram
    cast = calculate_cast(tuple(totals))
    print("Here are your hexagrams")
    print(render_hexagrams(cast))

    # load their corresponding text
    hexagrams = load_hexagrams()
    primary = hexagrams.get(cast.primary)
    if primary is None:  # TODO: remove once all 64 are populated
        print("This hexagram hasn't been added to the reference data yet.")
        return 1

    print("Primary hexagram (本卦):")
    print(f"#{primary.number} {primary.name}: {primary.judgment}")

    if cast.moving_lines == 0:
        print("No moving lines. Focus on the primary hexagram's judgment.")
    else:
        transformed = hexagrams.get(cast.primary ^ cast.moving_lines)
        if transformed is None:  # TODO: remove once all 64 are populated
            print("The transformed hexagram hasn't been added yet.")
            return 1

        print("Transformed hexagram (变卦):")
        print(f"#{transformed.number} {transformed.name}: {transformed.judgment}")

        # TODO: look up moving lines


if __name__ == "__main__":
    sys.exit(main())
