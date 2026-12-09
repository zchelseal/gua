import sys

from calculation import HEXAGRAM_LINES, calculate_cast, toss_3_coins
from display import (
    format_toss,
    render_hexagrams,
    format_hexagram,
    format_passages,
)
from reference import load_hexagrams
from reading import build_reading, select_passages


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

    # Construct the reading and select passages for interpretation
    hexagrams = load_hexagrams()
    reading = build_reading(cast, hexagrams)
    passages = select_passages(reading)

    print()
    print(f"Primary 本卦: {format_hexagram(reading.primary)}")

    if cast.moving_lines:
        print(f"Transformed 变卦: {format_hexagram(reading.transformed)}")

    print()
    print(format_passages(reading, passages))

    return 0


if __name__ == "__main__":
    sys.exit(main())
