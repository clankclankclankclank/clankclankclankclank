"""Turn every piece of text in the artwork into outlines, saved in tools/lettering.json.

GitHub shows SVGs without web fonts, so the letters have to be shapes. Only needed when
the wording changes, and only on a Mac:
  swiftc -O tools/glyph.swift -o /tmp/glyph
  python3 tools/lettering.py /tmp/glyph barlow-condensed-latin-800-italic.woff2 barlow-latin-500-normal.woff2 jetbrains-mono-latin-600-normal.woff2
Fonts: Barlow Condensed, Barlow and JetBrains Mono, all SIL Open Font License.
"""
import json
import subprocess
import sys
from pathlib import Path

from cards import CARDS, CODE, HEADINGS, INTRO, MORE, NAME, PROFILE, SMALL, TERMINAL, TRAFFIC

glyph, display, body, mono = sys.argv[1:]
letters = {}


def add(kind, text, font, weight, width, size, tracking):
    advance, path = subprocess.check_output(
        [glyph, font, str(weight), str(width), str(size), str(tracking), text], text=True).rstrip("\n").split("\t")
    letters[f"{kind}:{text}"] = [float(advance), path]


add("name", NAME.upper(), display, 800, 100, 100, 0)
add("six", "06", display, 800, 100, 300, -7)
for line in INTRO:
    add("intro", line, body, 500, 100, 19, 0)
add("more", MORE, display, 800, 100, 21, .3)
for text in HEADINGS:
    add("heading", text, display, 800, 100, 27, .3)
for _, name, lines, _ in CARDS:
    add("title", name, display, 800, 100, 33, .3)
    for line in lines:
        add("line", line, body, 500, 100, 15, 0)
add("big", PROFILE[0], display, 800, 100, 66, 0)
for line in PROFILE[1]:
    add("intro", line, body, 500, 100, 19, 0)
add("more", PROFILE[2], display, 800, 100, 21, .3)
add("title", TRAFFIC[0], display, 800, 100, 33, .3)
for line in TRAFFIC[1]:
    add("line", line, body, 500, 100, 15, 0)
for words in SMALL:
    add("small", words, body, 500, 100, 12, 0)
for words, _ in CODE:
    add("code", words.strip(), mono, 500, 100, 8.5, 0)
for words in TERMINAL:
    add("mono", words, mono, 600, 100, 11, -.2)
Path("tools/lettering.json").write_text(json.dumps(letters, indent=0))
