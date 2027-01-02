"""Rebuild the banner, headings and project cards in assets/.

Run from the repository root: python3 tools/cards.py
After changing any wording, run tools/lettering.py first.
Language logos: Devicon (MIT), github.com/devicons/devicon.
"""
import base64
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

NAVY, PANEL, LINE, WHITE, MUTED, FROST, YELLOW = "#0d1222", "#161d33", "#2a3a5c", "#eef1f6", "#a3adc6", "#8fd8ff", "#ffd02b"
NAME = "harumasa"
INTRO = ("Mostly Mac apps, video tools and web components.", "Plus a few websites I design, build and run.")
# The pace at the turn of 2027, from Vercel Web Analytics over the eight sites that count visits:
# 9,990 per 30 days from the week to 1 January, 12,100 from its last three days. December itself had 8,456.
TRAFFIC = ("10K+", ("website visitors", "a month"))
MORE = "All repositories"
LANGUAGES = ["Swift", "Rust", "Python", "TypeScript", "JavaScript"]
HEADINGS = ["Projects", "Activity"]
# Two to a row, the best first.
CARDS = [
    ("fairy.png", "Fairy", ("Talk and she types it, or", "opens your apps. Voice", "dictation, fully offline."), "Rust"),
    ("react-juice.svg", "React Juice", ("Animated React components that", "take on your theme. Copy the", "code or install it."), "TypeScript"),
    ("persona-ui.svg", "Persona UI", ("86 loud, angular React", "components you copy into", "your own project."), "TypeScript"),
    ("supernotch.svg", "SuperNotch", ("Music, AI limits and your", "GitHub graph, tucked into", "the Mac notch."), "Swift"),
    ("stickymirror.png", "StickyMirror", ("Keeps iPhone Mirroring on top", "of your other Mac windows", "while you work."), "Swift"),
    ("framegrep.svg", "framegrep", ("Search your own footage by", "what you see and what is said,", "fully offline."), "Python"),
]
# Empty margin around the artwork inside each file, as a share of its width, so every logo shows at 60 px.
MARGIN = {"fairy.png": 12 / 128, "stickymirror.png": 12 / 128, "persona-ui.svg": .03}
# Recordings of the product: frames across, frames down, seconds.
FILMS = {"persona-ui": ("persona-ui-frames.png", 12, 6, 4.67)}
TERMINAL = ["$ framegrep search", '"whiteboard diagram"', "[V-] standup @ 12:41", "[VS] standup @ 31:07"]
SMALL = ["open Terminal", "open YouTube", "Terminal", "YouTube", "AI usage", "5 hours", "42%", "Week", "61%", "GitHub", "35", "42", "55", "68", "80", "82"]
PROFILE = ("This profile", ("Python builds every picture on this page", "as an animated SVG."), "See the code")
# Shown on the unfinished half of the profile card: lines from this file.
CODE = [
    ("def banner():", FROST),
    ("    height, left, step, bands = 208, 34, 8, 24", MUTED),
    ("    for j in range(54):", MUTED),
    ("        for i in range(33):", MUTED),
    ("            x, y = 572 + (i + j % 2 / 2) * step, j * step / 2", MUTED),
    ('            dot = f"M{x:g} {y:g}h0"', YELLOW),
    ("def heading(words):", FROST),
    ('    w = round(width("heading", words)) + 44', MUTED),
    ("def card(logo, name, lines, language):", FROST),
    ("    style, art = ART[Path(logo).stem]()", MUTED),
    ('if __name__ == "__main__":', FROST),
    ('    Path("assets/banner.svg").write_text(banner())', MUTED),
    ('    Path("assets/profile.svg").write_text(profile())', YELLOW),
    ("    for entry in CARDS:", MUTED),
]
STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def text(kind, words, x, y, fill):
    return f'<path transform="translate({x:.1f} {y:.1f})" fill="{fill}" d="{LETTERS[f"{kind}:{words}"][1]}"/>'


def width(kind, words):
    return LETTERS[f"{kind}:{words}"][0]


def svg(w, h, body):
    ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>')  # GitHub shows a broken image if this is not valid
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


def bars(x, y, count, fill):
    return f'<g fill="{fill}">' + "".join(
        f'<path class="m" style="animation-delay:{i * .13:.2f}s" d="M{x + i * 14} {y}h7l-6 26h-7Z"/>' for i in range(count)) + "</g>"


def banner():
    # The name stands still; everything that moves is on the right, in and behind the "06".
    height, left, step, bands = 208, 34, 8, 24
    base, wave = {}, {}
    for j in range(54):
        for i in range(33):
            x, y = 572 + (i + j % 2 / 2) * step, j * step / 2
            dot = f"M{x:g} {y:g}h0"
            grow = .16 + .95 * ((x - 572) / 270 * .55 + (1 - y / 212) * .45) ** 1.5
            base.setdefault(round(min(1, grow) * step * 2) / 2, []).append(dot)
            wave.setdefault(round((x * .9 - y * .45) / 200 * bands) % bands, []).append(dot)
    screen = "".join(f'<path stroke-width="{across}" d="{"".join(dots)}"/>' for across, dots in sorted(base.items()))
    light = "".join(f'<path class="w" style="animation-delay:{(band / bands - 1) * 2:.3f}s" d="{"".join(dots)}"/>' for band, dots in sorted(wave.items()))
    stripes = "".join(f"M{x} 0h16l-48 {height}h-16Z" for x in range(560, 920, 40))
    # A bad TV signal, once per loop: strips of the number jump sideways. (top, height, jump, second)
    torn = ((30, 20, -16, 2.6), (104, 26, 14, 2.6), (62, 14, 22, 2.7), (104, 26, -9, 2.7), (150, 18, -20, 2.7), (30, 20, 10, 2.8), (128, 12, 16, 2.8))
    clips = "".join(f'<clipPath id="t{i}"><path d="M560 {y}H828V{y + h}H560Z"/></clipPath>' for i, (y, h, _, _) in enumerate(torn))
    glitch = "".join(f'<g class="g" style="animation-delay:{second - 4:.1f}s" clip-path="url(#t{i})"><path d="M560 0H828V{height}H560Z" fill="#122142"/>'
                     f'<g transform="translate({jump})"><use href="#six" fill="{FROST}" opacity=".35" x="{-jump / 3:.1f}"/><g clip-path="url(#in)" stroke="{FROST}"><use href="#screen"/></g></g></g>'
                     for i, (_, _, jump, second) in enumerate(torn))
    tiles = ""
    for i, language in enumerate(LANGUAGES):
        x = left - 2 + i * 54
        tiles += f'<path d="M{x + 7} 155H{x + 52}L{x + 45} 190H{x}Z" fill="#1c2a4d"/>{language_logo(language, x + 14, 160.5, 24)}'
    return svg(828, height, f"""<style>
.s{{animation:s 1.600s linear infinite}}.w{{stroke-width:0;animation:w 2s ease-in-out infinite}}.g{{opacity:0;animation:g 4s steps(1) infinite}}.m{{animation:m 1s ease-in-out infinite}}
@keyframes s{{to{{transform:translateX(-40px)}}}}
@keyframes w{{0%,56%,100%{{stroke-width:0}}28%{{stroke-width:6.500px}}}}
@keyframes g{{0%{{opacity:1}}2.400%,100%{{opacity:0}}}}
@keyframes m{{0%,60%,100%{{opacity:.22}}25%{{opacity:1}}}}
{STILL}
</style><defs>
<g id="screen" fill="none" stroke-linecap="round">{screen}</g>
<path id="six" transform="translate({834 - width("six", "06"):.1f} 209)" d="{LETTERS["six:06"][1]}"/><clipPath id="in"><use href="#six"/></clipPath>{clips}
<linearGradient id="sky" x2="1" y2=".6"><stop stop-color="#0b1020"/><stop offset=".5" stop-color="#101830"/><stop offset="1" stop-color="#15284d"/></linearGradient>
<clipPath id="plate"><path d="M0 0H828V{height - 20}L808 {height}H0Z"/></clipPath>
<clipPath id="side"><path d="M592 0H828V{height}H544Z"/></clipPath></defs>
<g clip-path="url(#plate)"><path d="M0 0H828V{height}H0Z" fill="url(#sky)"/>
<g clip-path="url(#side)"><path class="s" d="{stripes}" fill="#1b2f57"/></g>
<g clip-path="url(#in)" fill="none" stroke-linecap="round"><g stroke="#3c7fb0"><use href="#screen"/></g><g stroke="{FROST}">{light}</g></g>
<g clip-path="url(#side)">{glitch}</g>{text("name", NAME.upper(), left, 88, "#fff")}{"".join(text("intro", line, left, 117 + i * 23, WHITE) for i, line in enumerate(INTRO))}
{bars(746, 164, 4, YELLOW)}{tiles}{text("title", TRAFFIC[0], 328, 184, "#fff")}{"".join(text("line", line, 340 + width("title", TRAFFIC[0]), 169 + i * 17, MUTED) for i, line in enumerate(TRAFFIC[1]))}</g>""")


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


def film(stem):
    """Play a sheet of frames: across for each frame, down for each row."""
    sheet, across, down, seconds = FILMS[stem]
    picked = picture(Path("assets/shots") / sheet, 238, 0, 170 * across).replace(
        f'height="{170 * across}"', f'height="{141 * down}" preserveAspectRatio="none"')
    return (f".x{{animation:x {seconds / down:.5f}s steps({across}) infinite}}.y{{animation:y {seconds}s steps({down}) infinite}}"
            f"@keyframes x{{to{{transform:translateX(-{170 * across}px)}}}}@keyframes y{{to{{transform:translateY(-{141 * down}px)}}}}",
            f'<g class="y"><g class="x">{picked}</g></g>')


def fairy():
    """Her eye listens, the words appear, the app opens."""
    eye = "".join(f'<path transform="rotate({a})" d="M-19 -96L4 -112L26 -92Z" fill="#1a2296"/>' for a in (45, 135, 225, 315))
    eye = (f'<g transform="translate(318 50) scale(.29)"><circle r="127" fill="#dfe6ff"/><circle r="124.500" fill="#2c42d8"/><circle r="98" fill="#1a2296"/>{eye}'
           '<circle r="86" fill="#3f47b4"/><circle r="82" fill="#e0dbe0"/><g class="iris"><circle r="58" fill="#8794d6"/><circle r="41" fill="#a8c4f5"/>'
           '<circle r="39" fill="#2a62c4"/><circle r="27" fill="#5d90e0"/><circle r="25.500" fill="#233d8f"/><circle cx="27" cy="39" r="20" fill="#e9ebf5"/></g></g>')
    halftone = "".join(f'<path stroke-width="{(x - 240) / 24:.1f}" d="{"".join(f"M{x + row % 2 * 5} {row * 5}h0" for row in range(30))}"/>' for x in range(250, 412, 10))
    inside = {
        "Terminal": '<path d="M275 109l7 6-7 6" fill="none" stroke="#8fe6ff" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"/><path class="blink" d="M288 120h11v2.500h-11Z" fill="#fff"/>',
        "YouTube": '<rect x="307" y="102" width="40" height="27" rx="7" fill="#e5262c"/><path d="M322 108.500l12 7-12 7Z" fill="#fff"/>',
    }
    turns = ""
    for turn, app in zip("ab", inside):
        words = f"open {app}"
        wave = "".join(f'<rect class="wave" style="animation-delay:-{i * .17:.2f}s" x="{272 + i * 5}" y="{110 - h}" width="2.600" height="{h * 2}" rx="1.300" fill="#8fe6ff"/>' for i, h in enumerate((4, 8, 6, 9, 5)))
        turns += (f'<g class="{turn}"><g class="say"><rect x="260" y="97" width="130" height="26" rx="13" fill="#0b0b0e"/>{wave}'
                  f'<svg x="302" y="97" width="84" height="26" viewBox="302 97 84 26">{text("small", words, 303, 114.5, WHITE)}<path class="type" d="M302 99h84v22h-84Z" fill="#0b0b0e"/></svg></g>'
                  f'<g class="win"><rect x="262" y="74" width="130" height="80" rx="7" fill="#191a22" stroke="#6b7fd6" stroke-width="1.500"/><path d="M262 93h130" stroke="#3b3f58"/>{text("small", app, 272, 88, WHITE)}{inside[app]}</g></g>')
    return ("""@keyframes say{0%{opacity:0;transform:translateY(8px)}3%,25%{opacity:1;transform:none}28%,100%{opacity:0;transform:none}}
@keyframes type{0%,6%{transform:none;animation-timing-function:steps(12)}18%,100%{transform:translateX(84px)}}
@keyframes win{0%,26%{transform:translateY(90px);animation-timing-function:cubic-bezier(.2,.9,.3,1)}32%,46%{transform:none;animation-timing-function:ease-in}50%,100%{transform:translateY(90px)}}
@keyframes iris{0%,8%{transform:none}14%,24%{transform:translate(-14px,-9px)}32%,46%{transform:translate(4px,20px)}54%,62%{transform:translate(13px,-6px)}70%,76%{transform:translate(-7px,2px)}82%,95%{transform:translate(4px,20px)}100%{transform:none}}
@keyframes wave{0%,100%{transform:scaleY(.3)}50%{transform:none}}@keyframes blink{50%{opacity:0}}
.say{opacity:0;animation:say 8s infinite}.type{transform:translateX(84px);animation:type 8s infinite}.win{animation:win 8s infinite}.b *{animation-delay:-4s}
.iris{animation:iris 8s ease-in-out infinite}.wave{transform-box:fill-box;transform-origin:center;animation:wave .8s ease-in-out infinite}.blink{animation:blink 1s steps(1) infinite}
@media(prefers-reduced-motion:reduce){.b{display:none}}""",
            f'<path d="M230 0H408V141H230Z" fill="#2747c4"/><g stroke="#1a3196" stroke-linecap="round">{halftone}</g>{eye}{turns}')


def react_juice():
    """Juice Bar, its bar chart in glasses: new numbers pour in and the theme turns light."""
    glasses, streams, colors, moves = "", "", "", ""
    for i, (x, top, low, before, after) in enumerate(((284, "#ffa62b", "#f0620f", 68, 35), (327, "#ff6b7d", "#d6284a", 42, 82), (370, "#bfe345", "#719f1a", 80, 55))):
        full, drop = f"translate(0 {66 * (1 - before / 100):.1f})", [f"translateY({66 * (1 - share / 100):.1f}px)" for share in (before, after)]
        wave = f"M{x - 60} 44" + "q5 -3 10 0t10 0" * 6 + f"V120H{x - 60}Z"
        fizz = "".join(f'<circle class="fizz" style="animation-delay:-{n * .9 + i * .4:.1f}s" cx="{x + dx}" cy="100" r="{r}" fill="#fff" opacity=".45"/>' for n, (dx, r) in enumerate(((-6, 1.6), (4, 1.1), (8, 1.9))))
        colors += f'<linearGradient id="j{i}" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{low}"/></linearGradient><clipPath id="c{i}"><path d="M{x - 15.5} 40H{x + 15.5}L{x + 12} 107q-.3 3-3.300 3H{x - 8.7}q-3 0-3.300-3Z"/></clipPath>'
        streams += (f'<path d="M{x - 17.5} 42H{x + 17.5}L{x + 13.7} 108q-.4 4-4.400 4H{x - 9.3}q-4 0-4.400-4Z" fill="#a9a3b4" opacity=".2"/>'
                    f'<path class="p{i}" transform="translate(0 -130)" d="M{x - 2} 0h4v110h-4Z" fill="{top}"/>')
        glasses += (f'<g clip-path="url(#c{i})"><g class="l{i}" transform="{full}"><path class="slosh" d="{wave}" fill="url(#j{i})"/>{fizz}</g></g>'
                    f'<path d="M{x - 17.5} 42L{x - 13.7} 108q.4 4 4.400 4H{x + 9.3}q4 0 4.400-4L{x + 17.5} 42" fill="none" stroke="#a9a3b4" stroke-width="1.800" stroke-linecap="round"/><path d="M{x - 11.5} 50l2 32" stroke="#fff" stroke-width="2.400" stroke-linecap="round" opacity=".5"/>')
        for name, share, fill, hide in (("dark", before, "#fff", ""), ("light", after, "#3b1526", ' opacity="0"')):
            words = str(share)
            glasses += f'<g class="{name}"{hide}>{text("small", words, x - width("small", words) / 2, 129, fill)}</g>'
        # Juice only pours into a glass that gets fuller, and the other glasses are drunk down.
        pour = 50 if after > before else 2
        moves += (f"@keyframes l{i}{{0%,4%{{transform:{drop[1]}}}17%,52%{{transform:{drop[0]}}}65%,100%{{transform:{drop[1]}}}}}.l{i}{{animation:l{i} 8s cubic-bezier(.4,0,.2,1) infinite}}"
                  f"@keyframes p{i}{{0%,{pour}%{{transform:translateY(-130px)}}{pour + 4}%,{pour + 11}%{{transform:none}}{pour + 15}%,100%{{transform:translateY(130px)}}}}.p{i}{{animation:p{i} 8s linear infinite}}")
    wedges = "".join(f'<path transform="rotate({a})" d="M0 -1.500L2.900 -6.800Q0 -8.300 -2.900 -6.800Z" fill="#ffb84d"/>' for a in range(0, 360, 60))
    return (moves + """@keyframes theme{0%{transform:none}4%,48%{transform:translateX(230px);animation-timing-function:cubic-bezier(.6,0,.2,1)}56%,98%{transform:none}100%{transform:none}}
@keyframes dark{0%,2%{opacity:0}3%,51%{opacity:1}52%,100%{opacity:0}}@keyframes light{0%,2%{opacity:1}3%,51%{opacity:0}52%,100%{opacity:1}}
@keyframes slosh{to{transform:translateX(20px)}}@keyframes fizz{0%{transform:none}100%{transform:translateY(-52px)}}
.theme{animation:theme 8s infinite}.dark{animation:dark 8s infinite}.light{animation:light 8s infinite}.slosh{animation:slosh 1.400s linear infinite}.fizz{animation:fizz 2.700s linear infinite}""",
            f'<defs>{colors}<clipPath id="bar"><path d="M230 0H408V110H230Z"/></clipPath></defs><path d="M230 0H408V141H230Z" fill="#2b1020"/>'
            f'<path class="theme" transform="translate(230 0)" d="M264 0H420V141H230Z" fill="#ffe6cd"/><g clip-path="url(#bar)">{streams}</g>'
            f'{glasses}<g transform="translate(302 41) rotate(14)"><circle r="10.500" fill="#f58a1f"/><circle r="9" fill="#fff1d6"/>{wedges}</g>')


def supernotch():
    """The notch drops open, turns through three pages and closes."""
    shade = ("#161b22", "#0e4429", "#006d32", "#26a641", "#39d353")
    levels = "0102310024310132004131200231430210243103214200132410230143201302443102413204320143203412304"
    weeks = "".join(f'<g class="week" style="animation-delay:{week * .07:.2f}s">' + "".join(
        f'<rect x="{559 + week * 9.4:.1f}" y="{45 + day * 9.4:.1f}" width="7.600" height="7.600" rx="1.600" fill="{shade[int(levels[week * 7 + day])]}"/>' for day in range(7)) + "</g>" for week in range(13))
    bars = "".join(f'{text("small", name, 416, y, MUTED)}{text("small", share, 535 - width("small", share), y, WHITE)}<rect x="416" y="{y + 7}" width="119" height="7" rx="3.500" fill="#2b2b2e"/>'
                   f'<rect class="fill" x="416" y="{y + 7}" width="{fill}" height="7" rx="3.500" fill="#6eefc6"/>' for name, share, y, fill in (("5 hours", "42%", 58, 50), ("Week", "61%", 91, 73)))
    pages = picture(Path("assets/shots/supernotch.jpg"), 260, 3, 134).replace('height="134"', 'height="116"')
    pages += text("small", "AI usage", 416, 33, WHITE) + bars + text("small", "GitHub", 559, 33, WHITE) + weeks
    return ("""@keyframes drop{0%,2%{transform:translateY(-114px);animation-timing-function:cubic-bezier(.2,1,.3,1)}8%,93%{transform:none;animation-timing-function:cubic-bezier(.5,0,.8,.4)}98%,100%{transform:translateY(-114px)}}
@keyframes turn{0%,32%{transform:none}37%,61%{transform:translateX(-144px)}66%,100%{transform:translateX(-288px)}}
@keyframes fill{0%,36%{transform:scaleX(0)}46%,100%{transform:none}}@keyframes week{0%,65%{opacity:0}67%,100%{opacity:1}}
.drop{animation:drop 10s infinite}.turn{animation:turn 10s cubic-bezier(.6,0,.2,1) infinite}.fill{transform-box:fill-box;animation:fill 10s cubic-bezier(.2,.8,.3,1) infinite}.week{animation:week 10s infinite}""",
            '<defs><linearGradient id="dusk" x2="1" y2=".5"><stop stop-color="#fb9a5b"/><stop offset=".45" stop-color="#e8683f"/><stop offset="1" stop-color="#7a1f3d"/></linearGradient>'
            '<clipPath id="notch"><path d="M255 -20H399V112a14 14 0 0 1-14 14H269a14 14 0 0 1-14-14Z"/></clipPath></defs>'
            f'<path d="M230 0H408V141H230Z" fill="url(#dusk)"/><g class="drop"><g clip-path="url(#notch)"><path d="M255 -20H399V126H255Z"/><g class="turn">{pages}</g></g></g>')


def stickymirror():
    """Two windows take turns in front, the phone never goes under."""
    def window(x, y, w, h, bar, page, ink, front):
        lights = "".join(f'<circle cx="{x + 9 + i * 7}" cy="{y + 7.5}" r="2.300" fill="{fill if front else "#8b90a0"}"/>' for i, fill in enumerate(("#ff6159", "#ffbd2e", "#28c941")))
        lines = "".join(f'<rect x="{x + 10}" y="{y + 24 + i * 9}" width="{(w - 24) * share:.0f}" height="4" rx="2" fill="{ink}" opacity="{1 if i == 0 else .35}"/>' for i, share in enumerate((.5, .95, .85, .9, .6)))
        return (f'<rect x="{x + 2}" y="{y + 4}" width="{w}" height="{h}" rx="7" fill="#0d2c86" opacity="{.55 if front else .2}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{page}"/>'
                f'<path d="M{x} {y + 15}V{y + 7}a7 7 0 0 1 7-7H{x + w - 7}a7 7 0 0 1 7 7V{y + 15}Z" fill="{bar}"/>{lights}{lines}')
    light = (230, 22, 128, 84, "#dfe3ea", "#f8f8f5", "#3c4454")
    dark = (290, 50, 110, 78, "#30343f", "#1d2029", "#9fd0ff")
    icons = "".join(f'<rect x="{317.5 + i % 3 * 12.5}" y="{33 + i // 3 * 12.5}" width="9" height="9" rx="2.600" fill="{fill}"/>' for i, fill in enumerate(
        ("#ff8a65", "#ffc53d", "#6fc992", "#6fc992", "#7aa7f5", "#ea74ab", "#ea74ab", "#fff", "#ff8a65", "#ff8a65", "#ffc53d", "#6fc992")))
    dock = "".join(f'<rect x="{317.5 + i * 12.5}" y="107" width="9" height="9" rx="2.600" fill="{fill}"/>' for i, fill in enumerate(("#7aa7f5", "#ea74ab", "#fff")))
    phone = (f'<rect x="313" y="21" width="47" height="104" rx="10" fill="#0d2c86" opacity=".5"/><rect x="311" y="17" width="47" height="104" rx="10" fill="#14161c"/><rect x="313.500" y="19.500" width="42" height="99" rx="8" fill="#3c6394"/>'
             f'<rect x="327" y="22.500" width="15" height="4.500" rx="2.250" fill="#14161c"/><rect x="315.500" y="105" width="38" height="13" rx="5" fill="#fff" opacity=".3"/>{icons}{dock}')
    return ("""@keyframes front{0%,16%{opacity:0}16.100%,61%{opacity:1}61.100%,100%{opacity:0}}
@keyframes go{0%,3%{transform:translate(382px,100px)}13%{transform:translate(284px,76px)}15%{transform:translate(284px,76px) scale(.8)}17%,48%{transform:translate(284px,76px)}58%{transform:translate(382px,100px)}60%{transform:translate(382px,100px) scale(.8)}62%,100%{transform:translate(382px,100px)}}
.front{animation:front 6s infinite}.go{transform:translate(284px,76px);animation:go 6s ease-in-out infinite}""",
            f'<path d="M230 0H408V141H230Z" fill="#2563eb"/>{window(*light, False)}{window(*dark, True)}<g class="front">{window(*dark, False)}{window(*light, True)}</g>{phone}'
            '<g class="go"><path d="M0 0V15.500L3.800 12.200L6.300 17.800L8.900 16.600L6.400 11.200H11.200Z" fill="#111" stroke="#fff" stroke-width="1.200"/></g>')


def framegrep():
    """A search is typed, the footage is scanned, two moments light up."""
    back, hits = "#17133a", {1: "V", 4: "VS"}
    def line(words, y, fill, kind):
        x = 280 - y * .241
        w = width("mono", words)
        cover = "" if kind == "hit" else f'<g class="{kind}"><path d="M{x:.1f} {y - 11}h{w + 4:.0f}v15h-{w + 4:.0f}Z" fill="{back}"/><path class="caret" d="M{x + 1:.1f} {y - 9}h5v11h-5Z" fill="{WHITE}"/></g>'
        return text("mono", words, x, y, fill) + cover
    strip = ""
    for i in range(6):
        x = 262 + i * 24
        scene = ('<path d="M4 3h14v8h-14Z" fill="#f4f4f6"/><path d="M6 5h3v2h-3ZM13 7h3v2h-3ZM9 6h2.500v2.500h1.500" fill="none" stroke="#4b57d6" stroke-width=".8"/><circle cx="18" cy="10" r="2" fill="#e0a98a"/><path d="M15 16a3 3.500 0 0 1 6 0Z" fill="#d9574a"/>' if i in hits else
                 '<path d="M0 11h22v5h-22Z" fill="#6b5a4a"/>' + "".join(f'<circle cx="{5 + n * 6}" cy="{6 + (n + i) % 2}" r="2" fill="#e0a98a"/><path d="M{2 + n * 6} 12a3 3.500 0 0 1 6 0Z" fill="{("#4a8fd9", "#58b98a", "#c77bd1")[(n + i) % 3]}"/>' for n in range(3)))
        strip += f'<svg x="{x}" y="70" width="22" height="16" viewBox="0 0 22 16"><path d="M0 0h22v16h-22Z" fill="#3a3f63"/>{scene}</svg>'
        if i in hits:
            strip += f'<path class="hit {hits[i]}" d="M{x} 70h22v16h-22Z" fill="none" stroke="{YELLOW}" stroke-width="2"/>'
    return ("""@keyframes one{0%,4%{transform:none;animation-timing-function:steps(18)}18%,100%{transform:translateX(150px)}}
@keyframes two{0%,19%{transform:none;animation-timing-function:steps(20)}35%,100%{transform:translateX(150px)}}
@keyframes caret{0%,18%{opacity:0}18.100%,100%{opacity:1}}
@keyframes scan{0%,37%{transform:none;opacity:0}38%{transform:none;opacity:1}62%{transform:translateX(146px);opacity:1}63%,100%{transform:translateX(146px);opacity:0}}
@keyframes V{0%,42%{opacity:0}42.100%,97%{opacity:1}98%,100%{opacity:0}}@keyframes VS{0%,54%{opacity:0}54.100%,97%{opacity:1}98%,100%{opacity:0}}
.one{transform:translateX(150px);animation:one 8s infinite}.two{transform:translateX(150px);animation:two 8s infinite}.two .caret{animation:caret 8s infinite}.scan{opacity:0;animation:scan 8s linear infinite}.V{animation:V 8s infinite}.VS{animation:VS 8s infinite}""",
            f'<path d="M230 0H408V141H230Z" fill="{back}"/>{line(TERMINAL[0], 44, "#a79cff", "one")}{line(TERMINAL[1], 61, WHITE, "two")}{strip}'
            f'<path class="scan" d="M261 67h2v22h-2Z" fill="#fff"/><g class="V">{line(TERMINAL[2], 106, YELLOW, "hit")}</g><g class="VS">{line(TERMINAL[3], 124, YELLOW, "hit")}</g>')


ART = {"fairy": fairy, "react-juice": react_juice, "persona-ui": lambda: film("persona-ui"),
       "supernotch": supernotch, "stickymirror": stickymirror, "framegrep": framegrep}


def plate(logo, name, lines, language, art):
    return f"""<defs><clipPath id="a"><path d="M274 0H408V121L388 141H240Z"/></clipPath></defs>
<path d="M0 0H268L234 141H0Z" fill="{PANEL}"/><g clip-path="url(#a)">{art}</g>
<path d="M370 0H408V36H361Z" fill="{NAVY}"/>{language_logo(language, 375, 6, 23)}
{project_logo(logo, 18, 17, 48)}{text("title", name, 80, 52, WHITE)}{"".join(text("line", line, 19, 90 + i * 19, "#b4bfd8") for i, line in enumerate(lines))}"""


def card(logo, name, lines, language):
    style, art = ART[Path(logo).stem]()
    return svg(408, 149, f"<style>{style}{STILL}</style>{plate(logo, name, lines, language, art)}")


def inner(drawing):
    """A finished drawing without its frame and its motion, to place inside another."""
    return re.sub(r"<style>.*?</style>", "", re.sub(r"^<svg[^>]*>|</svg>\n$", "", drawing), flags=re.S)


def profile():
    """This page, half still code and half drawn, with a blade passing between the two."""
    height, (name, lines, button) = 224, PROFILE
    page = f'<path d="M400 0H828V{height}H400Z" fill="#0d1117"/><g transform="translate(483 14) scale(.405)"><g>{inner(banner())}</g><g transform="translate(0 222)">{inner(heading("Projects"))}</g>'
    for i, (logo, *words) in enumerate(CARDS[:4]):
        stem = Path(logo).stem
        still = Path("assets/shots") / f"{stem}.jpg"
        art = picture(still, 238, 0, 170).replace('height="170"', 'height="141"') if stem in FILMS else ART[stem]()[1]
        page += f'<g transform="translate({i % 2 * 420} {274 + i // 2 * 155})">{plate(logo, *words, art)}</g>'
    page += "</g>"
    code = f'<path d="M400 0H828V{height}H400Z" fill="#0a0f1d"/>' + "".join(
        text("code", words.strip(), 486 + (len(words) - len(words.lstrip())) * 5.1, 21 + i * 15, fill) for i, (words, fill) in enumerate(CODE))
    w = round(width("more", button)) + 88
    return svg(828, height, f"""<style>
@keyframes cut{{0%,6%{{transform:translateX(486px)}}40%,62%{{transform:translateX(892px)}}96%,100%{{transform:translateX(486px)}}}}
@keyframes back{{0%,6%{{transform:translateX(-486px)}}40%,62%{{transform:translateX(-892px)}}96%,100%{{transform:translateX(-486px)}}}}
@keyframes m{{0%,60%,100%{{opacity:.22}}25%{{opacity:1}}}}
.cut{{transform:translateX(690px);animation:cut 9s cubic-bezier(.6,0,.3,1) infinite}}.back{{transform:translateX(-690px);animation:back 9s cubic-bezier(.6,0,.3,1) infinite}}.go{{animation:m 1.800s ease-in-out infinite}}
.g,.say,.scan{{opacity:0}}.w{{stroke-width:0}}.b{{display:none}}.cut .type{{transform:translateX(84px)}}{STILL}</style>
<defs><clipPath id="whole"><path d="M0 0H828V{height - 20}L808 {height}H0Z"/></clipPath><clipPath id="right"><path d="M474 0H828V{height}H420Z"/></clipPath>
<clipPath id="drawn"><path d="M-500 0H0L-54 {height}H-500Z"/></clipPath></defs>
<g clip-path="url(#whole)"><path d="M0 0H468L414 {height}H0Z" fill="{PANEL}"/>
<g clip-path="url(#right)">{code}<g class="cut"><g clip-path="url(#drawn)"><g class="back">{page}</g></g><path d="M-1.500 0H3L-51 {height}H-55.500Z" fill="{YELLOW}"/></g></g></g>
{text("big", name, 34, 84, "#fff")}{"".join(text("intro", line, 34, 117 + i * 23, WHITE) for i, line in enumerate(lines))}
<path d="M45 161H{w + 33}L{w + 23} 199H35Z" fill="{NAVY}" stroke="{YELLOW}" stroke-width="2"/>{text("more", button, 59, 187, WHITE)}
<g fill="none" stroke="{YELLOW}" stroke-width="3.500">{"".join(f'<path class="go" style="animation-delay:{i * .13:.2f}s" d="M{w - 18 + i * 11} 173l7 7-7 7"/>' for i in range(3))}</g>""")


def more():
    w = round(width("more", MORE)) + 88
    return svg(w, 40, f"""<style>.m{{animation:m 1.800s ease-in-out infinite}}@keyframes m{{0%,60%,100%{{opacity:.22}}25%{{opacity:1}}}}{STILL}</style>
<path d="M11 1H{w - 1}L{w - 11} 39H1Z" fill="{PANEL}" stroke="{YELLOW}" stroke-width="2"/>{text("more", MORE, 25, 27, WHITE)}
<g fill="none" stroke="{YELLOW}" stroke-width="3.500">{"".join(f'<path class="m" style="animation-delay:{i * .13:.2f}s" d="M{w - 52 + i * 11} 13l7 7-7 7"/>' for i in range(3))}</g>""")


if __name__ == "__main__":
    LETTERS = json.loads(Path("tools/lettering.json").read_text())
    Path("assets/banner.svg").write_text(banner())
    Path("assets/more.svg").write_text(more())
    Path("assets/profile.svg").write_text(profile())
    for words in HEADINGS:
        Path(f"assets/{words.lower()}.svg").write_text(heading(words))
    for entry in CARDS:
        Path(f"assets/cards/{Path(entry[0]).stem}.svg").write_text(card(*entry))
