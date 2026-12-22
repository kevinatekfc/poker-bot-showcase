import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from equity import equity, expand, parse_cards, score  # noqa: E402


class EquityTests(unittest.TestCase):
    def test_hand_order(self):
        hands = ["AsKd9h7c5d3c2h", "AsAd9h7c5d3c2h", "AsAd9h9c5d3c2h", "AsAdAh9c5d3c2h",
                 "Ah2d3c4s5dKcKh", "AhJh9h5h2hKcKd", "AsAdAh9c9d3c2h", "AsAdAhAc9d3c2h",
                 "5h6h7h8h9hAcAd"]
        scores = [score(parse_cards(h)) for h in hands]
        self.assertEqual([s[0] for s in scores], list(range(9)))
        self.assertEqual(scores, sorted(scores))

    def test_wheel_loses_to_six_high_straight(self):
        self.assertLess(score(parse_cards("Ah2d3c4s5dKcQh")), score(parse_cards("2d3c4s5d6hKcQh")))

    def test_combo_counts(self):
        self.assertEqual([len(expand(h)) for h in ("QQ", "AKs", "AKo", "AK")], [6, 4, 12, 16])

    def test_aces_vs_kings(self):
        eq, margin = equity(parse_cards("AsAd"), ["KK"], trials=20_000, seed=1)
        self.assertAlmostEqual(eq, 0.82, delta=0.015)
        self.assertLess(margin, 0.01)

    def test_board_that_plays_is_a_tie(self):
        self.assertEqual(equity(parse_cards("2c3d"), ["44"], parse_cards("AhKhQhJhTh"), 100)[0], 0.5)

    def test_bad_input(self):
        for bad in ("AsAs", "Zz", "A"):
            with self.assertRaises(ValueError):
                parse_cards(bad)


if __name__ == "__main__":
    unittest.main()
