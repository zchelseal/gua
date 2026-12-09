import unittest

from calculation import CastResult, calculate_cast
from display import format_hexagram
from main import format_toss, render_hexagrams
from reference import load_hexagrams


class TestGua(unittest.TestCase):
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
            CastResult(0b001101, 0b010100)
        )

    def test_format_toss(self):
        self.assertEqual(format_toss(1, (2, 3, 2)), "Line 1: T H T")

    def test_render_hexagrams(self):
        cast = calculate_cast((6, 7, 8, 7, 6, 9))
        rendered = render_hexagrams(cast)

        self.assertEqual(rendered.count("○"), 1)
        self.assertEqual(rendered.count("×"), 2)
        self.assertEqual(len(rendered.splitlines()), 7)

    def test_reference(self):
        hexagrams = load_hexagrams()
        cast = calculate_cast((9,) * 6)

        self.assertEqual(hexagrams[cast.primary].name, "乾")
        self.assertEqual(hexagrams[cast.primary ^ cast.moving_lines].name, "坤")

    def test_format_hexagram(self):
        hexagrams = load_hexagrams()
        qian = hexagrams[0b111111]
        result = format_hexagram(qian)

        self.assertIn(qian.name, result)
        self.assertIn(qian.name_en, result)
        self.assertIn(qian.judgment, result)
        self.assertIn(qian.judgment_en, result)


if __name__ == "__main__":
    unittest.main()
