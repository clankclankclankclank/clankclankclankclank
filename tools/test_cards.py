import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).parent.parent


class CardsTest(unittest.TestCase):
    def test_every_picture_on_the_profile_is_valid_moves_and_can_stand_still(self):
        pictures = [*ROOT.glob("assets/*.svg"), *ROOT.glob("assets/cards/*.svg")]
        self.assertGreater(len(pictures), 8)
        for name in pictures:
            with self.subTest(name.stem):
                drawing = name.read_text()
                ET.fromstring(drawing)
                self.assertIn("infinite", drawing)
                self.assertIn("prefers-reduced-motion:reduce", drawing)


if __name__ == "__main__":
    unittest.main()
