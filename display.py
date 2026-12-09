from time import sleep
import sys
from contextlib import contextmanager

from rich.console import Console, Group
from rich.align import Align
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from calculation import HEXAGRAM_LINES, CastResult, toss_3_coins
from reference import Hexagram
from reading import Reading, SelectedPassage

GOLD = "yellow"
MUTED = "dim"

YANG = "━━━━━━━━━━━━━━━━━"
YIN = "━━━━━━━   ━━━━━━━"

LINE_TYPES = {
    6: "老阴 · Moving yin",
    7: "少阳 · Stable yang",
    8: "少阴 · Stable yin",
    9: "老阳 · Moving yang",
}

COIN_FRAMES = [
    (2, 3, 2),
    (3, 2, 3),
    (2, 2, 3),
    (3, 3, 2),
    (2, 3, 3),
    (3, 2, 2),
]

SELECTION_EXPLANATIONS = {
    0: (
        "With no changing lines, focus on the judgment "
        "of the primary hexagram."
    ),
    1: (
        "Focus on the changing line of the primary hexagram."
    ),
    2: (
        "Consider both changing lines of the primary hexagram, "
        "giving greater weight to the upper line."
    ),
    3: (
        "Consider the judgments of both hexagrams."
    ),
    4: (
        "Consider the two unchanged lines of the transformed "
        "hexagram, giving greater weight to the lower line."
    ),
    5: (
        "Focus on the sole unchanged line of the transformed hexagram."
    ),
    6: (
        "With all six lines changing, focus on the judgment "
        "of the transformed hexagram."
    ),
}


# --- Plain-text formatting ---


def format_toss(round: int, toss: tuple[int, ...]) -> str:
    coins = " ".join("H" if coin == 3 else "T" for coin in toss)
    return f"Line {round}: {coins}"


def format_hexagram(hexagram: Hexagram) -> str:
    """Format a hexagram's number and bilingual name."""
    return f"#{hexagram.number} {hexagram.name} — {hexagram.name_en}"


def render_hexagrams(c: CastResult) -> str:
    """
    Render the primary and transformed hexagrams side by side.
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


# --- Casting ---


def render_partial_hexagram(totals: list[int]) -> Align:
    """Render six aligned lines, constructed from bottom to top."""
    table = Table.grid(padding=(0, 1))
    table.add_column(justify="right", no_wrap=True)
    table.add_column(no_wrap=True)
    table.add_column(no_wrap=True)

    for i in reversed(range(HEXAGRAM_LINES)):
        if i >= len(totals):
            line = Text("· · · · · · · · ·", style=MUTED)
            marker = Text("  ")
        else:
            total = totals[i]
            yang = total % 2 == 1
            moving = total in (6, 9)
            line = Text(YANG if yang else YIN, style=GOLD if moving else "default")
            marker = Text(("○" if yang else "×") if moving else " ", style=GOLD)

        table.add_row(Text(str(i + 1), style=MUTED), line, marker)

    return Align.center(table)


@contextmanager
def casting_terminal_input():
    """Avoid input() newlines disrupting Rich's Live cursor positioning."""
    if not sys.stdin.isatty() or sys.platform == "win32":
        yield False
        return

    import termios
    import tty

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        yield True
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def render_casting(
        toss: tuple[int, ...],
        totals: list[int],
        settled: bool,
) -> Panel:
    """Render the current toss and partially constructed hexagram."""
    coins = Text(justify="center")

    if toss:
        for coin in toss:
            coins.append(
                "  [ H ]  " if coin == 3 else "  [ T ]  ",
                style=f"bold {GOLD}" if coin == 3 else "bold",
            )
    else:
        coins.append("  [ ? ]    [ ? ]    [ ? ]  ", style=MUTED)

    if not toss:
        status = "Hold your question in mind."
    elif settled:
        status = LINE_TYPES[sum(toss)]
    else:
        status = "Casting..."

    content = Group(
        coins,
        Text(""),
        Text(
            status,
            style=GOLD if toss and settled else MUTED,
            justify="center",
        ),
        Text(""),
        render_partial_hexagram(totals),
    )

    return Panel(
        content,
        title="起卦 · Casting",
        subtitle=f"{len(totals)}/{HEXAGRAM_LINES} lines",
        border_style=GOLD,
        padding=(1, 2),
    )


def cast_interactively(console: Console) -> tuple[int, ...] | None:
    """Construct a hexagram within a single live display."""
    totals = []
    toss = ()

    prompt = "Press Enter to toss, or 'q' to quit: "

    def waiting_display(message: str = prompt):
        return Group(
            render_casting(toss, totals, True),
            Text(message, style=MUTED),
        )

    # Compact fallback for consoles without live rendering support.
    if not console.is_terminal:
        while len(totals) < HEXAGRAM_LINES:
            answer = input(prompt).strip().lower()

            if answer == "q":
                return None

            if answer:
                console.print("Invalid input.", style=MUTED)
                continue

            toss = toss_3_coins()
            totals.append(sum(toss))

            console.print(format_toss(len(totals), toss))
            console.print(LINE_TYPES[sum(toss)], style=GOLD)

        console.print(render_casting(toss, totals, True))
        return tuple(totals)

    # Keep one Live instance throughout all six tosses.
    # Read without letting input() emit a newline that shifts the Live panel.
    with casting_terminal_input() as character_input:
        with Live(
                waiting_display(),
                console=console,
                auto_refresh=False,
                transient=False,
        ) as live:
            while len(totals) < HEXAGRAM_LINES:
                if character_input:
                    typed = ""
                    while True:
                        char = sys.stdin.read(1)
                        if char in ("\r", "\n"):
                            break
                        if char == "\x04":
                            raise EOFError
                        if char in ("\x7f", "\b"):
                            typed = typed[:-1]
                        elif char.isprintable():
                            typed += char
                        live.update(waiting_display(prompt + typed), refresh=True)
                    answer = typed.strip().lower()
                else:
                    answer = input().strip().lower()

                if answer == "q":
                    return None

                if answer:
                    live.update(
                        waiting_display("Invalid input. " + prompt),
                        refresh=True,
                    )
                    continue

                # Determine the actual outcome exactly once.
                toss = toss_3_coins()

                # Cosmetic animation; does not affect the actual outcome.
                for frame in COIN_FRAMES:
                    live.update(
                        Group(
                            render_casting(frame, totals, False),
                            Text(""),
                        ),
                        refresh=True,
                    )
                    sleep(0.08)

                totals.append(sum(toss))

                if len(totals) == HEXAGRAM_LINES:
                    live.update(
                        render_casting(toss, totals, True),
                        refresh=True,
                    )
                else:
                    live.update(waiting_display(), refresh=True)

    return tuple(totals)


# --- Hexagram transformation ---


def render_transformation(
        cast: CastResult,
        applied_changes: int,
) -> Table:
    """Render the primary and an intermediate transformed hexagram."""
    table = Table.grid(padding=(0, 2), expand=True)
    table.add_column(justify="center")

    has_changes = cast.moving_lines != 0
    transformed = cast.primary ^ applied_changes

    if has_changes:
        table.add_column(justify="center")
        table.add_column(justify="center")

        table.add_row(
            Text("本卦 · Primary", style="bold"),
            "",
            Text("变卦 · Transformed", style="bold"),
        )
        table.add_row("", "", "")
    else:
        table.add_row(Text("本卦 · Primary", style="bold"))
        table.add_row("")

    for i in reversed(range(HEXAGRAM_LINES)):
        yang = (cast.primary >> i) & 1
        changed_yang = (transformed >> i) & 1
        moving = (cast.moving_lines >> i) & 1
        changed = (applied_changes >> i) & 1

        primary_line = Text(
            YANG if yang else YIN,
            style=GOLD if moving else "default",
        )

        if not has_changes:
            table.add_row(primary_line)
            continue

        transformed_line = Text(
            YANG if changed_yang else YIN,
            style=GOLD if changed else "default",
        )

        marker = Text(
            "→" if changed else ("○" if yang else "×") if moving else "",
            style=GOLD,
        )

        table.add_row(primary_line, marker, transformed_line)

    return table


def animate_transformation(console: Console, cast: CastResult) -> None:
    """Reveal moving lines changing polarity, bottom to top."""
    applied_changes = 0

    def transformation_panel(changes: int) -> Panel:
        return Panel(
            render_transformation(cast, changes),
            title="卦象 · Hexagrams",
            border_style=GOLD,
            padding=(1, 2),
        )

    if cast.moving_lines and console.is_terminal:
        with Live(
                transformation_panel(applied_changes),
                console=console,
                auto_refresh=False,
                transient=False,
        ) as live:
            sleep(0.6)

            for i in range(HEXAGRAM_LINES):
                if (cast.moving_lines >> i) & 1:
                    applied_changes |= 1 << i

                    live.update(
                        transformation_panel(applied_changes),
                        refresh=True,
                    )
                    sleep(0.4)
    else:
        console.print(transformation_panel(cast.moving_lines))


# --- Background context ---


def render_hexagram_context(
        hexagram: Hexagram,
        source: str,
) -> Panel:
    """Display the hexagram's identity and bilingual judgment."""
    content = Text()

    content.append(
        format_hexagram(hexagram),
        style=f"bold {GOLD}",
    )
    content.append("\n\n")
    content.append("卦辞 · Judgment\n", style=MUTED)
    content.append(hexagram.judgment)
    content.append("\n\n")
    content.append(hexagram.judgment_en)

    return Panel(
        content,
        title=source,
        border_style=MUTED,
        padding=(1, 2),
    )


def show_context(console: Console, reading: Reading) -> None:
    """Display background judgments separately from interpretation."""
    console.rule("背景 · Background context", style=MUTED)

    console.print(
        render_hexagram_context(reading.primary, "本卦 · Primary")
    )

    if reading.cast.moving_lines:
        console.print(
            render_hexagram_context(
                reading.transformed,
                "变卦 · Transformed",
            )
        )


# --- Interpretation ---


def explain_selection(reading: Reading) -> str:
    count = reading.cast.moving_lines.bit_count()

    if count == HEXAGRAM_LINES and reading.primary.special is not None:
        return (
            "With all six lines changing in 乾 or 坤, "
            "consult its special passage (用九 or 用六)."
        )

    return SELECTION_EXPLANATIONS[count]


def format_passage_label(
        reading: Reading,
        passage: SelectedPassage,
) -> str:
    """Identify the source and type of a selected passage."""
    hg = (
        reading.primary
        if passage.source == "primary"
        else reading.transformed
    )

    source = (
        "本卦 · Primary"
        if passage.source == "primary"
        else "变卦 · Transformed"
    )

    match passage.type:
        case "judgment":
            label = "卦辞 · Judgment"
        case "line":
            assert passage.line_index is not None
            label = f"爻辞 · Line {passage.line_index + 1}"
        case "special":
            label = "用九" if hg.name == "乾" else "用六"
        case _:
            raise ValueError(f"Unknown passage type: {passage.type}")

    return f"{hg.name} — {source} — {label}"


def format_passages(
        reading: Reading,
        passages: tuple[SelectedPassage, ...],
) -> str:
    """Plain-text representation of selected passages."""
    rows = ["Selected passages (占辞)"]

    for passage in passages:
        rows.extend([
            "",
            format_passage_label(reading, passage),
            passage.text,
            passage.text_en,
        ])

    return "\n".join(rows)


def show_interpretation(
        console: Console,
        reading: Reading,
        passages: tuple[SelectedPassage, ...],
) -> None:
    """Display selected passages and explain why they were selected."""
    count = reading.cast.moving_lines.bit_count()
    content = Text()

    content.append(
        f"{count} changing {'line' if count == 1 else 'lines'}\n",
        style=f"bold {GOLD}",
    )
    content.append(explain_selection(reading))
    content.append("\n\n")

    for i, passage in enumerate(passages):
        if len(passages) > 1:
            content.append(f"Passage {i + 1}\n", style=MUTED)

        content.append(
            format_passage_label(reading, passage) + "\n",
            style=GOLD,
        )
        content.append(passage.text, style="bold")
        content.append("\n\n")
        content.append(passage.text_en)

        if i < len(passages) - 1:
            content.append("\n\n")

    console.print(
        Panel(
            content,
            title="占 · Interpretation focus",
            border_style=GOLD,
            padding=(1, 2),
        )
    )


# --- Reflection and navigation ---


def show_reflection(console: Console, question: str) -> None:
    """Invite the user to reflect on the reading in their own context."""
    console.rule("静思 · Reflection", style=MUTED)

    if question.strip():
        console.print(Text("Your original question", style=MUTED))
        console.print(Text(question, style="italic"))
        console.print()

    console.print(
        "Consider the selected passages in relation to your question:\n"
        "\n"
        "  • What aspect of your situation do they bring to your attention?\n"
        "  • What might they invite you to reconsider?\n"
        "  • Do they suggest action, patience, or a different perspective?\n"
    )

    console.print(
        Text(
            "Use this reading as a framework for reflection, "
            "rather than a prediction of future events.",
            style=MUTED,
        )
    )


def pause(console: Console, message: str) -> None:
    """Allow the user to advance at their own pace."""
    console.print()
    console.input(Text(message, style=MUTED))
    console.print()
