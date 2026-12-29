"""Rebuild the banner, headings and project cards in assets/.

Run from the repository root: python3 tools/cards.py
After changing any wording, run tools/lettering.py first.
Language logos: Devicon (MIT), github.com/devicons/devicon.
"""
import base64
import json
import math
import random
from pathlib import Path

NAVY, PANEL, LINE, WHITE, MUTED, FROST, YELLOW = "#0d1222", "#161d33", "#2a3a5c", "#eef1f6", "#a3adc6", "#8fd8ff", "#ffd02b"
NAME = "harumasa"
INTRO = "Mostly Mac apps, video tools and web components. I also run several websites."
MORE = "All repositories"
LANGUAGES = ["Swift", "Rust", "Python", "TypeScript", "JavaScript"]
HEADINGS = ["Projects", "Activity"]
# Two to a row, similar projects next to each other: web components, Mac apps, then video.
CARDS = [
    ("react-juice.svg", "React Juice", "Animated React components that take on", "your theme. Copy the code or install it.", "TypeScript"),
    ("persona-ui.svg", "Persona UI", "86 loud, angular React components", "you copy into your own project.", "TypeScript"),
    ("supernotch.svg", "SuperNotch", "Music, AI limits and your GitHub graph,", "tucked into the Mac notch.", "Swift"),
    ("stickymirror.png", "StickyMirror", "Keeps iPhone Mirroring on top of your", "other Mac windows while you work.", "Swift"),
    ("gazefar.png", "GazeFar", "A 20-second eye break every 20 minutes,", "in about 1,000 lines of Swift.", "Swift"),
    ("framegrep.svg", "framegrep", "Search your own footage by what you", "see and what is said, fully offline.", "Python"),
]
# Empty margin around the artwork inside each file, as a share of its width, so every logo shows at 60 px.
MARGIN = {"stickymirror.png": 12 / 128, "persona-ui.svg": .03}
STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def text(kind, words, x, y, fill):
    return f'<path transform="translate({x:.1f} {y:.1f})" fill="{fill}" d="{LETTERS[f"{kind}:{words}"][1]}"/>'


def width(kind, words):
    return LETTERS[f"{kind}:{words}"][0]


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'


def picture(path, x, y, size, extra=""):
    kind = "svg+xml" if path.suffix == ".svg" else "png"
    data = base64.b64encode(path.read_bytes()).decode()
    return f'<image {extra} x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/{kind};base64,{data}"/>'


def language_logo(language, x, y, size):
    return picture(Path("assets/languages") / f"{language.lower()}.svg", x, y, size)


def dots(name, colour, step=9, radius=2.5):
    return (f'<pattern id="{name}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{step / 2}" cy="{step / 2}" r="{radius}" fill="{colour}"/></pattern>')


def lens(length, thick, fill, extra=""):
    """A blade stroke: thin at both ends, widest past the middle."""
    return f'<path d="M0 0Q{length * .62:.0f} {-thick} {length} 0Q{length * .62:.0f} {thick} 0 0Z" fill="{fill}" {extra}/>'


def spark_field(rng, count, along, angle):
    """Tapered streaks thrown off a cut; `along` maps 0..1 to a point on it."""
    out = ""
    for _ in range(count):
        at = rng.random()
        x, y = along(at)
        turn = angle + rng.choice((-1, 1)) * rng.uniform(12, 75)
        size, far = rng.uniform(9, 24), rng.uniform(40, 130)
        out += (f'<g transform="translate({x:.0f} {y:.0f}) rotate({turn:.0f})"><path class="spark" style="--d:{far:.0f}px;animation-delay:{at * .07:.3f}s" '
                f'd="M0 0L{size * .8:.1f} {-size * .09:.1f}L{size:.1f} 0L{size * .8:.1f} {size * .09:.1f}Z" fill="{rng.choice((WHITE, FROST, YELLOW))}"/></g>')
    return out


def banner():
    # The cut runs up to the right through the middle of the name; the halves slide apart along it.
    height, strip, left, base = 312, 236, 34, 158
    wide = width("name", NAME.upper())
    rise = .16

    def edge(x):
        return base - 47 + rise * (left + wide / 2 - x)

    rng = random.Random(6)
    tiles = ""
    for i, language in enumerate(LANGUAGES):
        x = left - 2 + i * 98
        tiles += (f'<path d="M{x + 12} {strip + 13}H{x + 96}L{x + 84} {height - 13}H{x}Z" fill="{NAVY}"/>'
                  f'{language_logo(language, x + 30, strip + 20, 36)}')
    return svg(828, height, f"""<style>
.a,.b,.slash,.spark,.bloom{{animation:5s linear infinite}}
.a{{animation-name:a;transform:translate(-9px,-1px)}}.b{{animation-name:b;transform:translate(9px,1.500px)}}
.slash{{animation-name:slash;transform:scale(0)}}.bloom{{animation-name:bloom;opacity:.3}}.spark{{opacity:0;animation-name:spark}}
.belt{{animation:belt 1.250s linear infinite}}@keyframes belt{{to{{transform:translateX(34px)}}}}
@keyframes a{{0%,8%{{transform:none;animation-timing-function:cubic-bezier(.1,.9,.2,1)}}14%{{transform:translate(-9px,-1px)}}84%{{transform:translate(-13px,-1.500px);animation-timing-function:cubic-bezier(.7,0,.2,1)}}93%,100%{{transform:none}}}}
@keyframes b{{0%,8%{{transform:none;animation-timing-function:cubic-bezier(.1,.9,.2,1)}}14%{{transform:translate(9px,1.500px)}}84%{{transform:translate(13px,2px);animation-timing-function:cubic-bezier(.7,0,.2,1)}}93%,100%{{transform:none}}}}
@keyframes slash{{0%,6%{{transform:scale(0,1)}}8%{{transform:scale(1)}}13%,100%{{transform:scale(1,0)}}}}
@keyframes bloom{{0%,7%{{opacity:0}}8.500%{{opacity:1}}20%,82%{{opacity:.3}}92%,100%{{opacity:0}}}}
@keyframes spark{{0%,7.500%{{opacity:0;transform:none}}7.600%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.1,.8,.3,1)}}19%{{opacity:1}}22%,100%{{opacity:0;transform:translateX(var(--d)) scaleX(.2)}}}}
{STILL}
</style><defs>
<path id="n" transform="translate({left} {base})" d="{LETTERS["name:" + NAME.upper()][1]}"/>{dots("dots", FROST)}
<linearGradient id="ice" gradientUnits="userSpaceOnUse" x1="0" y1="-75" x2="0" y2="0"><stop stop-color="#e3f4ff"/><stop offset="1" stop-color="#6cc6f5"/></linearGradient>
<linearGradient id="sky" x2="1" y2="1"><stop stop-color="#0a0e1b"/><stop offset=".55" stop-color="#121a33"/><stop offset="1" stop-color="#17305a"/></linearGradient>
<linearGradient id="fade" x1=".8" y1="0" x2=".25" y2="1"><stop offset=".15" stop-color="#fff"/><stop offset=".95" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="six"><rect width="828" height="{height}" fill="url(#fade)"/></mask>
<linearGradient id="soft" x2="0" y2="1"><stop stop-color="{FROST}" stop-opacity="0"/><stop offset=".5" stop-color="{FROST}" stop-opacity=".55"/><stop offset="1" stop-color="{FROST}" stop-opacity="0"/></linearGradient>
<clipPath id="plate"><path d="M0 0H828V{height - 24}L804 {height}H0Z"/></clipPath><clipPath id="strip"><path d="M556 {strip}H828V{height}H540Z"/></clipPath>
<clipPath id="up"><path d="M-60 -60H900V{edge(900) + .6:.1f}L-60 {edge(-60) + .6:.1f}Z"/></clipPath><clipPath id="down"><path d="M-60 {edge(-60):.1f}L900 {edge(900):.1f}V{height}H-60Z"/></clipPath></defs>
<g clip-path="url(#plate)"><rect width="828" height="{height}" fill="url(#sky)"/>
<g mask="url(#six)" opacity=".4">{text("six", "06", 800 - width("six", "06"), 236, "url(#dots)")}</g>
<g transform="translate(-30 {edge(-30):.1f}) rotate({math.degrees(math.atan(-rise)):.2f})"><rect class="bloom" y="-24" width="910" height="48" fill="url(#soft)"/></g>
<g class="a"><g clip-path="url(#up)"><use href="#n" fill="#fff"/></g></g><g class="b"><g clip-path="url(#down)"><use href="#n" fill="url(#ice)"/></g></g>
<g transform="translate(-30 {edge(-30):.1f}) rotate({math.degrees(math.atan(-rise)):.2f})"><g class="slash">{lens(910, 26, FROST, 'opacity=".45"')}{lens(910, 10, "#fff")}</g></g>
{spark_field(rng, 18, lambda t: (t * 700 + 40, edge(t * 700 + 40)), -9)}
{text("intro", INTRO, left, 204, WHITE)}
<rect y="{strip}" width="828" height="{height - strip}" fill="{YELLOW}"/>{tiles}
<g clip-path="url(#strip)"><g class="belt" fill="{NAVY}">{"".join(f'<path d="M{x} {strip}H{x + 17}L{x + 2} {height}H{x - 15}Z"/>' for x in range(530, 870, 34))}</g></g></g>""")


def heading(words):
    w = round(width("heading", words)) + 44
    bars = "".join(f'<path class="m" style="animation-delay:{i * .13:.2f}s" d="M{w + 14 + i * 14} 6h7l-6 26h-7Z"/>' for i in range(4))
    end = w + 78
    return svg(828, 38, f"""<style>.m{{animation:m 1.800s ease-in-out infinite}}.run{{animation:run 3.600s cubic-bezier(.5,0,.5,1) infinite}}
@keyframes m{{0%,60%,100%{{opacity:.22}}25%{{opacity:1}}}}@keyframes run{{from{{transform:translateX(-160px)}}to{{transform:translateX({828 - end}px)}}}}{STILL}</style>
<defs><linearGradient id="g"><stop stop-color="{FROST}" stop-opacity="0"/><stop offset=".85" stop-color="{FROST}"/><stop offset="1" stop-color="#fff"/></linearGradient><clipPath id="c"><path d="M{end} 0H828V38H{end}Z"/></clipPath></defs>
<path d="M8 0H{w}L{w - 8} 38H0Z" fill="{YELLOW}"/>{text("heading", words, 21, 28.5, NAVY)}<g fill="{YELLOW}">{bars}</g>
<path d="M{end} 18H828V20H{end}Z" fill="{LINE}"/><g clip-path="url(#c)"><rect class="run" x="{end}" y="17.500" width="160" height="3" fill="url(#g)"/></g>""")


def project_logo(name):
    path = Path("assets/logos") / name
    size = 60 / (1 - 2 * MARGIN.get(name, 0))
    return picture(path, round(44 - size / 2, 2), round(62 - size / 2, 2), round(size, 2))


def card(logo, name, line1, line2, language):
    return svg(408, 132, f"""<path d="M0 0H408V104L388 124H0Z" fill="{PANEL}"/><path d="M0 0H100L74 124H0Z" fill="#0f1528"/>
{project_logo(logo)}{language_logo(language, 366, 16, 26)}
{text("title", name, 106, 52, WHITE)}{text("line", line1, 107, 79, MUTED)}{text("line", line2, 107, 99, MUTED)}""")


def more():
    w = round(width("more", MORE)) + 88
    return svg(w, 40, f"""<style>.m{{animation:m 1.800s ease-in-out infinite}}@keyframes m{{0%,60%,100%{{opacity:.22}}25%{{opacity:1}}}}{STILL}</style>
<path d="M11 1H{w - 1}L{w - 11} 39H1Z" fill="{PANEL}" stroke="{YELLOW}" stroke-width="2"/>{text("more", MORE, 25, 27, WHITE)}
<g fill="none" stroke="{YELLOW}" stroke-width="3.500">{"".join(f'<path class="m" style="animation-delay:{i * .13:.2f}s" d="M{w - 52 + i * 11} 13l7 7-7 7"/>' for i in range(3))}</g>""")


if __name__ == "__main__":
    LETTERS = json.loads(Path("tools/lettering.json").read_text())
    Path("assets/banner.svg").write_text(banner())
    Path("assets/more.svg").write_text(more())
    for words in HEADINGS:
        Path(f"assets/{words.lower()}.svg").write_text(heading(words))
    for entry in CARDS:
        Path(f"assets/cards/{Path(entry[0]).stem}.svg").write_text(card(*entry))
