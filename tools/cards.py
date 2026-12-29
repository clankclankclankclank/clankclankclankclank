"""Rebuild the banner, headings and project cards in assets/.

Run from the repository root: python3 tools/cards.py
After changing any wording, run tools/lettering.py first.
Language logos: Devicon (MIT), github.com/devicons/devicon.
"""
import base64
import json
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
    ("srtstudio.png", "SRT Studio", "Transcribe audio and edit the subtitles,", "in the browser or on Windows.", "Python"),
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


def bolt(rng, x1, y1, x2, y2, steps, spread):
    """A jagged line between two points."""
    path = f"M{x1} {y1}"
    for i in range(1, steps):
        path += f"L{x1 + (x2 - x1) * i / steps + rng.uniform(-7, 7):.0f} {y1 + (y2 - y1) * i / steps + rng.uniform(-spread, spread):.0f}"
    return path + f"L{x2} {y2}"


def banner():
    # The blade runs along y = 244 - .16 x. Each half of the name is clipped to its side and slides along it.
    rng = random.Random(6)

    def edge(x):
        return 244 - .16 * x

    sparks = ""
    for i in range(22):
        x = rng.uniform(40, 800)
        side = rng.choice((-1, 1))
        dx, dy, size = rng.uniform(30, 130) * side, -side * rng.uniform(-14, 60), rng.uniform(5, 13)
        sparks += (f'<path class="spark" style="--x:{dx:.0f}px;--y:{dy:.0f}px;animation-delay:{x / 828 * .12:.2f}s" '
                   f'd="M{x:.0f} {edge(x) - size:.1f}l{size * .5:.1f} {size:.1f}l{-size * .5:.1f} {size:.1f}l{-size * .5:.1f} {-size:.1f}Z" '
                   f'fill="{rng.choice((FROST, WHITE, YELLOW))}"/>')
    bolts = "".join(f'<path class="bolt z{i}" d="{bolt(rng, -10, 246, 838, 110, 24, 13)}"/>' for i in range(3))
    tiles = ""
    for i, language in enumerate(LANGUAGES):
        x = 32 + i * 106
        tiles += (f'<g><path d="M{x + 13} 352H{x + 104}L{x + 91} 410H{x}Z" fill="{NAVY}"/>'
                  f'{language_logo(language, x + 32, 363, 40)}</g>')
    half = (f'<use href="#n" x="7" y="7" fill="#24507a"/><use href="#n" fill="url(#steel)"/>'
            '<g clip-path="url(#letters)" mask="url(#low)"><rect y="88" width="828" height="156" fill="url(#hatch)"/></g>')
    return svg(828, 424, f"""<style>
.glow{{animation:glow 5s linear infinite}}.belt{{animation:belt 1.250s linear infinite}}@keyframes belt{{to{{transform:translateX(34px)}}}}
.a,.b,.blade,.cut,.spark,.ghost{{animation:5s linear infinite}}
.a{{animation-name:a;transform:translate(-13px,2.1px)}}.b{{animation-name:b;transform:translate(13px,-2.1px)}}
.blade{{animation-name:blade}}.cut{{opacity:0;stroke-dasharray:900}}.c1{{animation-name:c1}}.c2{{animation-name:c2}}.c3{{animation-name:c3}}
.spark{{opacity:0;transform-box:fill-box;transform-origin:center;animation-name:spark;animation-timing-function:cubic-bezier(.1,.7,.3,1)}}
.ghost{{opacity:0}}.g1{{animation-name:g1}}.g2{{animation-name:g2}}
.bolt{{fill:none;stroke:{WHITE};stroke-width:1.600;stroke-linejoin:bevel;opacity:0;animation:5s steps(1) infinite}}.z0{{animation-name:z0}}.z1{{animation-name:z1}}.z2{{animation-name:z2}}
@keyframes a{{0%,8%{{transform:none;animation-timing-function:cubic-bezier(.1,.9,.2,1)}}11%{{transform:translate(-19px,3px)}}14%,87%{{transform:translate(-13px,2.1px);animation-timing-function:cubic-bezier(.65,0,.35,1)}}95%,100%{{transform:none}}}}
@keyframes b{{0%,8%{{transform:none;animation-timing-function:cubic-bezier(.1,.9,.2,1)}}11%{{transform:translate(19px,-3px)}}14%,87%{{transform:translate(13px,-2.1px);animation-timing-function:cubic-bezier(.65,0,.35,1)}}95%,100%{{transform:none}}}}
@keyframes blade{{0%,7%{{stroke-dashoffset:900;stroke-width:13}}8.200%{{stroke-dashoffset:0;stroke-width:13}}12%,86%{{stroke-dashoffset:0;stroke-width:3;animation-timing-function:cubic-bezier(.65,0,.35,1)}}94%,100%{{stroke-dashoffset:-900;stroke-width:3}}}}
@keyframes glow{{0%,7.200%{{opacity:0}}8.500%{{opacity:.8}}14%,86%{{opacity:.45}}93%,100%{{opacity:0}}}}
@keyframes c1{{0%,3%{{stroke-dashoffset:900;opacity:1}}4%{{stroke-dashoffset:0;opacity:1}}6%,100%{{stroke-dashoffset:-900;opacity:0}}}}
@keyframes c2{{0%,4.200%{{stroke-dashoffset:-900;opacity:1}}5.200%{{stroke-dashoffset:0;opacity:1}}7.200%,100%{{stroke-dashoffset:900;opacity:0}}}}
@keyframes c3{{0%,5.400%{{stroke-dashoffset:900;opacity:1}}6.400%{{stroke-dashoffset:0;opacity:1}}8.400%,100%{{stroke-dashoffset:-900;opacity:0}}}}
@keyframes spark{{0%,7.300%{{opacity:0;transform:none}}7.600%{{opacity:1;transform:none}}16%{{opacity:.9}}21%,100%{{opacity:0;transform:translate(var(--x),var(--y)) scale(.35)}}}}
@keyframes g1{{0%,7.800%{{opacity:0;transform:none}}8.200%{{opacity:.75;transform:translate(-22px,0)}}10.500%{{opacity:.35;transform:translate(-9px,0)}}12%,100%{{opacity:0;transform:none}}}}
@keyframes g2{{0%,7.800%{{opacity:0;transform:none}}8.200%{{opacity:.75;transform:translate(22px,0)}}10.500%{{opacity:.35;transform:translate(9px,0)}}12%,100%{{opacity:0;transform:none}}}}
@keyframes z0{{0%{{opacity:0}}8%{{opacity:1}}8.600%{{opacity:0}}9.800%{{opacity:.9}}10.300%{{opacity:0}}}}
@keyframes z1{{0%{{opacity:0}}8.600%{{opacity:1}}9.200%{{opacity:0}}11%{{opacity:.7}}11.400%{{opacity:0}}}}
@keyframes z2{{0%{{opacity:0}}9.200%{{opacity:1}}9.800%{{opacity:0}}}}
{STILL}
</style><defs>
<path id="n" transform="translate({(828 - width("name", NAME.upper())) / 2 - 2:.1f} 235)" d="{LETTERS["name:" + NAME.upper()][1]}"/>
<clipPath id="letters"><use href="#n"/></clipPath>
{dots("dots", FROST)}
<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="1.300" height="5" fill="#2b6b99" opacity=".55"/></pattern>
<linearGradient id="hatchfade" x2="0" y2="1"><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="low"><rect y="88" width="828" height="156" fill="url(#hatchfade)"/></mask>
<linearGradient id="steel" gradientUnits="userSpaceOnUse" x1="0" y1="92" x2="0" y2="240"><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#b7cdea"/></linearGradient>
<linearGradient id="sky" x2="1" y2="1"><stop stop-color="#0a0e1b"/><stop offset=".55" stop-color="#121a33"/><stop offset="1" stop-color="#17305a"/></linearGradient>
<linearGradient id="fade" x1=".8" y1="0" x2=".25" y2="1"><stop offset=".15" stop-color="#fff"/><stop offset=".95" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="six"><rect width="828" height="424" fill="url(#fade)"/></mask>
<filter id="glow" x="-5%" y="-60%" width="110%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>
<clipPath id="plate"><path d="M22 0H828V398L802 424H0V22Z"/></clipPath>
<clipPath id="strip"><path d="M594 338H828V424H575Z"/></clipPath>
<clipPath id="up"><path d="M-60 -60H900V101L-60 254.600Z"/></clipPath><clipPath id="down"><path d="M-60 253.600L900 100V424H-60Z"/></clipPath></defs>
<g clip-path="url(#plate)"><rect width="828" height="424" fill="url(#sky)"/>
<g mask="url(#six)" opacity=".38">{text("six", "06", 806 - width("six", "06"), 326, "url(#dots)")}</g>
<path d="M-10 245.600L838 109.900" stroke="{FROST}" stroke-width="16" class="glow" opacity=".45" filter="url(#glow)"/>
<use class="ghost g1" href="#n" fill="{YELLOW}"/><use class="ghost g2" href="#n" fill="{FROST}"/>
<g class="a"><g clip-path="url(#up)">{half}</g></g><g class="b"><g clip-path="url(#down)">{half}</g></g>
<path class="blade" d="M-10 245.600L838 109.900" stroke="{FROST}" stroke-width="3" stroke-dasharray="900" fill="none"/>
<g stroke="{WHITE}" stroke-width="3"><path class="cut c1" d="M60 70L790 290"/><path class="cut c2" d="M180 320L620 40"/><path class="cut c3" d="M20 150L810 205"/></g>
{bolts}{sparks}
{text("intro", INTRO, 34, 303, WHITE)}
<rect y="338" width="828" height="86" fill="{YELLOW}"/><path d="M0 338H828V341H0Z" fill="{WHITE}" opacity=".7"/>
{tiles}
<g clip-path="url(#strip)"><g class="belt" fill="{NAVY}">{"".join(f'<path d="M{x} 338H{x + 17}L{x - 2} 424H{x - 19}Z"/>' for x in range(560, 870, 34))}</g></g></g>""")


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
    if name == "srtstudio.png":  # the only one without its own tile
        return f'<rect x="14" y="32" width="60" height="60" rx="13" fill="#0c0b0e"/>{picture(path, 21, 39, 46)}'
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
