"""Draw a year of GitHub contributions as a self-playing game of breakout.

Usage: GITHUB_TOKEN=... python3 tools/breakout.py USER OUTPUT_DIR
"""
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

CELL, BRICK, PAD = 16, 12, 0
RADIUS, SPEED, STEP = 5, 330, 1 / 240
HEIGHT, PADDLE_Y, PADDLE = 200, 190, 72
# A full year of bricks clears well before this; it only guards against an endless game.
MAX_SECONDS, PAUSE = 600, 2
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
# empty day, four activity levels, ball and paddle
THEMES = {"": ("#eff2f5", "#cfe3d5", "#9cc5aa", "#5f9a76", "#2f6b4a", "#1f2328"),
          "-dark": ("#151b23", "#24402f", "#386348", "#558a69", "#86b597", "#f0f6fc")}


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


def corner(cell):
    return PAD + cell[0] * CELL, PAD + cell[1] * CELL


def play(bricks, width):
    """Return the ball's turning points, the paddle's positions and when each brick breaks."""
    left, hits = set(bricks), {}
    x, y, dx, dy, time = width / 2, PADDLE_Y - RADIUS, 0.0, -SPEED, 0.0
    ball, paddle = [], []

    def aim():
        # The nearest brick across keeps the paddle's movements short.
        target = min(left, key=lambda c: (abs(corner(c)[0] + BRICK / 2 - x), -c[1], c[0]))
        tx, ty = corner(target)
        angle = math.atan2(tx + BRICK / 2 - x, y - ty - BRICK / 2)
        angle = max(-1.1, min(1.1, angle))
        return SPEED * math.sin(angle), -SPEED * math.cos(angle)

    while left and time < MAX_SECONDS:
        if y >= PADDLE_Y - RADIUS and (dy > 0 or not ball):
            y = PADDLE_Y - RADIUS
            dx, dy = aim()
            ball.append((time, x, y))
            paddle.append((time, max(PADDLE / 2, min(width - PADDLE / 2, x))))
        time, x, y = time + STEP, x + dx * STEP, y + dy * STEP
        turned = False
        if (x < RADIUS and dx < 0) or (x > width - RADIUS and dx > 0):
            dx, turned = -dx, True
        if y < RADIUS and dy < 0:
            dy, turned = -dy, True
        near = range(int((x - PAD) // CELL) - 1, int((x - PAD) // CELL) + 2)
        for cell in sorted((week, day) for week in near for day in range(7) if (week, day) in left):
            bx, by = corner(cell)
            gap_x = x - max(bx, min(x, bx + BRICK))
            gap_y = y - max(by, min(y, by + BRICK))
            if gap_x ** 2 + gap_y ** 2 <= RADIUS ** 2:
                if abs(gap_x) > abs(gap_y):
                    dx = math.copysign(dx, gap_x)
                else:
                    dy = math.copysign(dy, gap_y or -dy)
                left.remove(cell)
                hits[cell], turned = time, True
                break
        if turned:
            ball.append((time, x, y))
    ball.append((time, x, y))
    return ball, paddle, hits, time


def frames(name, points, total):
    steps = "".join(f"{100 * t / total:.3f}%{{{style}}}" for t, style in points)
    return f"@keyframes {name}{{{steps}}}"


def draw(days, theme):
    empty, *shades, ink = theme
    width = 2 * PAD + (max(week for week, _ in days) + 1) * CELL - (CELL - BRICK)
    bricks = {cell: level for cell, level in days.items() if level}
    css, cells = [], []
    middle = f"translate({width / 2:.1f}px,{{}}px)"
    ball_rest, paddle_rest = middle.format(PADDLE_Y - RADIUS), middle.format(PADDLE_Y)
    if bricks:
        ball, paddle, hits, end = play(bricks, width)
        total = end + PAUSE
        css.append(frames("ball", [(t, f"transform:translate({x:.1f}px,{y:.1f}px)") for t, x, y in ball]
                          + [(end + .3, "opacity:0"), (total - .3, "opacity:0"),
                             (total, f"opacity:1;transform:{ball_rest}")], total))
        css.append(frames("paddle", [(t, f"transform:translate({x:.1f}px,{PADDLE_Y}px)") for t, x in paddle]
                          + [(total, f"transform:{paddle_rest}")], total))
        css.append(f".ball{{animation:ball {total:.2f}s linear infinite}}"
                   f".paddle{{animation:paddle {total:.2f}s linear infinite}}"
                   f".b{{animation:{total:.2f}s linear infinite}}")
    for cell in days:
        x, y = corner(cell)
        cells.append(f'<rect x="{x}" y="{y}" width="{BRICK}" height="{BRICK}" rx="2" fill="{empty}"/>')
    for i, (cell, level) in enumerate(bricks.items()):
        x, y = corner(cell)
        if cell in hits:
            css.append(frames(f"b{i}", [(0, "opacity:1"), (hits[cell], "opacity:1"), (hits[cell] + .12, "opacity:0"),
                                        (total - .8, "opacity:0"), (total, "opacity:1")], total)
                       + f"#b{i}{{animation-name:b{i}}}")
        cells.append(f'<rect id="b{i}" class="b" x="{x}" y="{y}" width="{BRICK}" height="{BRICK}" rx="2" '
                     f'fill="{shades[level - 1]}"/>')
    css.append("@media(prefers-reduced-motion:reduce){.ball,.paddle,.b{animation:none}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {HEIGHT}" width="{width}" height="{HEIGHT}">'
            f'<style>.ball{{transform:{ball_rest}}}.paddle{{transform:{paddle_rest}}}{"".join(css)}</style>'
            f'{"".join(cells)}<g fill="{ink}"><circle class="ball" r="{RADIUS}"/>'
            f'<rect class="paddle" x="{-PADDLE // 2}" width="{PADDLE}" height="6" rx="3"/></g></svg>\n')


if __name__ == "__main__":
    user, output = sys.argv[1], Path(sys.argv[2])
    contributions = fetch(user, os.environ["GITHUB_TOKEN"])
    output.mkdir(parents=True, exist_ok=True)
    for suffix, colours in THEMES.items():
        (output / f"breakout{suffix}.svg").write_text(draw(contributions, colours))
