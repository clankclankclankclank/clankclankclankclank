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
    ("react-juice.svg", "React Juice", ("Animated React components that", "take on your theme. Copy the", "code or install it."), "TypeScript"),
    ("persona-ui.svg", "Persona UI", ("86 loud, angular React", "components you copy into", "your own project."), "TypeScript"),
    ("supernotch.svg", "SuperNotch", ("Music, AI limits and your", "GitHub graph, tucked into", "the Mac notch."), "Swift"),
    ("stickymirror.png", "StickyMirror", ("Keeps iPhone Mirroring on top", "of your other Mac windows", "while you work."), "Swift"),
    ("gazefar.png", "GazeFar", ("A 20-second eye break every", "20 minutes, in about 1,000", "lines of Swift."), "Swift"),
    ("framegrep.svg", "framegrep", ("Search your own footage by", "what you see and what is said,", "fully offline."), "Python"),
]
# Empty margin around the artwork inside each file, as a share of its width, so every logo shows at 60 px.
MARGIN = {"stickymirror.png": 12 / 128, "persona-ui.svg": .03}
# framegrep has no window to show, so its picture is its own command line.
TERMINAL = [("$ framegrep search", "#a79cff"), ('"whiteboard diagram"', WHITE), ("[V-] standup @ 12:41", YELLOW), ("[VS] standup @ 31:07", YELLOW)]
STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def text(kind, words, x, y, fill):
    return f'<path transform="translate({x:.1f} {y:.1f})" fill="{fill}" d="{LETTERS[f"{kind}:{words}"][1]}"/>'


def width(kind, words):
    return LETTERS[f"{kind}:{words}"][0]


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'


def picture(path, x, y, size, extra=""):
    kind = {".svg": "svg+xml", ".jpg": "jpeg"}.get(path.suffix, "png")
    data = base64.b64encode(path.read_bytes()).decode()
    return f'<image {extra} x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/{kind};base64,{data}"/>'


def language_logo(language, x, y, size):
    return picture(Path("assets/languages") / f"{language.lower()}.svg", x, y, size)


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


def halftone(x0, y0, x1, y1, step, size):
    """Dots on a diagonal grid; `size(x, y)` gives 0..1. Drawn as round line caps, a few bytes each."""
    rows = {}
    for j in range(int((y1 - y0) / step * 2) + 1):
        for i in range(int((x1 - x0) / step) + 1):
            x, y = x0 + (i + j % 2 / 2) * step, y0 + j * step / 2
            across = round(max(0, min(1, size(x, y))) * step * .98 * 2) / 2
            if across >= 1:
                rows.setdefault(across, []).append(f"M{x:g} {y:g}h0")
    return "".join(f'<path stroke-width="{across}" d="{"".join(marks)}"/>' for across, marks in sorted(rows.items()))


def arc(rng, x1, y1, x2, y2, swing, thick):
    """A tapered lightning bolt with one branch, as a filled shape."""
    def jagged(ax, ay, bx, by, swing, depth):
        if not depth:
            return [(bx, by)]
        length = math.hypot(bx - ax, by - ay)
        push = rng.uniform(-swing, swing)
        mx, my = (ax + bx) / 2 - (by - ay) / length * push, (ay + by) / 2 + (bx - ax) / length * push
        return jagged(ax, ay, mx, my, swing * .55, depth - 1) + jagged(mx, my, bx, by, swing * .55, depth - 1)

    def ribbon(points, thick, tail):
        above, below = [], []
        for i, (x, y) in enumerate(points):
            t = i / (len(points) - 1)
            half = thick * (math.sin(math.pi * t) if tail else 1 - t) / 2
            above.append(f"{x:.1f} {y - half:.1f}")
            below.append(f"{x:.1f} {y + half:.1f}")
        return "M" + "L".join(above + below[::-1]) + "Z"

    main = [(x1, y1)] + jagged(x1, y1, x2, y2, swing, 5)
    bx, by = main[rng.randint(9, 20)]
    side = rng.choice((-1, 1))
    branch = [(bx, by)] + jagged(bx, by, bx + rng.uniform(30, 70), by + side * rng.uniform(22, 44), swing * .4, 3)
    return ribbon(main, thick, True) + ribbon(branch, thick * .7, False)


def bars(x, y, count, fill):
    return f'<g fill="{fill}">' + "".join(
        f'<path class="m" style="animation-delay:{i * .13:.2f}s" d="M{x + i * 14} {y}h7l-6 26h-7Z"/>' for i in range(count)) + "</g>"


def banner():
    # One picture, cut twice. The first stroke paints everything below it yellow as it passes,
    # the return stroke wipes that away again, so the last frame is the first one.
    height, left, base, fall = 208, 34, 104, .1
    wide = width("name", NAME.upper())
    lean = math.degrees(math.atan(fall))

    def edge(x):
        return base - 35 + fall * (x - left - wide / 2)

    rng = random.Random(11)
    screen = halftone(570, 0, 840, 212, 8, lambda x, y: .16 + .95 * ((x - 570) / 270 * .55 + (1 - y / 212) * .45) ** 1.5)
    tiles = ""
    for i, language in enumerate(LANGUAGES):
        x = left - 2 + i * 54
        tiles += f'<path d="M{x + 7} 155H{x + 52}L{x + 45} 190H{x}Z" fill="{NAVY}"/>{language_logo(language, x + 14, 160.5, 24)}'
    arcs = "".join(f'<path class="arc z{i}" d="{arc(rng, x1, edge(x1), x2, edge(x2), 30, 6)}"/>' for i, (x1, x2) in enumerate(((20, 400), (260, 800), (100, 560))))

    def scene(paper, dot, ink):
        return (f'{paper}<g clip-path="url(#six)" stroke="{dot}"><use href="#screen"/></g><use href="#n" fill="{ink}"/>'
                f'{text("intro", INTRO, left, 137, ink)}{bars(746, 164, 4, YELLOW if ink != NAVY else NAVY)}')

    def stroke(name):
        return f'<g class="{name}">{lens(920, 26, FROST, 'opacity=".5"')}{lens(920, 11, "#fff")}</g>'

    def sparks(count, name):
        return f'<g class="{name}">{spark_field(rng, count, lambda t: (t * 780 + 20, edge(t * 780 + 20)), lean)}</g>'

    cut = f'transform="translate(-40 {edge(-40):.1f}) rotate({lean:.2f})"'
    back = f'transform="translate(875 {edge(875):.1f}) rotate({lean + 180:.2f})"'
    return svg(828, height, f"""<style>
.wipe,.gold,.piece,.go,.come,.bloom,.arc,.spark{{animation:4s linear infinite}}
.wipe{{animation-name:wipe}}.gold{{animation-name:gold}}.piece{{animation-name:piece;transform:translate(-6px,5px)}}
.go,.come{{transform:scale(0)}}.go{{animation-name:go}}.come{{animation-name:come}}.bloom{{animation-name:bloom;opacity:.2}}
.spark{{opacity:0;animation-name:spark}}.two .spark{{animation-name:spark2}}
.arc{{opacity:0;animation-timing-function:steps(1)}}.z0{{animation-name:z0}}.z1{{animation-name:z1}}.z2{{animation-name:z2}}
.m{{animation:m 1s ease-in-out infinite}}
@keyframes go{{0%,8%{{transform:scale(0,1)}}11%{{transform:scale(1)}}17%,100%{{transform:scale(1,0)}}}}
@keyframes come{{0%,62%{{transform:scale(0,1)}}65%{{transform:scale(1)}}71%,100%{{transform:scale(1,0)}}}}
@keyframes wipe{{0%,8%{{transform:translateX(-960px)}}11%,62%{{transform:none}}65%,100%{{transform:translateX(-960px)}}}}
@keyframes gold{{0%,7.900%{{opacity:0}}8%,65%{{opacity:1}}65.100%,100%{{opacity:0}}}}
@keyframes piece{{0%,10%{{transform:none;animation-timing-function:cubic-bezier(.05,.9,.2,1)}}18%{{transform:translate(-5px,4px)}}57%{{transform:translate(-7px,6px);animation-timing-function:cubic-bezier(.7,0,1,.6)}}61.500%,100%{{transform:none}}}}
@keyframes bloom{{0%,8%{{opacity:0}}11%{{opacity:.9}}22%,60%{{opacity:.2}}65%{{opacity:.9}}74%,100%{{opacity:0}}}}
@keyframes spark{{0%,9.500%{{opacity:0;transform:none}}9.600%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.1,.8,.3,1)}}22%{{opacity:1}}25%,100%{{opacity:0;transform:translateX(var(--d)) scaleX(.2)}}}}
@keyframes spark2{{0%,63.500%{{opacity:0;transform:none}}63.600%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.1,.8,.3,1)}}75%{{opacity:1}}78%,100%{{opacity:0;transform:translateX(var(--d)) scaleX(.2)}}}}
@keyframes z0{{0%{{opacity:0}}11%{{opacity:1}}13%{{opacity:0}}17%{{opacity:1}}18.500%{{opacity:0}}48%{{opacity:1}}49.500%{{opacity:0}}}}
@keyframes z1{{0%{{opacity:0}}13%{{opacity:1}}15%{{opacity:0}}34%{{opacity:1}}35.500%{{opacity:0}}65%{{opacity:1}}67%{{opacity:0}}}}
@keyframes z2{{0%{{opacity:0}}15%{{opacity:1}}17%{{opacity:0}}35.500%{{opacity:1}}37%{{opacity:0}}67%{{opacity:1}}69%{{opacity:0}}}}
@keyframes m{{0%,60%,100%{{opacity:.22}}25%{{opacity:1}}}}
{STILL}
</style><defs>
<path id="n" transform="translate({left} {base})" d="{LETTERS["name:" + NAME.upper()][1]}"/>
<g id="screen" fill="none" stroke-linecap="round">{screen}</g>
<clipPath id="six"><path transform="translate({834 - width("six", "06"):.1f} 209)" d="{LETTERS["six:06"][1]}"/></clipPath>
<linearGradient id="sky" x2="1" y2=".6"><stop stop-color="#0b1020"/><stop offset=".5" stop-color="#101830"/><stop offset="1" stop-color="#15284d"/></linearGradient>
<linearGradient id="hot" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".3" stop-color="#d9f3ff"/><stop offset="1" stop-color="{FROST}"/></linearGradient>
<linearGradient id="soft" x2="0" y2="1"><stop stop-color="{FROST}" stop-opacity="0"/><stop offset=".5" stop-color="{FROST}" stop-opacity=".6"/><stop offset="1" stop-color="{FROST}" stop-opacity="0"/></linearGradient>
<clipPath id="plate"><path d="M0 0H828V{height - 20}L808 {height}H0Z"/></clipPath>
<clipPath id="wipe"><path class="wipe" d="M-60 -20H900L850 {height + 20}H-110Z"/></clipPath>
<clipPath id="below"><path d="M-100 {edge(-100):.1f}L940 {edge(940):.1f}V{height + 20}H-100Z"/></clipPath></defs>
<g clip-path="url(#plate)">{scene(f'<rect width="828" height="{height}" fill="url(#sky)"/>', "#3c7fb0", "#fff")}
<g {cut}><rect class="bloom" y="-26" width="920" height="46" fill="url(#soft)"/></g>
<g class="gold" clip-path="url(#wipe)"><g {cut}><rect y="-1" width="920" height="13" fill="url(#hot)"/></g>
<g class="piece"><g clip-path="url(#below)">{scene(f'<rect x="-100" width="1040" height="{height + 20}" fill="{YELLOW}"/>', "#e3a900", NAVY)}</g></g></g>
<g fill="#fff" stroke="{FROST}" stroke-width=".5">{arcs}</g>
<g {cut}>{stroke("go")}</g><g {back}>{stroke("come")}</g>
{sparks(20, "one")}{sparks(14, "two")}{tiles}</g>""")


def heading(words):
    w = round(width("heading", words)) + 44
    end = w + 78
    return svg(828, 38, f"""<style>.m{{animation:m 1.800s ease-in-out infinite}}.run{{animation:run 3.600s cubic-bezier(.5,0,.5,1) infinite}}
@keyframes m{{0%,60%,100%{{opacity:.22}}25%{{opacity:1}}}}@keyframes run{{from{{transform:translateX(-240px)}}to{{transform:translateX({828 - end}px)}}}}{STILL}</style>
<defs><clipPath id="c"><path d="M{end} 0H828V38H{end}Z"/></clipPath></defs>
<path d="M8 0H{w}L{w - 8} 38H0Z" fill="{YELLOW}"/>{text("heading", words, 21, 28.5, NAVY)}{bars(w + 14, 6, 4, YELLOW)}
<path d="M{end} 18.500H828V19.500H{end}Z" fill="{LINE}"/><g clip-path="url(#c)"><g class="run"><g transform="translate({end} 19)">{lens(240, 5, FROST, 'opacity=".5"')}{lens(240, 2.4, "#fff")}</g></g></g>""")


def project_logo(name, x, y, size):
    path = Path("assets/logos") / name
    full = size / (1 - 2 * MARGIN.get(name, 0))
    return picture(path, round(x + (size - full) / 2, 2), round(y + (size - full) / 2, 2), round(full, 2))


def card(logo, name, lines, language):
    shot = Path("assets/shots") / f"{Path(logo).stem}.jpg"
    if shot.exists():
        art = picture(shot, 238, 0, 170).replace('height="170"', 'height="141"')
    else:
        art = '<path d="M230 0H408V141H230Z" fill="#17133a"/>' + "".join(
            text("mono", words, 274 - i * 6.5, 56 + i * 21, fill) for i, (words, fill) in enumerate(TERMINAL))
    return svg(408, 149, f"""<defs><clipPath id="a"><path d="M274 0H408V121L388 141H240Z"/></clipPath></defs>
<path d="M0 0H268L234 141H0Z" fill="{PANEL}"/><g clip-path="url(#a)">{art}</g>
<path d="M370 0H408V36H361Z" fill="{NAVY}"/>{language_logo(language, 375, 6, 23)}
{project_logo(logo, 18, 17, 48)}{text("title", name, 80, 52, WHITE)}{"".join(text("line", line, 19, 90 + i * 19, "#b4bfd8") for i, line in enumerate(lines))}""")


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
