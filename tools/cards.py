"""Rebuild the banner, headings and project cards in assets/.

Run from the repository root: python3 tools/cards.py
After changing any wording, run tools/lettering.py first.
"""
import base64
import json
from pathlib import Path

NAVY, PANEL, WHITE, MUTED, FROST, YELLOW = "#0d1222", "#161d33", "#eef1f6", "#a3adc6", "#8fd8ff", "#ffd02b"
NAME = "harumasa"
INTRO = "Mostly Mac apps, video tools and web components."
LANGUAGES = ["Swift", "Rust", "Python", "TypeScript", "JavaScript"]
HEADINGS = ["Projects", "Activity"]
CARDS = [
    ("react-juice.svg", "React Juice", "Animated React components that take on", "your theme. Copy the code or install it.", "TypeScript"),
    ("supernotch.svg", "SuperNotch", "Music, AI limits and your GitHub graph,", "tucked into the Mac notch.", "Swift"),
    ("stickymirror.png", "StickyMirror", "Keeps iPhone Mirroring on top of your", "other Mac windows while you work.", "Swift"),
    ("persona-ui.svg", "Persona UI", "86 loud, angular React components", "you copy into your own project.", "TypeScript"),
    ("srtstudio.png", "SRT Studio", "Transcribe audio and edit the subtitles,", "in the browser or on Windows.", "Python"),
    ("gazefar.png", "GazeFar", "A 20-second eye break every 20 minutes,", "in about 1,000 lines of Swift.", "Swift"),
]


def text(kind, words, x, y, fill, extra=""):
    return f'<path transform="translate({x:.1f} {y:.1f})" fill="{fill}" {extra}d="{LETTERS[f"{kind}:{words}"][1]}"/>'


def width(kind, words):
    return LETTERS[f"{kind}:{words}"][0]


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'


def banner():
    # The blade runs along y = 176 - .16 x; each half of the name is clipped to its side and slides along it.
    word = NAME.upper()
    name = text("name", word, 38, 178, WHITE)
    band, at = "", 34
    for language in LANGUAGES:
        band += text("band", language, at, 325, NAVY)
        at += width("band", language) + 46
    return svg(828, 346, f"""<style>
.a,.b,.blade{{animation:9s cubic-bezier(.2,.9,.2,1) infinite}}
.a{{animation-name:a;transform:translate(-13px,2.1px)}}.b{{animation-name:b;transform:translate(13px,-2.1px)}}
.blade{{animation-name:blade;opacity:.9}}
@keyframes a{{0%,5%{{transform:none}}9%,94%{{transform:translate(-13px,2.1px)}}100%{{transform:none}}}}
@keyframes b{{0%,5%{{transform:none}}9%,94%{{transform:translate(13px,-2.1px)}}100%{{transform:none}}}}
@keyframes blade{{0%,3%{{stroke-dashoffset:900;opacity:1;stroke-width:9}}5.500%{{stroke-dashoffset:0;opacity:1;stroke-width:9}}9%,94%{{stroke-dashoffset:0;opacity:.9;stroke-width:2.5}}98%,100%{{stroke-dashoffset:0;opacity:0;stroke-width:2.5}}}}
@media(prefers-reduced-motion:reduce){{.a,.b,.blade{{animation:none}}}}
</style><defs>
<pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4.500" cy="4.500" r="2.500" fill="{FROST}"/></pattern>
<linearGradient id="fade" x1=".8" y1="0" x2=".25" y2="1"><stop offset=".15" stop-color="#fff"/><stop offset=".95" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="six"><rect width="828" height="346" fill="url(#fade)"/></mask>
<clipPath id="plate"><path d="M0 0H828V322L804 346H0Z"/></clipPath>
<clipPath id="up"><path d="M-60 -60H900V32L-60 185.600Z"/></clipPath><clipPath id="down"><path d="M-60 185.600L900 32V346H-60Z"/></clipPath></defs>
<g clip-path="url(#plate)"><rect width="828" height="346" fill="{NAVY}"/>
<g mask="url(#six)" opacity=".5">{text("six", "06", 262, 288, "url(#dots)")}</g>
<g class="a"><g clip-path="url(#up)">{name}</g></g><g class="b"><g clip-path="url(#down)">{name}</g></g>
<path class="blade" d="M-10 177.600L838 41.900" stroke="{FROST}" stroke-width="2.500" stroke-dasharray="900" fill="none"/>
{text("intro", INTRO, 34, 250, WHITE)}
<rect y="292" width="828" height="54" fill="{YELLOW}"/>{band}</g>""")


def heading(words):
    w = round(width("heading", words)) + 44
    return svg(w, 36, f'<path d="M8 0H{w}L{w - 8} 36H0Z" fill="{YELLOW}"/>' + text("heading", words, 21, 25, NAVY))


def card(logo, name, line1, line2, language):
    path = Path("assets/logos") / logo
    kind = "svg+xml" if path.suffix == ".svg" else "png"
    data = base64.b64encode(path.read_bytes()).decode()
    tag = width("tag", language)
    return svg(408, 132, f'<path d="M0 0H408V104L388 124H0Z" fill="{PANEL}"/>'
               f'<path d="M{408 - tag - 34:.1f} 0H408V25H{408 - tag - 41:.1f}Z" fill="{YELLOW}"/>'
               + text("tag", language, 408 - tag - 16, 17, NAVY)
               + f'<image x="20" y="32" width="60" height="60" href="data:image/{kind};base64,{data}"/>'
               + text("title", name, 98, 55, WHITE) + text("line", line1, 99, 80, MUTED) + text("line", line2, 99, 100, MUTED))


if __name__ == "__main__":
    LETTERS = json.loads(Path("tools/lettering.json").read_text())
    Path("assets/banner.svg").write_text(banner())
    for words in HEADINGS:
        Path(f"assets/{words.lower()}.svg").write_text(heading(words))
    for entry in CARDS:
        Path(f"assets/cards/{Path(entry[0]).stem}.svg").write_text(card(*entry))
