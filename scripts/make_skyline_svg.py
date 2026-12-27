#!/usr/bin/env python3
"""Draw the last year of contributions as a city skyline at night.

Each week is a building and each lit window is one contribution, so building
height is that week's total. Reads data/contributions.json (written by
fetch_contributions.py) and uses only the standard library.

Usage: python make_skyline_svg.py [output.svg]
"""
import datetime
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "contributions.json")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets", "skyline.svg")

W, H = 860, 350
BAR = 30                  # terminal title bar
GROUND = 282              # shoreline
LEFT, RIGHT = 26, 26
MAX_TOWER = 150           # tallest building, px
MAX_FLOOR = 10            # tallest floor, px
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
WALLS = ["#22304a", "#283750", "#1e2b43"]
LIGHTS = ["#ffd479", "#ffc14d", "#ffe3a3"]

data = json.load(open(DATA, encoding="utf-8"))
days = data["days"]
weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
totals = [sum(d["count"] for d in w) for w in weeks]
best = max(range(len(weeks)), key=totals.__getitem__)

pitch = (W - LEFT - RIGHT) / len(weeks)
bw = pitch - 2.4
# Add window columns before floors get too thin to read.
cols = 2
while math.ceil(max(totals) / cols) * 5 > MAX_TOWER and cols < 4:
    cols += 1
floors = [math.ceil(t / cols) for t in totals]
fh = min(MAX_FLOOR, MAX_TOWER / max(max(floors), 1))

rng = random.Random(7)    # fixed seed: only real data changes the picture


def date(s):
    return datetime.date.fromisoformat(s)


def short(s):
    d = date(s)
    return f"{MONTHS[d.month - 1]} {d.day}"


def plural(n, word):
    return f"{n:,} {word}" + ("" if n == 1 else "s")


stars = "".join(
    f'<circle class="s" cx="{rng.uniform(12, W - 12):.0f}" cy="{rng.uniform(BAR + 62, 200):.0f}" '
    f'r="{rng.choice([.6, .8, 1.1])}" style="animation-delay:{rng.uniform(0, 5):.1f}s"/>'
    for _ in range(70))

# Unlit haze behind the real buildings. Decorative, not data.
haze, x = [f"M0 {GROUND}"], 0
while x < W:
    step = rng.randint(16, 38)
    haze.append(f"V{GROUND - rng.randint(10, 42)}H{min(x + step, W)}")
    x += step
haze = "".join(haze) + f"V{GROUND}Z"

city = []
for i, (total, fl) in enumerate(zip(totals, floors)):
    if not total:
        continue
    x, h = LEFT + i * pitch + 1.2, fl * fh + 5
    top = GROUND - h
    parts = [f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{WALLS[i % 3]}"/>']
    ww, wh = (bw - 2 - (cols - 1) * 1.6) / cols, fh * .56
    for n in range(total):
        wx = x + 1 + (n % cols) * (ww + 1.6)
        wy = GROUND - 2 - (n // cols + 1) * fh + (fh - wh) / 2
        tw = f' class="t" style="animation-delay:{rng.uniform(3, 12):.1f}s"' if rng.random() < .16 else ""
        parts.append(f'<rect{tw} x="{wx:.1f}" y="{wy:.1f}" width="{ww:.1f}" height="{wh:.1f}" fill="{rng.choice(LIGHTS)}"/>')
    if i == best:
        cx = x + bw / 2
        parts.append(f'<path d="M{cx:.1f} {top:.1f}V{top - 16:.1f}" stroke="#51678c" stroke-width="1.4"/>'
                     f'<circle class="b" cx="{cx:.1f}" cy="{top - 17:.1f}" r="2.2" fill="#ff6b6b"/>')
    city.append(f'<g class="r" style="animation-delay:{i * .035:.2f}s">{"".join(parts)}</g>')

labels, last_x = [], -99
for i, w in enumerate(weeks):
    first = next((d for d in w if date(d["date"]).day == 1), None)
    x = LEFT + i * pitch
    if first and x - last_x > 30 and x < W - 40:
        labels.append(f'<text class="m" x="{x:.0f}" y="{H - 14}">{MONTHS[date(first["date"]).month - 1]}</text>')
        last_x = x

bx = LEFT + best * pitch + pitch / 2
by = GROUND - floors[best] * fh - 5 - 25
anchor = "start" if bx < 110 else "end" if bx > W - 110 else "middle"
callout = (f'<text class="k" x="{bx:.0f}" y="{by:.0f}" text-anchor="{anchor}">'
           f'best week: {totals[best]}</text>') if totals[best] else ""

total = data["total_contributions"]
streak = data["longest_streak"]["length"]
bd = data["best_day"]
stats = (f'{plural(total, "contribution")}  ·  {plural(data["active_days"], "active day")}  ·  '
         f'longest streak {plural(streak, "day")}  ·  best day {bd["count"]} ({short(bd["date"])})')
title = f"Contribution skyline, last 12 months: {stats}".replace("  ·  ", ", ")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t" font-family="{MONO}">
<title id="t">{title}</title>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset=".7" stop-color="#131c30"/><stop offset="1" stop-color="#2a2f4d"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1220" stop-opacity=".45"/><stop offset="1" stop-color="#0b1220"/></linearGradient>
<clipPath id="win"><rect width="{W}" height="{H}" rx="10"/></clipPath>
<clipPath id="lake"><rect y="{GROUND}" width="{W}" height="{H - GROUND}"/></clipPath>
</defs>
<style>
.m{{fill:#9aa7b8;font-size:12px}} .k{{fill:#ffd479;font-size:12px}} .h{{fill:#8b949e;font-size:12px}} .q{{fill:#e6edf3;font-size:14px}}
.s{{fill:#c9d8f0;animation:tw 5s ease-in-out infinite}}
.t{{animation:off 9s steps(1) infinite}}
.b{{animation:tw 1.8s ease-in-out infinite}}
.r{{transform-origin:0 {GROUND}px;animation:rise .9s cubic-bezier(.2,.8,.3,1) backwards}}
@keyframes rise{{from{{transform:scaleY(0)}}}}
@keyframes tw{{50%{{opacity:.25}}}}
@keyframes off{{0%,82%{{opacity:1}}83%,100%{{opacity:.2}}}}
@media (prefers-reduced-motion:reduce){{.s,.t,.b,.r{{animation:none}}}}
</style>
<g clip-path="url(#win)">
<rect width="{W}" height="{GROUND}" fill="url(#sky)"/>
{stars}
<path d="M{W - 58} 78a17 17 0 1 0 15 25 14 14 0 0 1-15-25z" fill="#f2e9cf"/>
<path d="{haze}" fill="#1a2338"/>
<g id="city">{"".join(city)}</g>
<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#0b1220"/>
<g clip-path="url(#lake)"><use xlink:href="#city" href="#city" transform="matrix(1 0 0 -.42 0 {GROUND * 1.42:.2f})" opacity=".55"/></g>
<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="url(#fade)"/>
<path d="M0 {GROUND}H{W}" stroke="#51678c" stroke-opacity=".6"/>
{callout}
{"".join(labels)}
<rect width="{W}" height="{BAR}" fill="#161b22"/>
<circle cx="18" cy="15" r="5" fill="#ff5f56"/><circle cx="35" cy="15" r="5" fill="#ffbd2e"/><circle cx="52" cy="15" r="5" fill="#27c93f"/>
<text class="h" x="{W / 2:.0f}" y="19" text-anchor="middle">{data["username"]}@github: ~$ ./skyline.sh</text>
<text class="q" x="20" y="56" xml:space="preserve">{stats}</text>
<text class="h" x="20" y="76">1 building = 1 week, 1 lit window = 1 contribution</text>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="#30363d"/>
</svg>
'''

with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"Wrote {OUT}: {total:,} contributions, {len(svg) // 1024} KB")
