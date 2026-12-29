"""Rebuild the banner, headings and project cards in assets/.

Run from the repository root: python3 tools/cards.py
After changing any wording, run tools/lettering.py first.
Language logos: Devicon (MIT), github.com/devicons/devicon.
"""
import base64
import json
from pathlib import Path

NAVY, PANEL, LINE, WHITE, MUTED, FROST, YELLOW = "#0d1222", "#161d33", "#2a3a5c", "#eef1f6", "#a3adc6", "#8fd8ff", "#ffd02b"
NAME = "harumasa"
INTRO = ("Mostly Mac apps, video tools and web components.", "I also run several websites.")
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
{bars(746, 164, 4, YELLOW)}{tiles}</g>""")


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
    film = shot.with_stem(f"{shot.stem}-frames")
    style = ""
    if film.exists():
        # 144 frames in a 12 by 12 sheet, 8 seconds: across for each frame, down for each row.
        style = (f"<style>.x{{animation:x .66667s steps(12) infinite}}.y{{animation:y 8s steps(12) infinite}}"
                 f"@keyframes x{{to{{transform:translateX(-{170 * 12}px)}}}}@keyframes y{{to{{transform:translateY(-{141 * 12}px)}}}}{STILL}</style>")
        art = f'<g class="y"><g class="x">{picture(film, 238, 0, 170 * 12).replace(f'height="{170 * 12}"', f'height="{141 * 12}" preserveAspectRatio="none"')}</g></g>'
    elif shot.exists():
        art = picture(shot, 238, 0, 170).replace('height="170"', 'height="141"')
    else:
        art = '<path d="M230 0H408V141H230Z" fill="#17133a"/>' + "".join(
            text("mono", words, 274 - i * 6.5, 56 + i * 21, fill) for i, (words, fill) in enumerate(TERMINAL))
    return svg(408, 149, f"""{style}<defs><clipPath id="a"><path d="M274 0H408V121L388 141H240Z"/></clipPath></defs>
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
