"""Draw a year of GitHub contributions being cut apart by a blade, square by square.

Usage: GITHUB_TOKEN=... python3 tools/slash.py USER OUTPUT_DIR
"""
import json
import math
import os
import random
import sys
import urllib.request
from pathlib import Path

CELL, BRICK, LEFT, TOP, HEIGHT = 15, 12, 18, 24, 150
SWEEP, HOLD, PART, GAP = .12, .16, .2, .42  # seconds: blade crossing, pause, halves sliding out of sight, next cut
WAIT, EMPTY_FOR, REST = 1, .2, .9  # seconds: before the first cut, empty board, after the flash that refills it
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
EMPTY, CUT, SHADES = "#161f38", "#ffd02b", ("#27527a", "#3f86b5", "#66bbe6", "#b4e6ff")


def fetch(user, token):
    query = """query($user:String!){user(login:$user){contributionsCollection{
      contributionCalendar{weeks{contributionDays{weekday contributionLevel}}}}}}"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"user": user}}).encode(),
        {"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        reply = json.load(response)
    if reply.get("errors") or not reply["data"]["user"]:
        raise SystemExit(f"GitHub returned no contributions: {reply}")
    calendar = reply["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return {(week, day["weekday"]): LEVELS.index(day["contributionLevel"])
            for week, days in enumerate(calendar["weeks"]) for day in days["contributionDays"]}


def centre(cell):
    return LEFT + cell[0] * CELL + BRICK / 2, TOP + cell[1] * CELL + BRICK / 2


def crossed(cells, x, y, angle):
    """The squares a line through (x, y) cuts well inside their edges, sorted along the line."""
    c, s = math.cos(angle), math.sin(angle)
    found = []
    for cell in cells:
        cx, cy = centre(cell)
        if abs((cx - x) * s - (cy - y) * c) < BRICK * .42:
            found.append(((cx - x) * c + (cy - y) * s, cell))
    return sorted(found)


def plan(targets):
    """Pick cuts until every square is cut: each takes the best of a few lines through what is left."""
    rng, left, cuts = random.Random(6), set(targets), []
    while left:
        best = None
        for _ in range(60):
            x, y = centre(rng.choice(sorted(left)))
            # Alternate the slope so the cuts cross each other.
            angle = rng.uniform(.06, .95) * (1 if len(cuts) % 2 else -1)
            hit = crossed(left, x, y, angle)
            if best is None or len(hit) > len(best[3]):
                best = (x, y, angle, hit)
        cuts.append(best)
        left -= {cell for _, cell in best[3]}
    return cuts


def halves(cell, x, y, angle):
    """Split a square along the line; returns the part above and the part below."""
    c, s = math.cos(angle), math.sin(angle)
    left, top = centre(cell)[0] - BRICK / 2, centre(cell)[1] - BRICK / 2
    corners = [(left, top), (left + BRICK, top), (left + BRICK, top + BRICK), (left, top + BRICK)]
    parts = []
    for sign in (1, -1):
        part = []
        for a, b in zip(corners, corners[1:] + corners[:1]):
            # A hair past the line, so an uncut square shows no seam.
            da, db = (sign * ((p[0] - x) * s - (p[1] - y) * c) + .3 for p in (a, b))
            if da >= 0:
                part.append(a)
            if (da < 0) != (db < 0):
                t = da / (da - db)
                part.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        parts.append(part)
    return parts


def draw(days):
    width = 2 * LEFT + (max(week for week, _ in days) + 1) * CELL - (CELL - BRICK)
    targets = {cell: level for cell, level in days.items() if level}
    cuts = plan(targets)
    flash = WAIT + max(0, len(cuts) - 1) * GAP + SWEEP + HOLD + PART + EMPTY_FOR
    total = flash + SWEEP + REST
    css, pieces, blades = [], [], []

    def percent(time):
        return f"{100 * time / total:.3f}%"

    for i, (x, y, angle, hit) in enumerate(cuts):
        start = WAIT + i * GAP
        nx, ny = math.sin(angle), -math.cos(angle)
        for name, sign in (("u", 1), ("d", -1)):
            gap = f"translate({sign * nx * 2.2:.1f}px,{sign * ny * 2.2:.1f}px)"
            before, after = ("fill:var(--c);", f"fill:{CUT};") if name == "d" else ("", "")
            away = f"translate({sign * math.cos(angle) * 11 + sign * nx * 4:.1f}px,{sign * math.sin(angle) * 11 + sign * ny * 4:.1f}px)"
            css.append(f"@keyframes {name}{i}{{0%,{percent(start)}{{{before}opacity:1;transform:none}}{percent(start + .03)}{{{after}opacity:1;transform:{gap}}}"
                       f"{percent(start + HOLD)}{{{after}opacity:1;transform:{gap};animation-timing-function:cubic-bezier(.5,0,.9,.5)}}"
                       f"{percent(start + HOLD + PART)}{{{after}opacity:0;transform:{away}}}"
                       f"{percent(start + HOLD + PART + .01)},{percent(total - .02)}{{{before}opacity:0;transform:none}}100%{{{before}opacity:1;transform:none}}}}"
                       f".{name}{i}{{animation-name:{name}{i}}}")
        first, last = hit[0][0] - 46, hit[-1][0] + 46
        length = last - first
        for along, cell in hit:
            delay = SWEEP * (along - first) / length
            for name, part in zip("ud", halves(cell, x, y, angle)):
                points = " ".join(f"{px:.1f},{py:.1f}" for px, py in part)
                pieces.append(f'<polygon class="p {name}{i}" style="--c:{SHADES[targets[cell] - 1]};'
                              f'animation-delay:{delay:.3f}s" points="{points}" fill="{SHADES[targets[cell] - 1]}"/>')
        css.append(f"@keyframes s{i}{{0%,{percent(start)}{{transform:scale(0,1);opacity:1}}{percent(start + SWEEP)}{{transform:scale(1,1);opacity:1}}"
                   f"{percent(start + SWEEP + .28)},100%{{transform:scale(1,0);opacity:1}}}}.s{i}{{animation-name:s{i}}}")
        ox, oy = x + first * math.cos(angle), y + first * math.sin(angle)
        thick = min(5, 2.5 + length / 160)
        blades.append(f'<g transform="translate({ox:.1f} {oy:.1f}) rotate({math.degrees(angle):.1f})"><g class="s s{i}">'
                      f'<path d="M0 0Q{length * .6:.0f} {-thick * 3.2:.1f} {length:.0f} 0Q{length * .6:.0f} {thick * 3.2:.1f} 0 0Z" fill="#8fd8ff" opacity=".35"/>'
                      f'<path d="M0 0Q{length * .65:.0f} {-thick:.1f} {length:.0f} 0Q{length * .65:.0f} {thick:.1f} 0 0Z" fill="#fff"/></g></g>')
    # Refill: one stroke across the board, and every square is back the moment it lands. These whole squares
    # stay up a little past the loop point, until the delayed halves have taken over.
    back = flash + SWEEP
    whole = [f'<rect class="w" style="--c:{SHADES[level - 1]}" x="{LEFT + week * CELL}" y="{TOP + day * CELL}" width="{BRICK}" height="{BRICK}" fill="{SHADES[level - 1]}"/>'
             for (week, day), level in sorted(targets.items())]
    css.append(f"@keyframes w{{0%,{percent(.2)}{{opacity:1;fill:var(--c)}}{percent(.21)},{percent(back)}{{opacity:0;fill:#fff}}"
               f"{percent(back + .01)},{percent(back + .05)}{{opacity:1;fill:#fff}}{percent(back + .22)},100%{{opacity:1;fill:var(--c)}}}}"
               f"@keyframes f{{0%,{percent(flash)}{{transform:scale(0,1)}}{percent(back)}{{transform:scale(1)}}{percent(back + .25)},100%{{transform:scale(1,0)}}}}"
               f"@keyframes g{{0%,{percent(flash)}{{opacity:0}}{percent(back)}{{opacity:.3}}{percent(back + .3)},100%{{opacity:0}}}}")
    empty = "".join(f"M{LEFT + week * CELL} {TOP + day * CELL}h{BRICK}v{BRICK}h-{BRICK}Z" for week, day in days)
    middle = TOP + 3.5 * CELL
    light = (f'<use href="#plate" class="g" fill="#8fd8ff"/><g transform="translate(-20 {middle + 26}) rotate({-math.degrees(math.atan(52 / width)):.2f})"><g class="f">'
             f'<path d="M0 0Q{width * .62:.0f} -34 {width + 40} 0Q{width * .62:.0f} 34 0 0Z" fill="#8fd8ff" opacity=".45"/>'
             f'<path d="M0 0Q{width * .62:.0f} -13 {width + 40} 0Q{width * .62:.0f} 13 0 0Z" fill="#fff"/></g></g>' if targets else "")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {HEIGHT}" width="{width}" height="{HEIGHT}"><style>
.p,.s,.w,.f,.g{{animation:{total:.2f}s linear infinite}}.w{{animation-name:w}}.f{{transform:scale(0);animation-name:f}}.g{{opacity:0;animation-name:g}}.p{{transform-box:fill-box;transform-origin:center}}.s{{transform:scale(0)}}{"".join(css)}
@media(prefers-reduced-motion:reduce){{.p,.s,.w,.f,.g{{animation:none}}}}</style>
<clipPath id="c"><path id="plate" d="M0 0H{width}V{HEIGHT - 20}L{width - 20} {HEIGHT}H0Z"/></clipPath>
<g clip-path="url(#c)"><use href="#plate" fill="#0d1222"/><path d="{empty}" fill="{EMPTY}"/>{"".join(pieces)}{"".join(whole)}{"".join(blades)}{light}</g></svg>
"""


if __name__ == "__main__":
    user, output = sys.argv[1], Path(sys.argv[2])
    contributions = fetch(user, os.environ["GITHUB_TOKEN"])
    output.mkdir(parents=True, exist_ok=True)
    (output / "slash.svg").write_text(draw(contributions))
