import re
import unittest
import xml.etree.ElementTree as ET

import archery


class ArcheryTest(unittest.TestCase):
    def test_every_contribution_is_hit_after_its_arrow_leaves(self):
        targets = {(week, day): 1 for week in range(53) for day in range(7) if (week + day) % 3}
        shots, hits, end = archery.plan(targets, 400)
        self.assertEqual(set(hits), set(targets))
        released = {week: (releases, done) for week, _, _, releases, done in shots}
        for (week, _), hit in hits.items():
            self.assertTrue(released[week][0] < hit < released[week][1] < end)

    def test_shots_never_overlap(self):
        shots, _, _ = archery.plan({(week, 0): 1 for week in range(53)}, 400)
        for before, after in zip(shots, shots[1:]):
            self.assertLess(before[3], after[1])

    def test_empty_partial_and_full_years_are_valid_and_keep_time_order(self):
        for level in (0, 3):
            days = {(week, day): level for week in range(53) for day in range(7) if week or day > 2}
            drawing = archery.draw(days)
            ET.fromstring(drawing)
            for block in re.findall(r"@keyframes \w+\{(.*?\})\}", drawing):
                times = [float(t) for t in re.findall(r"([\d.]+)%\{", block)]
                self.assertEqual(times, sorted(set(times)))
                self.assertEqual((times[0], times[-1]), (0, 100))


if __name__ == "__main__":
    unittest.main()
