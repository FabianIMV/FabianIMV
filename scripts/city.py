#!/usr/bin/env python3
"""Draws the profile's night city: one building per repo, one lit window per star.

The scene is a single 960x620 drawing cut into tiles, so the README can place
them edge to edge and give every building its own link:

    sky.svg                      name, blimp, grid status
    <repo>.svg (x8)              the buildings
    street.svg                   the road

Usage:
    python3 scripts/city.py            fetch star counts from GitHub, then draw
    python3 scripts/city.py --offline  redraw from assets/city/stars.json

Standard library only. GITHUB_TOKEN is optional and only raises the rate limit.
"""
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

OWNER = "FabianIMV"
OUT = Path(__file__).resolve().parent.parent / "assets" / "city"
STATE = OUT / "stars.json"

W, SKY, GROUND, CURB, H = 960, 225, 497, 550, 620
TILE = 120
FLOOR = 15        # height of one floor
MAX_FLOORS = 15   # taller than this and the roof would leave the tile

# repo, label, windows per floor, floors, roof, neon colour
BUILDINGS = [
    ("open-realms", "OPEN REALMS", 6, 9, "castle", "#FB923C"),
    ("madeleine", "MADELEINE", 5, 7, "dome", "#F0ABFC"),
    ("voice-coach-mcp", "VOICE COACH", 4, 12, "antenna", "#5EEAD4"),
    ("promptrim", "PROMPTRIM", 5, 13, "spire", "#A78BFA"),
    ("exam-arena", "EXAM ARENA", 6, 8, "steps", "#60A5FA"),
    ("claude-usage-extension", "CLAUDE USAGE", 4, 11, "gauge", "#FDA47E"),
    ("automated-ytmusic-playlist-creator", "SETLIST > YTM", 6, 7, "note", "#F87171"),
    ("gemini-models-health-checker", "GEMINI HEALTH", 5, 10, "pulse", "#4ADE80"),
]

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
WARM = ["#FFD98A", "#FFC85C", "#FFE7B3", "#FFB94A", "#FFDF9E"]

CSS = f"""
.m{{font-family:{MONO}}}.s{{font-family:{SANS}}}
@keyframes tw{{50%{{opacity:.25}}}}
@keyframes want{{0%,100%{{opacity:1}}50%{{opacity:.15}}}}
@keyframes flick{{0%,18%,22%,52%,56%,100%{{opacity:1}}20%,54%{{opacity:.15}}}}
@keyframes bob{{50%{{transform:translateY(7px)}}}}
@keyframes shoot{{0%,86%{{transform:translate(0,0);opacity:0}}88%{{opacity:1}}94%,100%{{transform:translate(-230px,92px);opacity:0}}}}
@keyframes east{{to{{transform:translateX(1160px)}}}}
@keyframes west{{to{{transform:translateX(-1160px)}}}}
.tw{{animation:tw 4s ease-in-out infinite}}.want{{animation:want 1.6s ease-in-out infinite}}
.flick{{animation:flick 5s linear infinite}}.bob{{animation:bob 7s ease-in-out infinite}}
.shoot{{animation:shoot 11s ease-in infinite}}
.east{{animation:east linear infinite}}.west{{animation:west linear infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.shoot{{opacity:0}}}}
""".strip()


def fetch(previous):
    """Star count per repo. A failed request keeps the last known value, so an
    API hiccup can never black out a building."""
    stars = {}
    for repo, *_ in BUILDINGS:
        req = urllib.request.Request(
            f"https://api.github.com/repos/{OWNER}/{repo}",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-city"},
        )
        if os.environ.get("GITHUB_TOKEN"):
            req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
        try:
            with urllib.request.urlopen(req, timeout=20) as res:
                stars[repo] = int(json.load(res)["stargazers_count"])
        except Exception as err:  # noqa: BLE001 - any failure means "keep the old value"
            print(f"::warning::{repo}: {err}; keeping last known value")
            stars[repo] = previous.get(repo, 0)
    return stars


def backdrop(top):
    """Sky, stars, Andes and the far skyline, in scene coordinates. Only the
    sky tile (top == 0) needs the stars."""
    rnd = random.Random(56)
    out = [
        '<defs><linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="500">'
        '<stop offset="0" stop-color="#070A18"/><stop offset=".45" stop-color="#171440"/>'
        '<stop offset=".78" stop-color="#3B1D5E"/><stop offset="1" stop-color="#7A2E63"/></linearGradient>'
        '<linearGradient id="rock" gradientUnits="userSpaceOnUse" x1="0" y1="200" x2="0" y2="430">'
        '<stop offset="0" stop-color="#3A3468"/><stop offset="1" stop-color="#241C49"/></linearGradient></defs>',
        f'<rect x="-5" y="-5" width="{W + 10}" height="{H + 10}" fill="url(#sky)"/>',
    ]
    for i in range(90 if top == 0 else 0):
        x, y, r = rnd.uniform(0, W), rnd.uniform(6, 215), rnd.choice([.6, .8, 1, 1.4])
        if x < 445 and 30 < y < 182:  # keep the text clean
            continue
        tw = f' class="tw" style="animation-delay:-{rnd.uniform(0, 4):.1f}s"' if i % 3 == 0 else ""
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity=".75"{tw}/>')
    rnd = random.Random(7)  # the skyline must match across tiles
    peaks = [(-20, 330), (60, 268), (120, 300), (205, 226), (290, 296), (370, 248), (450, 302),
             (545, 214), (640, 292), (720, 240), (800, 298), (880, 232), (980, 318)]
    ridge = " ".join(f"{x},{y}" for x, y in peaks)
    out.append(f'<polygon points="-20,520 {ridge} 980,520" fill="url(#rock)"/>')
    for (x0, y0), (x, y), (x1, y1) in zip(peaks, peaks[1:], peaks[2:]):
        if y < y0 and y < y1:
            d = 24
            lx, rx = x + (x0 - x) * d / (y0 - y), x + (x1 - x) * d / (y1 - y)
            out.append(f'<polygon points="{x},{y} {rx:.0f},{y + d} {x + 7},{y + d - 9} {x - 1},{y + d + 3} '
                       f'{x - 8},{y + d - 8} {lx:.0f},{y + d}" fill="#C9C6EA" opacity=".8"/>')
    x = -5
    while x < W:
        w, h = rnd.randint(18, 42), rnd.randint(50, 135)
        out.append(f'<rect x="{x}" y="{GROUND - h}" width="{w}" height="{h}" fill="#1C1540"/>')
        x += w
    # Gran Torre Santiago
    out.append(f'<path d="M596 {GROUND}V300l5-14h16l5 14V{GROUND}z" fill="#1C1540"/>')
    return "".join(out)


def svg(x, y, w, h, title, body):
    # preserveAspectRatio=none lets a tile fill its box exactly when the browser
    # rounds the box to whole pixels; otherwise a hairline shows between tiles.
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}" '
            f'preserveAspectRatio="none" role="img" aria-label="{title}"><title>{title}</title>'
            f'<style>{CSS}</style>{backdrop(y)}{body}</svg>\n')


def roof(kind, x, w, top, neon, on):
    c, wall, glow = x + w / 2, "#463A86" if on else "#120E2A", neon if on else "#3B3468"
    pulse = ' class="tw"' if on else ""
    if kind == "castle":
        teeth = "".join(f'<rect x="{x + i * w / 7:.1f}" y="{top - 9}" width="{w / 7:.1f}" height="10" fill="{wall}"/>'
                        for i in range(0, 7, 2))
        return teeth + (f'<path d="M{c} {top}v-32" stroke="{wall}" stroke-width="2.5"/>'
                        f'<path d="M{c} {top - 32}l19 6-19 7z" fill="{glow}"/>')
    if kind == "dome":
        ribs = "".join(f'<path d="M{c} {top}L{c + d} {top - 27 + abs(d) / 4}" stroke="{glow}" opacity=".75"/>'
                       for d in (-27, -14, 0, 14, 27))
        return f'<path d="M{x + 6} {top + 1}a{w / 2 - 6} 32 0 0 1 {w - 12} 0z" fill="{wall}"/>{ribs}'
    if kind == "antenna":
        waves = "".join(f'<path d="M{c - r} {top - 24}a{r} {r} 0 0 1 {2 * r} 0" fill="none" stroke="{glow}" '
                        f'stroke-width="1.6"{pulse} style="animation-delay:{i * .3}s"/>' for i, r in enumerate((6, 12, 18)))
        return f'<path d="M{c} {top}v-24M{c - 9} {top}l9-13 9 13" stroke="#6B63A0" stroke-width="2" fill="none"/>{waves}'
    if kind == "spire":
        return (f'<path d="M{x} {top + 1}L{c - 5} {top - 17}h10L{x + w} {top + 1}z" fill="{wall}"/>'
                f'<path d="M{c} {top - 17}v-14" stroke="{glow}" stroke-width="2"/>'
                f'<circle cx="{c}" cy="{top - 32}" r="3" fill="{glow}"{pulse}/>')
    if kind == "steps":
        return (f'<path d="M{x + 12} {top + 1}v-9h12v-9h12v-8h{w - 72}v8h12v9h12v9z" fill="{wall}"/>'
                f'<path d="M{c - 8} {top - 13}l5 5 11-11" stroke="{glow}" stroke-width="2.5" fill="none"/>')
    if kind == "gauge":
        return (f'<path d="M{c} {top}v-6" stroke="{wall}" stroke-width="6"/>'
                f'<circle cx="{c}" cy="{top - 18}" r="11" fill="#0D0A20" stroke="{wall}" stroke-width="4"/>'
                f'<path d="M{c} {top - 29}a11 11 0 1 1 -10.5 14.3" fill="none" stroke="{glow}" stroke-width="4" '
                f'stroke-linecap="round"/>')
    if kind == "note":
        return (f'<path d="M{x + 18} {top}v-7M{x + w - 18} {top}v-7" stroke="{wall}" stroke-width="3"/>'
                f'<rect x="{x + 9}" y="{top - 31}" width="{w - 18}" height="24" rx="3" fill="#0D0A20" stroke="{glow}" '
                f'stroke-width="1.5"/><path d="M{c - 6} {top - 13}v-12l13-2v12" stroke="{glow}" stroke-width="2" fill="none"/>'
                f'<circle cx="{c - 8.5}" cy="{top - 13}" r="3" fill="{glow}"/><circle cx="{c + 4.5}" cy="{top - 15}" r="3" fill="{glow}"/>')
    return (f'<rect x="{x + 6}" y="{top - 26}" width="{w - 12}" height="21" rx="3" fill="#0D0A20" stroke="{glow}" stroke-width="1.5"/>'
            f'<path d="M{x + 18} {top}v-5M{x + w - 18} {top}v-5" stroke="{wall}" stroke-width="3"/>'
            f'<path d="M{x + 12} {top - 15}h{w / 2 - 22}l5-7 6 14 5-7h{w / 2 - 18}" stroke="{glow}" stroke-width="1.8" fill="none"{pulse}/>')


def building(index, stars):
    repo, label, cols, floors, kind, neon = BUILDINGS[index]
    # A full building grows a floor, so there is always a window left to light.
    floors = min(MAX_FLOORS, max(floors, stars // cols + 1))
    on, left = stars > 0, index * TILE
    pitch = 16 if cols < 6 else 15
    w = cols * pitch + 10
    x, h = left + (TILE - w) / 2, floors * FLOOR + 14
    top = GROUND - h
    cx = left + TILE / 2

    order = [(c, f) for f in range(floors) for c in range(cols)]
    random.Random(repo).shuffle(order)  # stable: a new star only ever adds a window
    out = [
        roof(kind, x, w, top, neon, on),
        f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{"#231C4B" if on else "#0E0B22"}"/>',
        f'<rect x="{x + w - 5}" y="{top}" width="5" height="{h}" fill="#000" opacity=".28"/>',
        f'<path d="M{x} {top + .75}h{w}" stroke="{neon}" stroke-width="1.5" opacity="{".9" if on else ".2"}"/>',
    ]
    rnd = random.Random(repo + "colour")
    for n, (c, f) in enumerate(order):
        wx, wy = x + 5 + c * pitch + (pitch - 9) / 2, GROUND - 14 - (f + 1) * FLOOR + 5
        colour, blink = rnd.choice(WARM), rnd.random() < .16
        if n < stars:
            out.append(f'<rect x="{wx - 2.5}" y="{wy - 2.5}" width="14" height="14" rx="3" fill="{colour}" opacity=".2"/>')
            cls = f' class="tw" style="animation-delay:-{rnd.uniform(0, 4):.1f}s;animation-duration:{rnd.uniform(5, 9):.1f}s"' if blink else ""
            out.append(f'<rect x="{wx}" y="{wy}" width="9" height="9" fill="{colour}"{cls}/>')
        elif n == stars:
            out.append(f'<g class="want"><rect x="{wx - 3}" y="{wy - 3}" width="15" height="15" rx="2" fill="#FACC15" opacity=".28"/>'
                       f'<rect x="{wx - .5}" y="{wy - .5}" width="10" height="10" fill="#0D0A20" stroke="#FACC15" stroke-width="2"/></g>')
        else:
            out.append(f'<rect x="{wx}" y="{wy}" width="9" height="9" fill="{"#362E66" if on else "#1B1638"}"/>')
    out.append(f'<rect x="{cx - 6}" y="{GROUND - 11}" width="12" height="11" fill="{neon if on else "#1B1638"}" opacity=".85"/>')

    out.append(f'<rect x="{left - 1}" y="{GROUND}" width="{TILE + 2}" height="{CURB - GROUND + 1}" fill="#0B0918"/>')
    out.append(f'<text class="m" x="{cx}" y="{GROUND + 21}" text-anchor="middle" font-size="12.5" font-weight="700" '
               f'fill="{neon}">{label.replace(">", "&gt;")}</text>')
    if on:
        out.append(f'<text class="m" x="{cx}" y="{GROUND + 40}" text-anchor="middle" font-size="13" font-weight="700" '
                   f'fill="#FFD98A">★ {stars}</text>')
    else:
        out.append(f'<text class="m flick" x="{cx}" y="{GROUND + 40}" text-anchor="middle" font-size="12.5" font-weight="700" '
                   f'fill="#FF6B6B">BLACKOUT</text>')
    state = f"{stars} window{'s' * (stars != 1)} lit" if on else "in blackout, waiting for its first star"
    return svg(left, SKY, TILE, CURB - SKY, f"{repo}: {state}", "".join(out))


def sky(stars):
    lit, dark = sum(stars.values()), sum(1 for s in stars.values() if not s)
    status = (f'{dark} building{"s" * (dark != 1)} in blackout' if dark else "no blackouts tonight")
    body = f"""
<g class="shoot"><path d="M640 30l60-24" stroke="#fff" stroke-width="2" stroke-linecap="round"/></g>
<path d="M905 25a21 21 0 1 1 -25 30a19 19 0 0 0 25 -30z" fill="#F4EFD8"/>
<text class="s" x="40" y="82" font-size="54" font-weight="800" fill="#FFF6DD" letter-spacing="-1">Fabián Muñoz</text>
<text class="s" x="42" y="114" font-size="20" font-weight="600" fill="#D9D3FF">Site Reliability Engineer · Santiago, Chile</text>
<text class="m" x="42" y="146" font-size="15" fill="#FFD98A">I like to keep the lights on.</text>
<text class="m" x="42" y="170" font-size="15" fill="#FFD98A">{lit} windows lit, <tspan fill="{'#FF8A8A' if dark else '#86EFAC'}">{status}</tspan>.</text>
<g class="bob"><path d="M838 84l34-19v52l-34-17z" fill="#4C3FA0"/>
<ellipse cx="735" cy="92" rx="122" ry="39" fill="#6D5BD0"/><path d="M618 81a122 39 0 0 1 234 0z" fill="#8B7BE8" opacity=".55"/>
<rect x="700" y="129" width="66" height="14" rx="6" fill="#2B2357"/><g fill="#FFD98A"><rect x="708" y="133" width="8" height="5"/><rect x="722" y="133" width="8" height="5"/><rect x="736" y="133" width="8" height="5"/><rect x="750" y="133" width="8" height="5"/></g>
<rect x="640" y="76" width="190" height="33" rx="5" fill="#0D0A20"/>
<text class="m" x="735" y="98" text-anchor="middle" font-size="17" font-weight="700" fill="#FACC15">1 ★ = 1 WINDOW</text></g>"""
    return svg(0, 0, W, SKY, f"Fabián Muñoz, Site Reliability Engineer. {lit} windows lit, {status}.", body)


def street():
    lane = CURB + 36
    car = lambda cls, x, y, colour, dur, delay, flip: (
        f'<g class="{cls}" style="animation-duration:{dur}s;animation-delay:-{delay}s"><g transform="translate({x} {y}){" scale(-1 1)" if flip else ""}">'
        f'<path d="M44 7l46-7v20z" fill="#FFE7B3" opacity=".22"/><path d="M0 12q1-6 8-6l7-7h15l7 7q7 0 7 6v3H0z" fill="{colour}"/>'
        '<path d="M16 1h6v5h-10zM24 1h5l4 5h-9z" fill="#BFE3FF" opacity=".7"/><circle cx="10" cy="15" r="4" fill="#05040C"/>'
        '<circle cx="34" cy="15" r="4" fill="#05040C"/></g></g>')
    body = [f'<rect x="-5" y="{CURB - 1}" width="{W + 10}" height="{H - CURB + 6}" fill="#14112A"/>',
            f'<rect x="-5" y="{CURB}" width="{W + 10}" height="3" fill="#3B3468"/>']
    body += [f'<rect x="{x}" y="{lane}" width="34" height="2.5" fill="#FACC15" opacity=".55"/>' for x in range(10, W, 70)]
    body += [car("east", -100, lane + 9, "#EF4444", 17, 5, False), car("east", -100, lane + 9, "#22D3EE", 17, 12, False),
             car("west", W + 100, lane - 21, "#A78BFA", 21, 9, True), car("west", W + 100, lane - 21, "#F8FAFC", 21, 18, True)]
    return svg(0, CURB, W, H - CURB, "A quiet street at night", "".join(body))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    previous = json.loads(STATE.read_text()) if STATE.exists() else {}
    stars = {b[0]: previous.get(b[0], 0) for b in BUILDINGS} if "--offline" in sys.argv else fetch(previous)
    STATE.write_text(json.dumps(stars, indent=2) + "\n")
    (OUT / "sky.svg").write_text(sky(stars), encoding="utf-8")
    (OUT / "street.svg").write_text(street(), encoding="utf-8")
    for i, (repo, *_) in enumerate(BUILDINGS):
        (OUT / f"{repo}.svg").write_text(building(i, stars[repo]), encoding="utf-8")
    print(stars)


if __name__ == "__main__":
    main()
