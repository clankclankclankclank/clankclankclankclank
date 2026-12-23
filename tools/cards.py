"""Rebuild the name and project cards in assets/, in light and dark.

Run from the repository root: python3 tools/cards.py
"""
import base64
from html import escape
from pathlib import Path

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
# GitHub's own surface colours: fill, border, title, text
THEMES = {"light": ("#f6f8fa", "#d1d9e0", "#1f2328", "#59636e"),
          "dark": ("#151b23", "#3d444d", "#f0f6fc", "#9198a1")}
CARDS = [
    ("react-juice.svg", "React Juice", "Animated React components that take on", "your theme. Copy the code or install it.", "TypeScript"),
    ("supernotch.svg", "SuperNotch", "Music, AI limits and your GitHub graph,", "tucked into the Mac notch.", "Swift"),
    ("framecut.png", "Framecut", "A video editor that runs on your machine,", "with GPU effects and ProRes export.", "Rust"),
    ("persona-ui.svg", "Persona UI", "86 loud, angular React components", "you copy into your own project.", "TypeScript"),
    ("framegrep.svg", "framegrep", "Search hours of footage by what you see", "and what’s said.", "Python"),
    ("srtstudio.png", "SRT Studio", "Transcribe audio and edit the subtitles,", "in the browser or on Windows.", "Python"),
    ("gazefar.png", "GazeFar", "A 20-second eye break every 20 minutes,", "in about 1,000 lines of Swift.", "Swift"),
]


def card(logo, name, line1, line2, language, theme):
    fill, border, title, text = THEMES[theme]
    path = Path("assets/logos") / logo
    kind = "svg+xml" if path.suffix == ".svg" else "png"
    data = base64.b64encode(path.read_bytes()).decode()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 408 116" width="408" height="116" font-family="{FONT}"><rect x=".5" y=".5" width="407" height="115" rx="8" fill="{fill}" stroke="{border}"/><image x="20" y="28" width="60" height="60" href="data:image/{kind};base64,{data}"/><text x="100" y="41" font-size="18" font-weight="600" fill="{title}">{escape(name)}</text><text x="388" y="40" text-anchor="end" font-size="13" fill="{text}">{language}</text><g font-size="14" fill="{text}"><text x="100" y="67">{escape(line1)}</text><text x="100" y="87">{escape(line2)}</text></g></svg>
"""


def name(theme):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 828 60" width="828" height="60"><text x="-2" y="46" font-family="{FONT}" font-size="50" font-weight="700" letter-spacing="-1.5" fill="{THEMES[theme][2]}">clankclankclankclank</text></svg>
"""


if __name__ == "__main__":
    for theme in THEMES:
        Path(f"assets/name-{theme}.svg").write_text(name(theme))
        for logo, *rest in CARDS:
            Path(f"assets/cards/{Path(logo).stem}-{theme}.svg").write_text(card(logo, *rest, theme))
