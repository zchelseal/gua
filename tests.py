import unittest

from calculation import CastResult, calculate_cast, HEXAGRAM_LINES
from display import format_hexagram
from main import format_toss, render_hexagrams
from reference import load_hexagrams
from reading import build_reading, select_passages, SelectedPassage


class TestCalculation(unittest.TestCase):
    def test_uniform_lines(self):
        # all-yin/yang & all-moving/stable cases
        self.assertEqual(calculate_cast((7,) * 6), CastResult(0b111111, 0))
        self.assertEqual(calculate_cast((8,) * 6), CastResult(0b000000, 0))
        self.assertEqual(calculate_cast((9,) * 6), CastResult(0b111111, 0b111111))
        self.assertEqual(calculate_cast((6,) * 6), CastResult(0b000000, 0b111111))

    def test_mixed_lines(self):
        # ex. check bit positions and bottom-to-top ordering
        self.assertEqual(
            calculate_cast((7, 8, 9, 7, 6, 8)),
            CastResult(0b001101, 0b010100),
        )


class TestReference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hexagrams = load_hexagrams()

    def test_reference_lookup(self):
        cast = calculate_cast((9,) * 6)

        self.assertEqual(
            self.hexagrams[cast.primary].name, "乾"
        )
        self.assertEqual(
            self.hexagrams[cast.primary ^ cast.moving_lines].name, "坤"
        )

    def test_completeness(self):
        self.assertEqual(
            set(self.hexagrams),
            set(range(1 << HEXAGRAM_LINES)),
        )

    def test_king_wen_numbers(self):
        self.assertEqual(
            sorted(hg.number for hg in self.hexagrams.values()),
            list(range(1, 65)),
        )

    def test_bilingual_texts(self):
        for key, hg in self.hexagrams.items():
            for field in ("name", "name_en", "judgment", "judgment_en"):
                with self.subTest(hexagram=key, field=field):
                    text = getattr(hg, field)
                    self.assertIsInstance(text, str)
                    self.assertTrue(text.strip())

    def test_bilingual_lines(self):
        for key, hg in self.hexagrams.items():
            for field in ("lines", "lines_en"):
                with self.subTest(hexagram=key, field=field):
                    lines = getattr(hg, field)
                    self.assertEqual(len(lines), HEXAGRAM_LINES)

                    for text in lines:
                        self.assertIsInstance(text, str)
                        self.assertTrue(text.strip())

    def test_special_passages(self):
        for key, hg in self.hexagrams.items():
            with self.subTest(hexagram=key):
                if key in (0b111111, 0b000000):
                    self.assertIsInstance(hg.special, str)
                    self.assertIsInstance(hg.special_en, str)
                    self.assertTrue(hg.special.strip())
                    self.assertTrue(hg.special_en.strip())
                else:
                    self.assertIsNone(hg.special)
                    self.assertIsNone(hg.special_en)


class TestReading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hexagrams = load_hexagrams()

    def test_build_reading(self):
        # 乾, with the first two lines moving
        cast = CastResult(0b111111, 0b000011)
        reading = build_reading(cast, self.hexagrams)

        # Correct cast and hexagram lookup
        self.assertEqual(reading.cast, cast)
        self.assertEqual(reading.primary, self.hexagrams[0b111111])
        self.assertEqual(reading.transformed, self.hexagrams[0b111100])

        # Exactly six lines, ordered bottom to top
        self.assertEqual(len(reading.lines), HEXAGRAM_LINES)
        self.assertEqual(
            [line.moving for line in reading.lines],
            [True, True, False, False, False, False],
        )

        # Chinese and English texts are correctly associated
        for i, line in enumerate(reading.lines):
            with self.subTest(line=i):
                self.assertEqual(line.primary, reading.primary.lines[i])
                self.assertEqual(line.primary_en, reading.primary.lines_en[i])
                self.assertEqual(line.transformed, reading.transformed.lines[i])
                self.assertEqual(line.transformed_en, reading.transformed.lines_en[i])

    def test_judgment_retrieval(self):
        # 乾 -> 坤
        cast = CastResult(0b111111, 0b111111)
        reading = build_reading(cast, self.hexagrams)

        for source in ("primary", "transformed"):
            with self.subTest(source=source):
                hg = getattr(reading, source)

                self.assertEqual(
                    reading.judgment(source),
                    SelectedPassage(
                        source,
                        "judgment",
                        hg.judgment,
                        hg.judgment_en,
                    ),
                )

    def test_line_retrieval(self):
        cast = CastResult(0b111111, 0b111111)
        reading = build_reading(cast, self.hexagrams)

        for source in ("primary", "transformed"):
            hg = getattr(reading, source)

            for i in range(HEXAGRAM_LINES):
                with self.subTest(source=source, line=i):
                    self.assertEqual(
                        reading.line(source, i),
                        SelectedPassage(
                            source,
                            "line",
                            hg.lines[i],
                            hg.lines_en[i],
                            i,
                        ),
                    )

    def test_select_passages(self):
        # Use 泰 as the primary hexagram to avoid special passages.
        primary = 0b000111

        # Expected passages: (source, type, line_index), ordered by priority.
        cases = [
            # 0 moving lines
            (0b000000, [
                ("primary", "judgment", None),
            ]),

            # 1 moving line: index 2
            (0b000100, [
                ("primary", "line", 2),
            ]),

            # 2 moving lines: indices 1, 4
            (0b010010, [
                ("primary", "line", 4),
                ("primary", "line", 1),
            ]),

            # 3 moving lines: indices 0, 2, 5
            (0b100101, [
                ("primary", "judgment", None),
                ("transformed", "judgment", None),
            ]),

            # 4 moving lines: stable indices 1, 4
            (0b101101, [
                ("transformed", "line", 1),
                ("transformed", "line", 4),
            ]),

            # 5 moving lines: stable index 4
            (0b101111, [
                ("transformed", "line", 4),
            ]),

            # 6 moving lines
            (0b111111, [
                ("transformed", "judgment", None),
            ]),
        ]

        for moving, expected in cases:
            with self.subTest(moving=f"{moving:06b}"):
                cast = CastResult(primary, moving)
                reading = build_reading(cast, self.hexagrams)

                passages = select_passages(reading)
                actual = [
                    (p.source, p.type, p.line_index)
                    for p in passages
                ]

                self.assertEqual(actual, expected)

    def test_select_special_passages(self):
        cases = [
            (0b111111, "见群龙无首，吉。"),  # 用九
            (0b000000, "利永贞。"),  # 用六
        ]

        for primary, expected_text in cases:
            with self.subTest(primary=f"{primary:06b}"):
                cast = CastResult(primary, 0b111111)
                reading = build_reading(cast, self.hexagrams)

                self.assertEqual(
                    select_passages(reading),
                    (
                        SelectedPassage(
                            "primary",
                            "special",
                            expected_text,
                            reading.primary.special_en,
                        ),
                    ),
                )


class TestDisplay(unittest.TestCase):
    def test_format_hexagram(self):
        hexagrams = load_hexagrams()
        qian = hexagrams[0b111111]
        result = format_hexagram(qian)

        self.assertEqual(
            result,
            f"#1 乾 — {qian.name_en}",
        )


class TestMain(unittest.TestCase):
    def test_format_toss(self):
        self.assertEqual(format_toss(1, (2, 3, 2)), "Line 1: T H T")

    def test_render_hexagrams(self):
        cast = calculate_cast((6, 7, 8, 7, 6, 9))
        rendered = render_hexagrams(cast)

        self.assertEqual(rendered.count("○"), 1)
        self.assertEqual(rendered.count("×"), 2)
        self.assertEqual(len(rendered.splitlines()), 7)


if __name__ == "__main__":
    unittest.main()
