import unittest

from experiment import RATES, due, replay


class IndexTests(unittest.TestCase):
    def test_byte_fallback(self):
        self.assertFalse(due(0, 18, 2, 63, 0))
        self.assertTrue(due(2, 2, 2, 64, 8))

    def test_boundary_and_offset(self):
        self.assertFalse(due(4, 5, 2, 1, 8))
        self.assertTrue(due(4, 5, 3, 1, 8))
        self.assertTrue(due(3599, 3600, 2, 1, 8))

    def test_slow_stream(self):
        self.assertEqual(replay(180, 2, 8, hours=1), (19, 180))

    def test_arm_reference_runs(self):
        for width, expected, total in (
            (0, [103, 103, 41, 104, 1181, 1157, 1163, 1187], 398),
            (8, [8, 8, 7, 8, 18, 18, 18, 18], 5510),
        ):
            rows = [replay(rate, i + 2, width) for i, rate in enumerate(RATES)]
            self.assertEqual([p for p, _ in rows], expected)
            self.assertEqual(sum(n for _, n in rows), total)


if __name__ == '__main__':
    unittest.main()
