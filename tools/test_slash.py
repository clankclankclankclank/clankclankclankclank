import re
import unittest
import xml.etree.ElementTree as ET

import slash


class SlashTest(unittest.TestCase):
    def test_every_square_is_cut_exactly_once(self):
        targets = {(week, day): 1 for week in range(53) for day in range(7)}
        cut = [cell for *_, hit in slash.plan(targets) for _, cell in hit]
        self.assertEqual(sorted(cut), sorted(targets))

    def test_the_two_halves_make_the_whole_square(self):
        def area(part):
            return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(part, part[1:] + part[:1]))) / 2
        x, y = slash.centre((4, 2))
        for angle in (-.9, -.1, .3, .9):
            above, below = slash.halves((4, 2), x, y + 2, angle)
            self.assertAlmostEqual(area(above) + area(below), slash.BRICK ** 2, delta=12)
            self.assertLess(sum(p[1] for p in above) / len(above), sum(p[1] for p in below) / len(below))

    def test_empty_partial_and_full_years_are_valid_and_keep_time_order(self):
        for level in (0, 3):
            days = {(week, day): level for week in range(53) for day in range(7) if week or day > 2}
            drawing = slash.draw(days)
            ET.fromstring(drawing)
            for block in re.findall(r"@keyframes \w+\{(.*?\})\}", drawing):
                times = [float(t) for t in re.findall(r"([\d.]+)%", block)]
                self.assertEqual(times, sorted(times))


if __name__ == "__main__":
    unittest.main()
