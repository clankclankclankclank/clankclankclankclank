"""Draw a year of GitHub contributions as a self-playing archery range.

A bow slides below the graph and shoots every week that has contributions.
Usage: GITHUB_TOKEN=... python3 tools/archery.py USER OUTPUT_DIR
"""
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

CELL, BRICK, LEFT, TOP = 15, 12, 18, 22
BOW_Y, HEIGHT, REACH = 206, 250, 26
MOVE, AIM, FLIGHT, REST = 900, .42, 1000, .3  # pixels a second, seconds, pixels a second, seconds
RETURN = 2.2  # seconds for the board to fill up again
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
EMPTY, SHADES = "#1a2440", ("#27527a", "#3f86b5", "#66bbe6", "#a5e2ff")
WHITE, FROST, YELLOW, LINE = "#eef1f6", "#8fd8ff", "#ffd02b", "#2a3a5c"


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


def middle(week):
    return LEFT + week * CELL + BRICK / 2


def plan(targets, start):
    """Return the shots as (week, leaves, arrives, releases, done), when each target is hit, and the end."""
    weeks = sorted({week for week, _ in targets})
    random.Random(6).shuffle(weeks)
    time, x, shots, hits = .6, start, [], {}
    for week in weeks:
        arrives = time + .12 + abs(middle(week) - x) / MOVE
        releases = arrives + AIM
        for day in (day for w, day in targets if w == week):
            hits[week, day] = releases + (BOW_Y - TOP - day * CELL - BRICK / 2) / FLIGHT
        done = releases + (BOW_Y + 40) / FLIGHT
        shots.append((week, time, arrives, releases, done))
        time, x = releases + REST, middle(week)
    return shots, hits, time + .5


def frames(name, points, total):
    """Keyframes from (seconds, style) pairs; a pair may not go back in time."""
    steps, last = "", -1.0
    for time, style in points:
        at = max(round(100 * time / total, 3), round(last + .001, 3))
        if at > 100:
            break
        steps += f"{at:.3f}%{{{style}}}"
        last = at
    return f"@keyframes {name}{{{steps}}}"


def draw(days):
    columns = max(week for week, _ in days) + 1
    width = 2 * LEFT + columns * CELL - (CELL - BRICK)
    targets = {cell: level for cell, level in days.items() if level}
    start = width / 2
    css, cells = [], []

    def at(x, y=0, rest=""):
        return f"transform:translate({x:.1f}px,{y}px){rest}"

    if targets:
        shots, hits, end = plan(targets, start)
        total = end + RETURN
        bow, pull, nock = [(0, at(start))], [(0, "transform:scaleY(0)")], [(0, at(0, 0) + ";opacity:1")]
        arrow, bolt, aim = [(0, "opacity:0")], [(0, "opacity:0")], [(0, "opacity:0")]
        bursts = {day: [(0, "opacity:0")] for day in range(7)}
        for week, leaves, arrives, releases, done in shots:
            x = middle(week)
            previous = bow[-1][1]
            bow += [(leaves, previous), (arrives, at(x)), (releases, at(x)), (releases + .04, at(x, 7)), (releases + .2, at(x))]
            pull += [(arrives - .05, "transform:scaleY(0)"), (releases - .06, "transform:scaleY(1)"),
                     (releases, "transform:scaleY(1)"), (releases + .03, "transform:scaleY(-.3)"), (releases + .1, "transform:scaleY(0)")]
            nock += [(arrives - .05, at(0) + ";opacity:1"), (releases - .06, at(0, REACH) + ";opacity:1"), (releases, at(0, REACH) + ";opacity:1"),
                     (releases + .01, at(0) + ";opacity:0"), (releases + .2, at(0) + ";opacity:0"), (releases + .26, at(0) + ";opacity:1")]
            arrow += [(releases - .01, at(x, BOW_Y) + ";opacity:0"), (releases, at(x, BOW_Y) + ";opacity:1"),
                      (done, at(x, -40) + ";opacity:1"), (done + .01, at(x, -40) + ";opacity:0")]
            bolt += [(releases + .04, at(x) + ";opacity:0"), (releases + .05, at(x) + ";opacity:1"), (releases + .11, at(x, 0, " scaleX(-1)") + ";opacity:.9"),
                     (releases + .17, at(x, 0, " scaleX(.5)") + ";opacity:.6"), (releases + .24, at(x, 0, " scaleX(.5)") + ";opacity:0")]
            aim += [(arrives - .1, at(x, 0, " scale(1.7,1.15)") + ";opacity:0"), (arrives + .14, at(x) + ";opacity:1"),
                    (releases, at(x) + ";opacity:1"), (releases + .12, at(x, 0, " scale(1.4,1.05)") + ";opacity:0")]
            for day in range(7):
                if (week, day) in hits:
                    hit, y = hits[week, day], TOP + day * CELL + BRICK / 2
                    bursts[day] += [(hit - .01, at(x, y, " scale(.2)") + ";opacity:0"), (hit, at(x, y, " scale(.3)") + ";opacity:1"),
                                    (hit + .2, at(x, y, " scale(1) rotate(40deg)") + ";opacity:0")]
        bow += [(end, bow[-1][1]), (end + .8, at(start))]
        loop = f"{total:.2f}s linear infinite"
        for name, points in (("bow", bow), ("pull", pull), ("nock", nock), ("arrow", arrow), ("bolt", bolt), ("aim", aim),
                             *((f"u{day}", points) for day, points in bursts.items())):
            css.append(frames(name, [*points, (total, points[-1][1])], total) + f".{name}{{animation:{name} {loop}}}")
        css.append(f".b{{animation:{loop}}}")
        for i, (cell, hit) in enumerate(hits.items()):
            back = end + .3 + 1.2 * cell[0] / columns
            colour = f"opacity:1;fill:{SHADES[targets[cell] - 1]};transform:none"
            css.append(frames(f"b{i}", [
                (0, colour), (hit, colour), (hit + .03, "opacity:1;fill:#fff;transform:scale(1.5)"),
                (hit + .22, "opacity:0;fill:#fff;transform:scale(.2) rotate(45deg)"), (back, "opacity:0;transform:scale(.2)"),
                (back + .12, f"opacity:1;fill:{YELLOW};transform:scale(1.25)"), (back + .4, colour), (total, colour)], total) + f"#b{i}{{animation-name:b{i}}}")
    for week, day in days:
        cells.append(f'<rect x="{LEFT + week * CELL}" y="{TOP + day * CELL}" width="{BRICK}" height="{BRICK}" fill="{EMPTY}"/>')
    for i, (week, day) in enumerate(hits if targets else ()):
        cells.append(f'<rect id="b{i}" class="b" x="{LEFT + week * CELL}" y="{TOP + day * CELL}" width="{BRICK}" height="{BRICK}" '
                     f'fill="{SHADES[targets[week, day] - 1]}"/>')
    css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}}")

    shaft = ('<path d="M0-34V30" stroke="#eef1f6" stroke-width="2.5"/><path d="M0-48L6-32L0-36L-6-32Z" fill="#ffd02b"/>'
             '<path d="M0 18L5 24V34L0 28L-5 34V24Z" fill="#8fd8ff"/>')
    floor = BOW_Y + 32
    ticks = "".join(f"M{x} {floor}v{6 if i % 5 else 10}" for i, x in enumerate(range(LEFT, width - LEFT + 1, 16)))
    frame_bottom = TOP + 7 * CELL
    zigzag = "M0 196L-7 172L5 160L-6 134L7 118L-5 92L6 74L-7 50L5 34L-3 12L0-10"
    burst = "M0-15V-5M0 15V5M-15 0H-5M15 0H5M-9-9L-4-4M9 9L4 4M9-9L4-4M-9 9L-4 4"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {HEIGHT}" width="{width}" height="{HEIGHT}">
<style>.b{{transform-box:fill-box;transform-origin:center}}.bow{{transform:translate({start:.1f}px,0)}}.pull{{transform:scaleY(0)}}.arrow,.bolt,.aim,.burst{{opacity:0}}.aim{{transform-origin:0 {TOP + 3.5 * CELL}px}}{"".join(css)}</style>
<defs><linearGradient id="sky" x2="1" y2="1"><stop stop-color="#0a0e1b"/><stop offset=".6" stop-color="#121a33"/><stop offset="1" stop-color="#17305a"/></linearGradient>
<linearGradient id="limb" x2="1"><stop stop-color="{YELLOW}"/><stop offset=".5" stop-color="#fff3bf"/><stop offset="1" stop-color="{YELLOW}"/></linearGradient>
<linearGradient id="trail" x2="0" y2="1"><stop stop-color="{FROST}"/><stop offset="1" stop-color="{FROST}" stop-opacity="0"/></linearGradient>
<pattern id="dots" width="8" height="8" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1.6" fill="{FROST}"/></pattern>
<linearGradient id="up" x2="0" y2="1"><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="low"><rect width="{width}" height="{HEIGHT}" fill="url(#up)"/></mask>
<clipPath id="plate"><path d="M18 0H{width}V{HEIGHT - 20}L{width - 20} {HEIGHT}H0V18Z"/></clipPath></defs>
<g clip-path="url(#plate)"><rect width="{width}" height="{HEIGHT}" fill="url(#sky)"/><rect width="{width}" height="{HEIGHT}" fill="url(#dots)" opacity=".28" mask="url(#low)"/>
{"".join(cells)}<path d="M{LEFT} {floor}H{width - LEFT}{ticks}" stroke="{LINE}" stroke-width="2" fill="none"/>
<g class="aim" fill="none" stroke="{YELLOW}" stroke-width="2"><path d="M-11 {TOP - 1}v-7h7M11 {TOP - 1}v-7h-7M-11 {frame_bottom - 2}v7h7M11 {frame_bottom - 2}v7h-7"/></g>
<g class="bolt" fill="none" stroke-linejoin="bevel"><path d="{zigzag}" stroke="{FROST}" stroke-width="9" opacity=".3"/><path d="{zigzag}" stroke="#fff" stroke-width="2.4"/></g>
<g class="arrow"><path d="M-4 0H4L2 110H-2Z" fill="url(#trail)"/>{shaft}</g>
{"".join(f'<path class="burst u{day}" d="{burst}" stroke="#fff" stroke-width="2.2"/>' for day in range(7))}
<g class="bow"><g transform="translate(0 {BOW_Y})"><g class="pull"><path d="M-44 14L0 {14 + REACH}L44 14" fill="none" stroke="{WHITE}" stroke-width="1.6"/></g><path d="M-44 14H44" stroke="{WHITE}" stroke-width="1" opacity=".35"/>
<g class="nock">{shaft}</g>
<path d="M-50 20L-44 12C-36-4-24-3-13-12L-9-19H9L13-12C24-3 36-4 44 12L50 20L40 14C32 5 20 6 10-5H-10C-20 6-32 5-40 14Z" fill="url(#limb)"/>
<path d="M-9-19H9L6-3H-6Z" fill="#24507a"/><path d="M-30 1l7-4 2 5-6 3ZM30 1l-7-4-2 5 6 3Z" fill="{FROST}"/></g></g></g></svg>
"""


if __name__ == "__main__":
    user, output = sys.argv[1], Path(sys.argv[2])
    contributions = fetch(user, os.environ["GITHUB_TOKEN"])
    output.mkdir(parents=True, exist_ok=True)
    (output / "archery.svg").write_text(draw(contributions))
