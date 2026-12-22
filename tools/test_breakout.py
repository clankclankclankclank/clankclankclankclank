import unittest
import xml.etree.ElementTree as ET

import breakout


class BreakoutTest(unittest.TestCase):
    def test_clears_every_brick_and_stays_on_the_board(self):
        bricks = {(week, day): 1 + (week + day) % 4 for week in range(53) for day in range(7)}
        width = 844
        ball, paddle, hits, end = breakout.play(bricks, width)
        self.assertEqual(set(hits), set(bricks))
        self.assertLess(end, breakout.MAX_SECONDS)
        self.assertTrue(all(0 <= x <= width and 0 <= y <= breakout.PADDLE_Y for _, x, y in ball))
        times = [t for t, _, _ in ball]
        self.assertEqual(times, sorted(times))

    def test_the_paddle_is_under_the_ball_at_every_bounce(self):
        ball, paddle, _, _ = breakout.play({(0, 0): 1, (52, 6): 4, (30, 2): 2}, 844)
        where = {t: x for t, x, _ in ball}
        for time, x in paddle:
            self.assertLessEqual(abs(where[time] - x), breakout.PADDLE / 2)

    def test_empty_partial_and_full_years_are_valid_svg(self):
        for level in (0, 3):
            days = {(week, day): level for week in range(53) for day in range(7) if week or day > 2}
            for theme in breakout.THEMES.values():
                ET.fromstring(breakout.draw(days, theme))


if __name__ == "__main__":
    unittest.main()
