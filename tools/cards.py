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
INTRO = "Mostly Mac apps, video tools and web components."
MORE = "All repositories"
LANGUAGES = ["Swift", "Rust", "Python", "TypeScript", "JavaScript"]
HEADINGS = ["Projects", "Activity"]
CARDS = [
    ("react-juice.svg", "React Juice", "Animated React components that take on", "your theme. Copy the code or install it.", "TypeScript", "#ff7a55"),
    ("supernotch.svg", "SuperNotch", "Music, AI limits and your GitHub graph,", "tucked into the Mac notch.", "Swift", "#ff5c2b"),
    ("stickymirror.png", "StickyMirror", "Keeps iPhone Mirroring on top of your", "other Mac windows while you work.", "Swift", "#4b8bff"),
    ("persona-ui.svg", "Persona UI", "86 loud, angular React components", "you copy into your own project.", "TypeScript", "#ff2d46"),
    ("srtstudio.png", "SRT Studio", "Transcribe audio and edit the subtitles,", "in the browser or on Windows.", "Python", "#4fd0a0"),
    ("gazefar.png", "GazeFar", "A 20-second eye break every 20 minutes,", "in about 1,000 lines of Swift.", "Swift", "#5fe0e6"),
]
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
    for i in range(34):
        x = rng.uniform(40, 800)
        side = rng.choice((-1, 1))
        dx, dy, size = rng.uniform(30, 130) * side, -side * rng.uniform(-14, 60), rng.uniform(5, 13)
        sparks += (f'<path class="spark" style="--x:{dx:.0f}px;--y:{dy:.0f}px;animation-delay:{x / 828 * .22:.2f}s" '
                   f'd="M{x:.0f} {edge(x) - size:.1f}l{size * .5:.1f} {size:.1f}l{-size * .5:.1f} {size:.1f}l{-size * .5:.1f} {-size:.1f}Z" '
                   f'fill="{rng.choice((FROST, WHITE, YELLOW))}"/>')
    motes = "".join(
        f'<circle class="mote" style="animation-duration:{rng.uniform(6, 13):.1f}s;animation-delay:-{rng.uniform(0, 13):.1f}s" '
        f'cx="{rng.uniform(10, 818):.0f}" cy="{rng.uniform(190, 335):.0f}" r="{rng.uniform(.8, 2.2):.1f}" fill="{FROST}"/>' for _ in range(26))
    bolts = "".join(f'<path class="bolt z{i}" d="{bolt(rng, -10, 246, 838, 110, 24, 13)}"/>' for i in range(3))
    tiles = ""
    for i, language in enumerate(LANGUAGES):
        x = 32 + i * 106
        tiles += (f'<g class="tile" style="animation-delay:{.45 + i * .09:.2f}s"><path d="M{x + 13} 352H{x + 104}L{x + 91} 410H{x}Z" fill="{NAVY}"/>'
                  f'<path d="M{x + 13} 352H{x + 104}L{x + 103.100} 356H{x + 12.100}Z" fill="{FROST}"/>{language_logo(language, x + 32, 363, 40)}</g>')
    ticks = "".join(f'<path d="M0-{r}V-{r - 8}" transform="rotate({a})"/>' for r, n in ((128, 60),) for a in range(0, 360, 360 // n))
    half = (f'<use href="#n" x="14" y="13" fill="none" stroke="{FROST}" stroke-opacity=".45"/>'
            f'<use href="#n" x="7" y="7" fill="#24507a"/><use href="#n" fill="url(#steel)"/>'
            '<g clip-path="url(#letters)" mask="url(#low)"><rect y="120" width="828" height="110" fill="url(#hatch)"/></g>')
    return svg(828, 424, f"""<style>
.a,.b,.blade,.cut,.spark,.ghost,.tile{{animation:9s linear infinite}}
.a{{animation-name:a;transform:translate(-13px,2.1px)}}.b{{animation-name:b;transform:translate(13px,-2.1px)}}
.blade{{animation-name:blade}}.cut{{opacity:0;stroke-dasharray:900}}.c1{{animation-name:c1}}.c2{{animation-name:c2}}.c3{{animation-name:c3}}
.spark{{opacity:0;transform-box:fill-box;transform-origin:center;animation-name:spark;animation-timing-function:cubic-bezier(.1,.7,.3,1)}}
.ghost{{opacity:0}}.g1{{animation-name:g1}}.g2{{animation-name:g2}}
.tile{{animation-name:tile}}
.bolt{{fill:none;stroke:{WHITE};stroke-width:1.600;stroke-linejoin:bevel;opacity:0;animation:9s steps(1) infinite}}.z0{{animation-name:z0}}.z1{{animation-name:z1}}.z2{{animation-name:z2}}
.mote{{opacity:0;animation:mote 9s linear infinite}}
.ring{{animation:turn 60s linear infinite}}.ring2{{animation:turn 38s linear infinite reverse}}
.belt{{animation:belt 1.600s linear infinite}}
@keyframes a{{0%,8%{{transform:none;animation-timing-function:cubic-bezier(.1,.9,.2,1)}}11%{{transform:translate(-19px,3px)}}14%,95%{{transform:translate(-13px,2.1px);animation-timing-function:cubic-bezier(.7,0,.9,.4)}}97%,100%{{transform:none}}}}
@keyframes b{{0%,8%{{transform:none;animation-timing-function:cubic-bezier(.1,.9,.2,1)}}11%{{transform:translate(19px,-3px)}}14%,95%{{transform:translate(13px,-2.1px);animation-timing-function:cubic-bezier(.7,0,.9,.4)}}97%,100%{{transform:none}}}}
@keyframes blade{{0%,7%{{stroke-dashoffset:900;opacity:1;stroke-width:13}}8.200%{{stroke-dashoffset:0;opacity:1;stroke-width:13}}12%,94%{{stroke-dashoffset:0;opacity:1;stroke-width:3}}96%,100%{{stroke-dashoffset:0;opacity:0;stroke-width:0}}}}
@keyframes c1{{0%,3%{{stroke-dashoffset:900;opacity:1}}4%{{stroke-dashoffset:0;opacity:1}}6%,100%{{stroke-dashoffset:-900;opacity:0}}}}
@keyframes c2{{0%,4.200%{{stroke-dashoffset:-900;opacity:1}}5.200%{{stroke-dashoffset:0;opacity:1}}7.200%,100%{{stroke-dashoffset:900;opacity:0}}}}
@keyframes c3{{0%,5.400%{{stroke-dashoffset:900;opacity:1}}6.400%{{stroke-dashoffset:0;opacity:1}}8.400%,100%{{stroke-dashoffset:-900;opacity:0}}}}
@keyframes spark{{0%,7.300%{{opacity:0;transform:none}}7.600%{{opacity:1;transform:none}}16%{{opacity:.9}}21%,100%{{opacity:0;transform:translate(var(--x),var(--y)) scale(.35)}}}}
@keyframes g1{{0%,7.800%{{opacity:0;transform:none}}8.200%{{opacity:.75;transform:translate(-22px,0)}}10.500%{{opacity:.35;transform:translate(-9px,0)}}12%,100%{{opacity:0;transform:none}}}}
@keyframes g2{{0%,7.800%{{opacity:0;transform:none}}8.200%{{opacity:.75;transform:translate(22px,0)}}10.500%{{opacity:.35;transform:translate(9px,0)}}12%,100%{{opacity:0;transform:none}}}}
@keyframes tile{{0%,7%{{transform:none}}8.500%{{transform:translateY(-9px)}}11%,100%{{transform:none}}}}
@keyframes z0{{0%{{opacity:0}}8%{{opacity:1}}8.600%{{opacity:0}}9.800%{{opacity:.9}}10.300%{{opacity:0}}41%{{opacity:.8}}41.500%{{opacity:0}}}}
@keyframes z1{{0%{{opacity:0}}8.600%{{opacity:1}}9.200%{{opacity:0}}11%{{opacity:.7}}11.400%{{opacity:0}}42%{{opacity:.7}}42.500%{{opacity:0}}70%{{opacity:.7}}70.500%{{opacity:0}}}}
@keyframes z2{{0%{{opacity:0}}9.200%{{opacity:1}}9.800%{{opacity:0}}69.200%{{opacity:.8}}69.700%{{opacity:0}}}}
@keyframes mote{{0%{{opacity:0;transform:none}}20%{{opacity:.8}}100%{{opacity:0;transform:translate(26px,-150px)}}}}
@keyframes turn{{to{{transform:rotate(360deg)}}}}
@keyframes belt{{to{{transform:translateX(34px)}}}}
{STILL}
</style><defs>
<path id="n" transform="translate(36 222)" d="{LETTERS["name:" + NAME.upper()][1]}"/>
<clipPath id="letters"><use href="#n"/></clipPath>
{dots("dots", FROST)}{dots("fine", FROST, 6, 1)}
<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="1.300" height="5" fill="#2b6b99" opacity=".55"/></pattern>
<linearGradient id="hatchfade" x2="0" y2="1"><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="low"><rect y="120" width="828" height="110" fill="url(#hatchfade)"/></mask>
<linearGradient id="steel" gradientUnits="userSpaceOnUse" x1="0" y1="130" x2="0" y2="225"><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#b7cdea"/></linearGradient>
<linearGradient id="sky" x2="1" y2="1"><stop stop-color="#0a0e1b"/><stop offset=".55" stop-color="#121a33"/><stop offset="1" stop-color="#17305a"/></linearGradient>
<linearGradient id="fade" x1=".8" y1="0" x2=".25" y2="1"><stop offset=".15" stop-color="#fff"/><stop offset=".95" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="six"><rect width="828" height="424" fill="url(#fade)"/></mask>
<filter id="glow" x="-5%" y="-60%" width="110%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>
<clipPath id="plate"><path d="M22 0H828V398L802 424H0V22Z"/></clipPath>
<clipPath id="strip"><path d="M594 338H828V424H575Z"/></clipPath>
<clipPath id="up"><path d="M-60 -60H900V100L-60 253.600Z"/></clipPath><clipPath id="down"><path d="M-60 253.600L900 100V424H-60Z"/></clipPath></defs>
<g clip-path="url(#plate)"><rect width="828" height="424" fill="url(#sky)"/>
<path d="M520 0H640L540 340H420Z" fill="{FROST}" opacity=".035"/><path d="M670 0H700L600 340H570Z" fill="{FROST}" opacity=".06"/>
<path d="M0 90L190 0H0Z" fill="url(#fine)" opacity=".35"/>
<g mask="url(#six)" opacity=".5">{text("six", "06", 262, 318, "url(#dots)")}</g>
<g transform="translate(690 150)" fill="none" stroke="{FROST}"><g class="ring" opacity=".4">{ticks}<circle r="112" stroke-width="1.500" stroke-dasharray="150 40 20 40"/></g><circle class="ring2" r="146" stroke="{YELLOW}" stroke-width="3" stroke-dasharray="60 246" opacity=".75"/></g>
{motes}
<path d="M-10 245.600L838 109.900" stroke="{FROST}" stroke-width="16" opacity=".45" filter="url(#glow)"/>
<use class="ghost g1" href="#n" fill="{YELLOW}"/><use class="ghost g2" href="#n" fill="{FROST}"/>
<g class="a"><g clip-path="url(#up)">{half}</g></g><g class="b"><g clip-path="url(#down)">{half}</g></g>
<path class="blade" d="M-10 245.600L838 109.900" stroke="{FROST}" stroke-width="3" stroke-dasharray="900" fill="none"/>
<g stroke="{WHITE}" stroke-width="3"><path class="cut c1" d="M60 70L790 290"/><path class="cut c2" d="M180 320L620 40"/><path class="cut c3" d="M20 150L810 205"/></g>
{bolts}{sparks}
{text("intro", INTRO, 34, 300, WHITE)}
<rect y="338" width="828" height="86" fill="{YELLOW}"/><path d="M0 338H828V341H0Z" fill="{WHITE}" opacity=".7"/>
{tiles}
<g clip-path="url(#strip)"><g class="belt" fill="{NAVY}">{"".join(f'<path d="M{x} 338H{x + 17}L{x - 2} 424H{x - 19}Z"/>' for x in range(560, 870, 34))}</g></g></g>""")


def heading(words):
    w = round(width("heading", words)) + 44
    marks = "".join(f'<path d="M{w + 14 + i * 13} 6h7l-6 26h-7Z" fill="{YELLOW}" class="m" style="animation-delay:{i * .12:.2f}s"/>' for i in range(4))
    end = w + 74
    return svg(828, 38, f"""<style>.m{{animation:m 2.400s infinite}}.run{{animation:run 4.500s linear infinite}}
@keyframes m{{0%,40%,100%{{opacity:1}}20%{{opacity:.25}}}}@keyframes run{{from{{stroke-dashoffset:60}}to{{stroke-dashoffset:-{828 - end}}}}}{STILL}</style>
<path d="M8 0H{w}L{w - 8} 38H0Z" fill="{YELLOW}"/><path d="M3 24L0 38H{w - 8}L{w - 5} 24Z" fill="#f0b400"/>{text("heading", words, 21, 26, NAVY)}{marks}
<path d="M{end} 19H828" stroke="{LINE}" stroke-width="2"/><path class="run" d="M{end} 19H828" stroke="{FROST}" stroke-width="2" stroke-dasharray="60 2000"/>""")


def card(logo, name, line1, line2, language, accent):
    plate = "M0 0H408V104L388 124H0Z"
    return svg(408, 132, f"""<style>.run{{animation:run 5s linear infinite}}@keyframes run{{to{{stroke-dashoffset:-1052}}}}{STILL}</style>
<defs><clipPath id="p"><path d="{plate}"/></clipPath>{dots("d", accent, 7, 1.9)}
<linearGradient id="g" x2="1"><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="m"><rect width="408" height="124" fill="url(#g)"/></mask>
<linearGradient id="b" x2="1" y2="1"><stop stop-color="#1b2542"/><stop offset="1" stop-color="#0f1528"/></linearGradient></defs>
<g clip-path="url(#p)"><path d="{plate}" fill="url(#b)"/><g mask="url(#m)" opacity=".42"><rect width="408" height="124" fill="url(#d)"/></g>
<path d="M250 0H290L254 124H214Z" fill="{accent}" opacity=".07"/><path d="M0 0H92L72 124H0Z" fill="{accent}" opacity=".16"/><path d="M0 0H5V124H0Z" fill="{accent}"/>
<path d="M352 0H408V42H341Z" fill="{NAVY}"/><path d="M352 0L341 42H408" fill="none" stroke="{accent}" stroke-width="2"/></g>
<path d="M1 1H407V103.600L387.600 123H1Z" fill="none" stroke="{LINE}" stroke-width="1.500"/>
<path class="run" d="M1 1H407V103.600L387.600 123H1Z" fill="none" stroke="{accent}" stroke-width="2.500" stroke-dasharray="110 942"/>
{picture(Path("assets/logos") / logo, 16, 32, 60)}{language_logo(language, 362, 7, 28)}
{text("title", name, 98, 52, WHITE)}{text("line", line1, 99, 79, "#c3cce0")}{text("line", line2, 99, 99, "#c3cce0")}""")


def more():
    w = round(width("more", MORE)) + 84
    return svg(w, 40, f"""<style>.k{{animation:k 1.500s infinite}}.k2{{animation-delay:.18s}}@keyframes k{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}{STILL}</style>
<path d="M11 1H{w - 1}L{w - 11} 39H1Z" fill="{PANEL}" stroke="{YELLOW}" stroke-width="2"/>{text("more", MORE, 25, 25.5, WHITE)}
<g fill="none" stroke="{YELLOW}" stroke-width="3.500"><path class="k" d="M{w - 45} 13l7 7-7 7"/><path class="k k2" d="M{w - 34} 13l7 7-7 7"/></g>""")


if __name__ == "__main__":
    LETTERS = json.loads(Path("tools/lettering.json").read_text())
    Path("assets/banner.svg").write_text(banner())
    Path("assets/more.svg").write_text(more())
    for words in HEADINGS:
        Path(f"assets/{words.lower()}.svg").write_text(heading(words))
    for entry in CARDS:
        Path(f"assets/cards/{Path(entry[0]).stem}.svg").write_text(card(*entry))
