"""Turn every piece of text in the artwork into outlines, saved in tools/lettering.json.

GitHub shows SVGs without web fonts, so the letters have to be shapes. Only needed when
the wording changes, and only on a Mac:
  swiftc -O tools/glyph.swift -o /tmp/glyph
  python3 tools/lettering.py /tmp/glyph anybody-latin-wdth-italic.woff2 hanken-grotesk-latin-wght-normal.woff2
Fonts: Anybody and Hanken Grotesk, both SIL Open Font License.
"""
import json
import subprocess
import sys
from pathlib import Path

from cards import CARDS, HEADINGS, INTRO, LANGUAGES, NAME

glyph, display, body = sys.argv[1:]
letters = {}


def add(kind, text, font, weight, width, size, tracking):
    advance, path = subprocess.check_output(
        [glyph, font, str(weight), str(width), str(size), str(tracking), text], text=True).rstrip("\n").split("\t")
    letters[f"{kind}:{text}"] = [float(advance), path]


add("name", NAME.upper(), display, 900, 94, 133, -4)
add("six", "06", display, 900, 110, 420, -24)
add("intro", INTRO, body, 600, 100, 19, 0)
for text in LANGUAGES:
    add("band", text, display, 900, 100, 19, -.3)
for text in HEADINGS:
    add("heading", text, display, 900, 104, 19, -.2)
for _, name, line1, line2, language in CARDS:
    add("title", name, display, 900, 102, 24, -.5)
    add("line", line1, body, 500, 100, 14, 0)
    add("line", line2, body, 500, 100, 14, 0)
    add("tag", language, body, 700, 100, 12.5, 0)
Path("tools/lettering.json").write_text(json.dumps(letters, indent=0))
