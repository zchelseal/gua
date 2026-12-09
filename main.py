import sys

from rich.console import Console

from calculation import calculate_cast
from display import (
    cast_interactively,
    animate_transformation,
    show_context,
    show_interpretation,
    show_reflection,
    pause,
)
from reference import load_hexagrams
from reading import build_reading, select_passages


def main() -> int:
    console = Console()

    console.print()
    console.rule("[bold yellow]易 · GUA[/bold yellow]")
    console.print(
        "[dim]A moment of reflection through the I Ching.[/dim]\n"
    )

    question = input("Enter the question you have in mind: ")

    console.print()
    console.print("Hold your question in mind as you cast the six lines.")
    console.print("The hexagram is constructed from bottom to top.\n")

    totals = cast_interactively(console)

    if totals is None:
        console.print("Goodbye!")
        return 0

    cast = calculate_cast(totals)
    hexagrams = load_hexagrams()
    reading = build_reading(cast, hexagrams)
    passages = select_passages(reading)

    pause(
        console,
        "Casting complete. Press Enter to reveal your hexagrams...",
    )
    animate_transformation(console, cast)

    pause(
        console,
        "Press Enter to explore your hexagrams...",
    )
    show_context(console, reading)

    pause(
        console,
        "Press Enter to reveal your interpretation...",
    )
    show_interpretation(console, reading, passages)

    pause(
        console,
        "Press Enter when you're ready to reflect...",
    )
    show_reflection(console, question)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        sys.exit(0)
