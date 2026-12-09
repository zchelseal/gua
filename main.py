import sys

from calculation import HEXAGRAM_LINES, calculate_cast, toss_3_coins
from display import format_toss, render_hexagrams
from reference import load_hexagrams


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
