#!/usr/bin/env python3
"""
Generates a full-page living 2D pixel-art RPG world SVG (1200x620)
with real-time Vietnam (UTC+7) day/night cycle, sun/moon arc,
weather, glowing lights, and animated NPCs for GitHub Profile README.
"""

import datetime
import math
import os
import random

WIDTH = 1200
HEIGHT = 620


def get_vietnam_now():
    tz_vn = datetime.timezone(datetime.timedelta(hours=7))
    return datetime.datetime.now(tz_vn)


def get_phase(hour: int) -> str:
    if 5 <= hour < 8:
        return "DAWN"
    if 8 <= hour < 17:
        return "DAY"
    if 17 <= hour < 19:
        return "SUNSET"
    return "NIGHT"


def get_weather(now: datetime.datetime) -> str:
    # Deterministic per 3-hour block so weather shifts naturally through the day
    seed = now.year * 100000 + now.timetuple().tm_yday * 10 + (now.hour // 3)
    rng = random.Random(seed)
    roll = rng.random()
    if roll < 0.68:
        return "CLEAR"
    if roll < 0.85:
        return "BREEZY"
    return "RAINY"


def get_palette(phase: str, weather: str) -> dict:
    palettes = {
        "DAWN": {
            "sky": ("#1e1b4b", "#7c2d6e", "#ea580c", "#fde68a"),
            "mtn_far": "#3b2c59",
            "mtn_mid": "#4c3566",
            "hill_back": "#245746",
            "hill_mid": "#2f7054",
            "grass": "#3b875f",
            "water_dark": "#0369a1",
            "water_mid": "#0ea5e9",
            "water_hl": "#fed7aa",
            "cloud": "#fdba74",
            "cloud_op": "0.62",
            "star_op": "0.35",
            "lights_on": True,
            "fireflies": False,
            "butterflies": False,
            "phase_label": "DAWN",
            "phase_icon": "🌅",
        },
        "DAY": {
            "sky": ("#0284c7", "#38bdf8", "#7dd3fc", "#e0f2fe"),
            "mtn_far": "#476c9b",
            "mtn_mid": "#3b5e8c",
            "hill_back": "#2e7d47",
            "hill_mid": "#3c9a55",
            "grass": "#4ab363",
            "water_dark": "#0284c7",
            "water_mid": "#38bdf8",
            "water_hl": "#e0f2fe",
            "cloud": "#ffffff",
            "cloud_op": "0.85",
            "star_op": "0.0",
            "lights_on": False,
            "fireflies": False,
            "butterflies": True,
            "phase_label": "DAY",
            "phase_icon": "☀",
        },
        "SUNSET": {
            "sky": ("#1e1b4b", "#831843", "#ea580c", "#fbbf24"),
            "mtn_far": "#3b1d4a",
            "mtn_mid": "#4a2040",
            "hill_back": "#214d38",
            "hill_mid": "#2b6346",
            "grass": "#34754e",
            "water_dark": "#1e3a5f",
            "water_mid": "#9a3412",
            "water_hl": "#fde047",
            "cloud": "#fb923c",
            "cloud_op": "0.72",
            "star_op": "0.28",
            "lights_on": True,
            "fireflies": True,
            "butterflies": False,
            "phase_label": "SUNSET",
            "phase_icon": "🌇",
        },
        "NIGHT": {
            "sky": ("#050816", "#0f172a", "#1e293b", "#312e81"),
            "mtn_far": "#111936",
            "mtn_mid": "#182347",
            "hill_back": "#133627",
            "hill_mid": "#1b4a34",
            "grass": "#225c3f",
            "water_dark": "#0c2d48",
            "water_mid": "#0f4c75",
            "water_hl": "#7dd3fc",
            "cloud": "#334155",
            "cloud_op": "0.52",
            "star_op": "1.0",
            "lights_on": True,
            "fireflies": True,
            "butterflies": False,
            "phase_label": "NIGHT",
            "phase_icon": "🌙",
        },
    }
    p = palettes[phase].copy()
    if weather == "RAINY":
        p["cloud"] = "#475569" if phase in ("DAY", "DAWN") else "#1e293b"
        p["cloud_op"] = "0.88"
        p["butterflies"] = False
    return p


def celestial_position(hour: int, minute: int, phase: str):
    """Compute realistic (x, y) arc position for Sun or Moon."""
    t_hr = hour + minute / 60.0
    if phase in ("DAWN", "DAY", "SUNSET"):
        # 05:00 -> 19:00 maps to 0.0 -> 1.0
        progress = max(0.0, min(1.0, (t_hr - 5.0) / 14.0))
        is_sun = True
    else:
        # 19:00 -> 05:00 (10 hours)
        shifted = (t_hr - 19.0) if t_hr >= 19.0 else (t_hr + 5.0)
        progress = max(0.0, min(1.0, shifted / 10.0))
        is_sun = False

    x = 120 + progress * 960
    # Parabolic arc: peak at y=68, horizon at y=195
    y = 195 - math.sin(progress * math.pi) * 128
    return int(x), int(y), is_sun


def build_stars(star_op: str) -> str:
    if star_op == "0.0":
        return ""
    rng = random.Random(42)
    items = []
    for i in range(42):
        sx = rng.randint(18, 1182)
        sy = rng.randint(14, 185)
        sz = 3 if i % 4 == 0 else 2
        cls = f"star{(i % 3) + 1}"
        items.append(f'<rect class="{cls}" x="{sx}" y="{sy}" width="{sz}" height="{sz}" />')
    shooting = """
    <g class="shooting-star">
      <line x1="0" y1="0" x2="48" y2="18" stroke="#e0f2fe" stroke-width="2" stroke-linecap="round" />
      <circle cx="48" cy="18" r="2.5" fill="#ffffff" />
    </g>"""
    return f'<g class="px" fill="#f8fafc" opacity="{star_op}">{"".join(items)}</g>{shooting}'


def build_rain(weather: str) -> str:
    if weather != "RAINY":
        return ""
    rng = random.Random(77)
    drops = []
    for i in range(55):
        rx = rng.randint(10, 1190)
        ry = rng.randint(-120, 400)
        dur = round(rng.uniform(0.9, 1.5), 2)
        delay = round(rng.uniform(0.0, 1.5), 2)
        drops.append(
            f'<rect x="{rx}" y="{ry}" width="2" height="14" fill="#93c5fd" opacity="0.6">'
            f'<animate attributeName="y" values="{ry};{ry + 320}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
            f'<animate attributeName="x" values="{rx};{rx - 32}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
            f'</rect>'
        )
    return f'<g class="px">{"".join(drops)}</g>'


def build_leaves(weather: str) -> str:
    if weather != "BREEZY":
        return ""
    colors = ["#4ade80", "#86efac", "#facc15", "#fb923c"]
    leaves = []
    for i in range(14):
        ly = 190 + (i * 29) % 340
        dur = 7 + (i % 5) * 1.4
        delay = round((i * 0.7) % 6.0, 1)
        c = colors[i % len(colors)]
        leaves.append(
            f'<rect x="-20" y="{ly}" width="5" height="3" fill="{c}" opacity="0.85">'
            f'<animate attributeName="x" values="-20;1220" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
            f'<animate attributeName="y" values="{ly};{ly+22};{ly-10};{ly+18}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
            f'</rect>'
        )
    return f'<g class="px">{"".join(leaves)}</g>'


def build_fireflies_or_butterflies(p: dict) -> str:
    if p["fireflies"]:
        coords = [
            (95, 360), (225, 385), (380, 350), (500, 370),
            (690, 355), (860, 380), (1055, 355), (170, 520),
            (620, 540), (960, 525), (1120, 490),
        ]
        out = []
        for idx, (fx, fy) in enumerate(coords):
            cls = f"ff{(idx % 4) + 1}"
            out.append(f'<rect class="{cls}" x="{fx}" y="{fy}" width="4" height="4" fill="#bef264" />')
        return f'<g class="px">{"".join(out)}</g>'
    if p["butterflies"]:
        coords = [(185, 375, "#f472b6"), (420, 365, "#facc15"), (840, 370, "#38bdf8"), (1020, 515, "#f472b6")]
        out = []
        for idx, (bx, by, col) in enumerate(coords):
            cls = f"ff{(idx % 4) + 1}"
            out.append(
                f'<g class="{cls}">'
                f'<rect x="{bx}" y="{by}" width="4" height="4" fill="{col}" />'
                f'<rect x="{bx+4}" y="{by+1}" width="3" height="3" fill="#ffffff" />'
                f'</g>'
            )
        return f'<g class="px">{"".join(out)}</g>'
    return ""


def build_streetlamp(x: int, y: int, lights_on: bool) -> str:
    glow = (
        f'<circle cx="{x+6}" cy="{y+10}" r="36" fill="url(#lampGlow)" />'
        f'<rect x="{x+2}" y="{y+6}" width="8" height="8" fill="#fef08a" />'
        if lights_on
        else f'<rect x="{x+2}" y="{y+6}" width="8" height="8" fill="#94a3b8" />'
    )
    return f"""
    <g class="px">
      {glow}
      <rect x="{x+4}" y="{y+14}" width="4" height="42" fill="#334155" />
      <rect x="{x+1}" y="{y+52}" width="10" height="4" fill="#1e293b" />
      <rect x="{x}" y="{y+2}" width="12" height="4" fill="#1e293b" />
    </g>"""


def build_pine_tree(x: int, y: int, scale: float = 1.0) -> str:
    return f"""
    <g class="px" transform="translate({x},{y}) scale({scale})">
      <rect x="-4" y="30" width="8" height="18" fill="#5c3a21" />
      <polygon points="-22,34 0,-4 22,34" fill="#14532d" />
      <polygon points="-18,18 0,-14 18,18" fill="#166534" />
      <polygon points="-12,4 0,-22 12,4" fill="#15803d" />
    </g>"""


def generate_svg(now: datetime.datetime) -> str:
    phase = get_phase(now.hour)
    weather = get_weather(now)
    p = get_palette(phase, weather)
    cx, cy, is_sun = celestial_position(now.hour, now.minute, phase)
    time_str = now.strftime("%H:%M")
    date_str = now.strftime("%d/%m/%Y")
    lights_on = p["lights_on"]

    win_color = "#fde047" if lights_on else "#7dd3fc"
    win_anim = (
        '<animate attributeName="opacity" values="0.88;1;0.92;1" dur="3.5s" repeatCount="indefinite" />'
        if lights_on
        else ""
    )
    windmill_dur = "5.5s" if weather == "BREEZY" else "11s"

    # Celestial body (Sun or Moon)
    if is_sun:
        celestial = f"""
        <circle cx="{cx}" cy="{cy}" r="68" fill="url(#sunGlow)" />
        <g class="px" transform="translate({cx-22},{cy-22})">
          <rect x="10" y="0" width="24" height="4" fill="#fef08a" />
          <rect x="4" y="4" width="36" height="6" fill="#fde047" />
          <rect x="0" y="10" width="44" height="24" fill="#facc15" />
          <rect x="4" y="34" width="36" height="6" fill="#fde047" />
          <rect x="10" y="40" width="24" height="4" fill="#fef08a" />
        </g>"""
    else:
        celestial = f"""
        <circle cx="{cx}" cy="{cy}" r="58" fill="url(#moonGlow)" />
        <g class="px" transform="translate({cx-18},{cy-18})">
          <rect x="8" y="0" width="20" height="4" fill="#fef9c3" />
          <rect x="4" y="4" width="28" height="4" fill="#fef08a" />
          <rect x="0" y="8" width="36" height="20" fill="#fef08a" />
          <rect x="4" y="28" width="28" height="4" fill="#fef08a" />
          <rect x="8" y="32" width="20" height="4" fill="#fef9c3" />
          <rect x="10" y="10" width="6" height="6" fill="#fde047" />
          <rect x="22" y="18" width="6" height="6" fill="#eab308" opacity="0.45" />
        </g>"""

    # Lamps along the cobblestone road
    lamps = (
        build_streetlamp(245, 342, lights_on)
        + build_streetlamp(475, 342, lights_on)
        + build_streetlamp(695, 342, lights_on)
        + build_streetlamp(925, 342, lights_on)
    )

    trees = (
        build_pine_tree(32, 265, 1.05)
        + build_pine_tree(268, 252, 0.85)
        + build_pine_tree(496, 255, 0.9)
        + build_pine_tree(715, 254, 0.85)
        + build_pine_tree(938, 250, 0.92)
        + build_pine_tree(1156, 262, 1.1)
    )

    weather_icon = {"CLEAR": "✨", "BREEZY": "🍃", "RAINY": "🌧"}[weather]

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="TanPPhat Living 2D Pixel RPG World">
  <defs>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p['sky'][0]}" />
      <stop offset="38%" stop-color="{p['sky'][1]}" />
      <stop offset="76%" stop-color="{p['sky'][2]}" />
      <stop offset="100%" stop-color="{p['sky'][3]}" />
    </linearGradient>

    <radialGradient id="sunGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.85" />
      <stop offset="45%" stop-color="#fb923c" stop-opacity="0.3" />
      <stop offset="100%" stop-color="#fb923c" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="moonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.7" />
      <stop offset="45%" stop-color="#fde047" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#fde047" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="lampGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fde047" stop-opacity="0.6" />
      <stop offset="55%" stop-color="#f59e0b" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="fireGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fb923c" stop-opacity="0.75" />
      <stop offset="55%" stop-color="#f97316" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#f97316" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="crystalGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.95" />
      <stop offset="50%" stop-color="#818cf8" stop-opacity="0.35" />
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0" />
    </radialGradient>

    <clipPath id="worldClip">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="18" />
    </clipPath>
  </defs>

  <style>
    .px {{ shape-rendering: crispEdges; }}
    .star1 {{ animation: twinkle 2.7s ease-in-out infinite; }}
    .star2 {{ animation: twinkle 3.6s ease-in-out infinite 1.1s; }}
    .star3 {{ animation: twinkle 2.1s ease-in-out infinite 0.5s; }}
    .shooting-star {{ animation: shoot 9s linear infinite 2s; opacity: 0; }}
    .cloud1 {{ animation: driftR 42s linear infinite; }}
    .cloud2 {{ animation: driftL 54s linear infinite; }}
    .cloud3 {{ animation: driftR 64s linear infinite -18s; }}
    .smoke1 {{ animation: rise 3.4s ease-out infinite; }}
    .smoke2 {{ animation: rise 3.4s ease-out infinite 1.1s; }}
    .smoke3 {{ animation: rise 3.4s ease-out infinite 2.2s; }}
    .flame1 {{ animation: flicker 0.5s ease-in-out infinite alternate; }}
    .flame2 {{ animation: flicker 0.38s ease-in-out infinite alternate 0.18s; }}
    .hero-walk {{ animation: walkMain 22s linear infinite; }}
    .guard-walk {{ animation: walkGuard 15s linear infinite; }}
    .farmer-walk {{ animation: walkFarm 11s ease-in-out infinite; }}
    .bob {{ animation: bobStep 0.42s steps(2) infinite; }}
    .hammer {{ animation: strike 1.1s ease-in-out infinite; transform-origin: 572px 376px; }}
    .spark {{ animation: popSpark 1.1s ease-out infinite 0.45s; }}
    .bird1 {{ animation: flyA 21s linear infinite; }}
    .bird2 {{ animation: flyB 26s linear infinite -8s; }}
    .fish-jump {{ animation: jumpFish 7s ease-in-out infinite 1.5s; }}
    .cat-tail {{ animation: wag 1.5s ease-in-out infinite; transform-origin: 222px 395px; }}
    .ff1 {{ animation: floatA 5.4s ease-in-out infinite; }}
    .ff2 {{ animation: floatB 6.6s ease-in-out infinite 1.2s; }}
    .ff3 {{ animation: floatA 4.8s ease-in-out infinite 2.3s; }}
    .ff4 {{ animation: floatB 6.0s ease-in-out infinite 0.6s; }}
    .hud-title {{
      font-family: "JetBrains Mono", Consolas, monospace;
      font-weight: 800;
      font-size: 13px;
      letter-spacing: 1px;
      fill: #f8fafc;
    }}
    .hud-sub {{
      font-family: "JetBrains Mono", Consolas, monospace;
      font-size: 11px;
      fill: #bae6fd;
    }}
    .sign-txt {{
      font-family: "JetBrains Mono", Consolas, monospace;
      font-weight: 700;
      font-size: 9px;
      fill: #fef3c7;
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: 0.2; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes shoot {{
      0%, 82% {{ transform: translate(180px, 20px); opacity: 0; }}
      86% {{ opacity: 1; }}
      94% {{ transform: translate(620px, 175px); opacity: 0; }}
      100% {{ opacity: 0; }}
    }}
    @keyframes driftR {{
      0% {{ transform: translateX(-180px); }}
      100% {{ transform: translateX(1260px); }}
    }}
    @keyframes driftL {{
      0% {{ transform: translateX(1260px); }}
      100% {{ transform: translateX(-180px); }}
    }}
    @keyframes rise {{
      0% {{ transform: translate(0px, 0px) scale(0.8); opacity: 0.8; }}
      60% {{ transform: translate(10px, -28px) scale(1.25); opacity: 0.45; }}
      100% {{ transform: translate(20px, -56px) scale(1.6); opacity: 0; }}
    }}
    @keyframes flicker {{
      0% {{ transform: scaleY(0.84); opacity: 0.85; }}
      100% {{ transform: scaleY(1.16); opacity: 1; }}
    }}
    @keyframes walkMain {{
      0% {{ transform: translateX(80px); }}
      48% {{ transform: translateX(1040px); }}
      50% {{ transform: translateX(1040px) scaleX(-1); }}
      98% {{ transform: translateX(80px) scaleX(-1); }}
      100% {{ transform: translateX(80px); }}
    }}
    @keyframes walkGuard {{
      0% {{ transform: translateX(920px) scaleX(-1); }}
      48% {{ transform: translateX(620px) scaleX(-1); }}
      50% {{ transform: translateX(620px); }}
      98% {{ transform: translateX(920px); }}
      100% {{ transform: translateX(920px) scaleX(-1); }}
    }}
    @keyframes walkFarm {{
      0%, 100% {{ transform: translateX(755px); }}
      48% {{ transform: translateX(875px); }}
      50% {{ transform: translateX(875px) scaleX(-1); }}
      98% {{ transform: translateX(755px) scaleX(-1); }}
    }}
    @keyframes bobStep {{
      0% {{ transform: translateY(0px); }}
      100% {{ transform: translateY(-2.5px); }}
    }}
    @keyframes strike {{
      0%, 100% {{ transform: rotate(-28deg); }}
      45% {{ transform: rotate(22deg); }}
    }}
    @keyframes popSpark {{
      0%, 40% {{ opacity: 0; transform: translate(0px, 0px); }}
      55% {{ opacity: 1; transform: translate(-8px, -10px); }}
      85% {{ opacity: 0; transform: translate(-18px, 4px); }}
      100% {{ opacity: 0; }}
    }}
    @keyframes flyA {{
      0% {{ transform: translate(-40px, 0px); }}
      25% {{ transform: translate(310px, -14px); }}
      50% {{ transform: translate(620px, 6px); }}
      75% {{ transform: translate(940px, -10px); }}
      100% {{ transform: translate(1260px, 4px); }}
    }}
    @keyframes flyB {{
      0% {{ transform: translate(1260px, 0px) scaleX(-1); }}
      50% {{ transform: translate(600px, -16px) scaleX(-1); }}
      100% {{ transform: translate(-60px, 8px) scaleX(-1); }}
    }}
    @keyframes jumpFish {{
      0%, 76%, 100% {{ transform: translate(0px, 14px); opacity: 0; }}
      82% {{ transform: translate(12px, -18px); opacity: 1; }}
      90% {{ transform: translate(28px, -22px); opacity: 1; }}
      96% {{ transform: translate(40px, 12px); opacity: 0; }}
    }}
    @keyframes wag {{
      0%, 100% {{ transform: rotate(-12deg); }}
      50% {{ transform: rotate(20deg); }}
    }}
    @keyframes floatA {{
      0%, 100% {{ transform: translate(0px, 0px); opacity: 0.25; }}
      40% {{ transform: translate(16px, -14px); opacity: 1; }}
      75% {{ transform: translate(-10px, -22px); opacity: 0.8; }}
    }}
    @keyframes floatB {{
      0%, 100% {{ transform: translate(0px, 0px); opacity: 0.2; }}
      45% {{ transform: translate(-18px, -15px); opacity: 1; }}
      80% {{ transform: translate(12px, -6px); opacity: 0.75; }}
    }}
  </style>

  <g clip-path="url(#worldClip)">
    <!-- 1. REAL-TIME SKY -->
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#skyGrad)" />
    {build_stars(p['star_op'])}
    {celestial}

    <!-- DRIFTING PIXEL CLOUDS -->
    <g class="cloud1 px" fill="{p['cloud']}" opacity="{p['cloud_op']}">
      <rect x="20" y="92" width="84" height="14" />
      <rect x="38" y="80" width="46" height="12" />
      <rect x="6" y="98" width="112" height="8" />
    </g>
    <g class="cloud2 px" fill="{p['cloud']}" opacity="{p['cloud_op']}">
      <rect x="0" y="128" width="96" height="14" />
      <rect x="20" y="116" width="52" height="12" />
      <rect x="-12" y="134" width="120" height="8" />
    </g>
    <g class="cloud3 px" fill="{p['cloud']}" opacity="{p['cloud_op']}">
      <rect x="0" y="64" width="68" height="10" />
      <rect x="16" y="56" width="34" height="8" />
    </g>

    <!-- FLYING BIRDS -->
    <g class="bird1 px" transform="translate(0, 118)" fill="#e2e8f0">
      <rect x="0" y="2" width="5" height="2" /><rect x="5" y="4" width="4" height="2" /><rect x="9" y="2" width="5" height="2" />
      <rect x="22" y="10" width="4" height="2" /><rect x="26" y="12" width="3" height="2" /><rect x="29" y="10" width="4" height="2" />
    </g>
    <g class="bird2 px" transform="translate(0, 152)" fill="#cbd5e1">
      <rect x="0" y="2" width="4" height="2" /><rect x="4" y="4" width="4" height="2" /><rect x="8" y="2" width="4" height="2" />
    </g>

    <!-- 2. LAYERED MOUNTAINS & HILLS -->
    <polygon points="0,305 140,170 280,305" fill="{p['mtn_far']}" />
    <polygon points="210,305 390,145 570,305" fill="{p['mtn_mid']}" />
    <polygon points="480,305 660,162 840,305" fill="{p['mtn_far']}" />
    <polygon points="750,305 940,140 1130,305" fill="{p['mtn_mid']}" />
    <polygon points="1020,305 1160,178 1200,220 1200,305" fill="{p['mtn_far']}" />

    <!-- Snow caps -->
    <polygon points="390,145 362,170 378,166 390,174 404,166 418,170" fill="#e2e8f0" opacity="0.55" />
    <polygon points="940,140 912,166 928,162 940,170 956,162 968,166" fill="#e2e8f0" opacity="0.55" />

    <!-- Rolling Hills -->
    <path d="M0,295 Q200,252 400,286 T800,282 T1200,292 L1200,620 L0,620 Z" fill="{p['hill_back']}" />
    <path d="M0,322 Q300,296 600,318 T1200,314 L1200,620 L0,620 Z" fill="{p['hill_mid']}" />
    <rect class="px" x="0" y="340" width="1200" height="280" fill="{p['grass']}" />

    <!-- PINE TREES -->
    {trees}

    <!-- 3. VILLAGE BUILDINGS (UPPER TERRACE) -->

    <!-- BUILDING 1: TANPPHAT'S DEV COTTAGE (x=66, y=276) -->
    <g class="px" transform="translate(66, 276)">
      <rect class="smoke1" x="108" y="-12" width="10" height="10" fill="#cbd5e1" rx="3" />
      <rect class="smoke2" x="112" y="-12" width="8" height="8" fill="#94a3b8" rx="3" />
      <rect class="smoke3" x="106" y="-12" width="11" height="11" fill="#e2e8f0" rx="3" />
      <!-- Chimney -->
      <rect x="104" y="0" width="16" height="36" fill="#64748b" />
      <rect x="101" y="0" width="22" height="5" fill="#475569" />
      <!-- House body -->
      <rect x="12" y="42" width="126" height="76" fill="#f1e4d1" />
      <rect x="12" y="42" width="126" height="8" fill="#d6c2a5" />
      <rect x="12" y="42" width="6" height="76" fill="#78350f" />
      <rect x="132" y="42" width="6" height="76" fill="#78350f" />
      <rect x="12" y="112" width="126" height="6" fill="#57534e" />
      <!-- Pitched roof -->
      <polygon points="0,46 75,-4 150,46" fill="#b91c1c" />
      <polygon points="8,46 75,3 142,46" fill="#dc2626" />
      <rect x="0" y="44" width="150" height="5" fill="#7f1d1d" />
      <!-- Door -->
      <rect x="62" y="76" width="26" height="42" fill="#78350f" />
      <rect x="66" y="80" width="18" height="38" fill="#92400e" />
      <rect x="80" y="98" width="3" height="3" fill="#facc15" />
      <!-- Windows -->
      <rect x="26" y="64" width="24" height="24" fill="#451a03" />
      <rect x="29" y="67" width="18" height="18" fill="{win_color}">{win_anim}</rect>
      <rect x="37" y="67" width="2" height="18" fill="#78350f" />
      <rect x="29" y="75" width="18" height="2" fill="#78350f" />

      <rect x="100" y="64" width="24" height="24" fill="#451a03" />
      <rect x="103" y="67" width="18" height="18" fill="{win_color}">{win_anim}</rect>
      <rect x="111" y="67" width="2" height="18" fill="#78350f" />
      <rect x="103" y="75" width="18" height="2" fill="#78350f" />
    </g>

    <!-- CUTE PIXEL CAT WITH RED SCARF (Avatar Easter egg!) -->
    <g class="px">
      <rect class="cat-tail" x="222" y="393" width="10" height="3" fill="#94a3b8" />
      <rect x="208" y="388" width="15" height="14" fill="#cbd5e1" />
      <rect x="210" y="390" width="11" height="10" fill="#e2e8f0" />
      <rect x="207" y="387" width="17" height="4" fill="#ef4444" />
      <rect x="209" y="391" width="4" height="6" fill="#dc2626" />
      <rect x="208" y="376" width="15" height="11" fill="#cbd5e1" />
      <rect x="208" y="373" width="4" height="4" fill="#94a3b8" />
      <rect x="219" y="373" width="4" height="4" fill="#94a3b8" />
      <rect x="211" y="380" width="2" height="2" fill="#0f172a">
        <animate attributeName="height" values="2;2;0;2" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite" />
      </rect>
      <rect x="218" y="380" width="2" height="2" fill="#0f172a">
        <animate attributeName="height" values="2;2;0;2" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite" />
      </rect>
    </g>

    <!-- BUILDING 2: VILLAGE MARKET STALL + MERCHANT NPC (x=305, y=318) -->
    <g class="px" transform="translate(305, 318)">
      <!-- Posts -->
      <rect x="8" y="24" width="6" height="54" fill="#78350f" />
      <rect x="116" y="24" width="6" height="54" fill="#78350f" />
      <!-- Striped Awning -->
      <rect x="0" y="10" width="130" height="18" fill="#dc2626" />
      <rect x="16" y="10" width="16" height="18" fill="#fef3c7" />
      <rect x="48" y="10" width="16" height="18" fill="#fef3c7" />
      <rect x="80" y="10" width="16" height="18" fill="#fef3c7" />
      <rect x="112" y="10" width="16" height="18" fill="#fef3c7" />
      <!-- Merchant NPC behind counter -->
      <g class="bob">
        <rect x="58" y="34" width="12" height="10" fill="#fed7aa" />
        <rect x="56" y="30" width="16" height="5" fill="#15803d" />
        <rect x="56" y="44" width="16" height="12" fill="#b45309" />
        <rect x="61" y="38" width="2" height="2" fill="#0f172a" />
        <rect x="66" y="38" width="2" height="2" fill="#0f172a" />
      </g>
      <!-- Wooden Counter & Goods -->
      <rect x="4" y="52" width="122" height="26" fill="#92400e" />
      <rect x="4" y="52" width="122" height="4" fill="#b45309" />
      <!-- Apples / potions on counter -->
      <rect x="18" y="46" width="8" height="6" fill="#ef4444" />
      <rect x="30" y="46" width="8" height="6" fill="#22c55e" />
      <rect x="92" y="44" width="6" height="8" fill="#38bdf8" />
      <rect x="102" y="44" width="6" height="8" fill="#a855f7" />
      <text x="28" y="70" class="sign-txt">ITEM SHOP</text>
    </g>

    <!-- BUILDING 3: BLACKSMITH FORGE + HAMMERING NPC (x=525, y=288) -->
    <g class="px" transform="translate(525, 288)">
      <!-- Forge Chimney & Smoke -->
      <rect class="smoke2" x="100" y="-10" width="9" height="9" fill="#94a3b8" rx="3" />
      <rect x="96" y="4" width="18" height="42" fill="#475569" />
      <!-- Stone Forge Workshop -->
      <rect x="10" y="38" width="110" height="68" fill="#475569" />
      <rect x="14" y="42" width="102" height="64" fill="#64748b" />
      <polygon points="0,42 65,12 130,42" fill="#334155" />
      <!-- Glowing Furnace Mouth -->
      <rect x="76" y="70" width="28" height="36" fill="#1e293b" />
      <rect x="80" y="76" width="20" height="26" fill="#f97316">
        <animate attributeName="fill" values="#f97316;#facc15;#ea580c;#f97316" dur="1.4s" repeatCount="indefinite" />
      </rect>
      <!-- Anvil -->
      <rect x="24" y="92" width="20" height="6" fill="#1e293b" />
      <rect x="28" y="98" width="12" height="8" fill="#0f172a" />
      <!-- Blacksmith NPC -->
      <rect x="46" y="72" width="10" height="9" fill="#fed7aa" />
      <rect x="45" y="69" width="12" height="4" fill="#78350f" />
      <rect x="44" y="81" width="14" height="16" fill="#334155" />
      <rect x="45" y="97" width="4" height="9" fill="#1e293b" />
      <rect x="53" y="97" width="4" height="9" fill="#1e293b" />
    </g>
    <!-- Animated Hammer + Sparks -->
    <g class="hammer px">
      <rect x="556" y="370" width="16" height="3" fill="#78350f" />
      <rect x="552" y="366" width="7" height="10" fill="#94a3b8" />
    </g>
    <g class="spark px">
      <rect x="558" y="376" width="3" height="3" fill="#fef08a" />
      <rect x="552" y="372" width="3" height="3" fill="#fb923c" />
      <rect x="562" y="370" width="2" height="2" fill="#ffffff" />
    </g>

    <!-- BUILDING 4: GIANT PIXEL WINDMILL & WHEAT FARM (x=745, y=248) -->
    <g class="px" transform="translate(745, 248)">
      <!-- Windmill Tower -->
      <polygon points="22,36 66,36 76,144 12,144" fill="#e2e8f0" />
      <polygon points="26,36 62,36 70,144 18,144" fill="#f8fafc" />
      <polygon points="16,38 44,12 72,38" fill="#1d4ed8" />
      <rect x="16" y="36" width="56" height="5" fill="#1e3a8a" />
      <rect x="35" y="114" width="18" height="30" fill="#78350f" />
      <rect x="37" y="70" width="14" height="16" fill="{win_color}">{win_anim}</rect>
      <!-- Rotating Windmill Blades -->
      <g transform="translate(44, 48)">
        <g>
          <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{windmill_dur}" repeatCount="indefinite" />
          <rect x="-4" y="-58" width="8" height="116" fill="#78350f" />
          <rect x="-58" y="-4" width="116" height="8" fill="#78350f" />
          <rect x="4" y="-56" width="14" height="44" fill="#fef3c7" opacity="0.92" />
          <rect x="-18" y="12" width="14" height="44" fill="#fef3c7" opacity="0.92" />
          <rect x="12" y="4" width="44" height="14" fill="#fef3c7" opacity="0.92" />
          <rect x="-56" y="-18" width="44" height="14" fill="#fef3c7" opacity="0.92" />
          <rect x="-6" y="-6" width="12" height="12" fill="#451a03" />
          <rect x="-3" y="-3" width="6" height="6" fill="#f59e0b" />
        </g>
      </g>
      <!-- Golden Wheat Patch beside Windmill -->
      <rect x="86" y="124" width="76" height="20" fill="#713f12" />
      <rect x="90" y="116" width="6" height="12" fill="#eab308" />
      <rect x="102" y="114" width="6" height="14" fill="#facc15" />
      <rect x="114" y="116" width="6" height="12" fill="#eab308" />
      <rect x="126" y="113" width="6" height="15" fill="#facc15" />
      <rect x="138" y="116" width="6" height="12" fill="#eab308" />
      <rect x="150" y="114" width="6" height="14" fill="#facc15" />
    </g>

    <!-- FARMER NPC TENDING WHEAT -->
    <g class="farmer-walk px">
      <g class="bob" transform="translate(0, 368)">
        <rect x="2" y="2" width="14" height="4" fill="#facc15" />
        <rect x="5" y="0" width="8" height="3" fill="#eab308" />
        <rect x="5" y="6" width="8" height="7" fill="#fed7aa" />
        <rect x="4" y="13" width="10" height="10" fill="#16a34a" />
        <rect x="5" y="23" width="3" height="6" fill="#78350f" />
        <rect x="10" y="23" width="3" height="6" fill="#78350f" />
      </g>
    </g>

    <!-- BUILDING 5: RUA-BOT ARCANE TOWER (x=980, y=224) -->
    <g class="px" transform="translate(980, 224)">
      <!-- Levitating Crystal Orb -->
      <g>
        <animateTransform attributeName="transform" type="translate" values="0,0; 0,-9; 0,0" dur="2.6s" repeatCount="indefinite" />
        <circle cx="48" cy="-12" r="32" fill="url(#crystalGlow)" />
        <polygon points="48,-30 60,-12 48,6 36,-12" fill="#38bdf8" />
        <polygon points="48,-24 55,-12 48,0 41,-12" fill="#e0f2fe" />
      </g>
      <!-- Pointed Magic Spire -->
      <polygon points="10,60 48,4 86,60" fill="#4c1d95" />
      <polygon points="18,60 48,14 78,60" fill="#6d28d9" />
      <rect x="8" y="58" width="80" height="6" fill="#3b0764" />
      <!-- Stone Tower -->
      <rect x="18" y="64" width="60" height="104" fill="#475569" />
      <rect x="24" y="64" width="48" height="104" fill="#64748b" />
      <rect x="26" y="76" width="14" height="6" fill="#475569" />
      <rect x="52" y="98" width="14" height="6" fill="#475569" />
      <rect x="28" y="126" width="14" height="6" fill="#475569" />
      <!-- Glowing Arcane Window -->
      <rect x="38" y="88" width="20" height="28" fill="#1e1b4b" />
      <rect x="41" y="91" width="14" height="22" fill="#38bdf8">
        <animate attributeName="opacity" values="0.7;1;0.7" dur="2s" repeatCount="indefinite" />
      </rect>
      <!-- Tower Door -->
      <rect x="36" y="138" width="24" height="30" fill="#3b0764" />
      <rect x="40" y="142" width="16" height="26" fill="#581c87" />
      <text x="27" y="132" class="sign-txt">RUA-BOT</text>
    </g>

    <!-- 4. STREETLAMPS & MAIN COBBLESTONE VILLAGE ROAD -->
    {lamps}

    <g class="px">
      <rect x="0" y="396" width="1200" height="36" fill="#8c6745" />
      <rect x="0" y="396" width="1200" height="4" fill="#a67f58" />
      <rect x="0" y="428" width="1200" height="4" fill="#6e4f32" />
      <rect x="45" y="405" width="20" height="6" fill="#a67f58" />
      <rect x="165" y="414" width="22" height="6" fill="#785636" />
      <rect x="310" y="404" width="18" height="6" fill="#a67f58" />
      <rect x="455" y="416" width="24" height="6" fill="#785636" />
      <rect x="640" y="406" width="20" height="6" fill="#a67f58" />
      <rect x="815" y="415" width="22" height="6" fill="#785636" />
      <rect x="1010" y="405" width="20" height="6" fill="#a67f58" />
    </g>

    <!-- WALKING NPC 1: TANPPHAT (DEV HERO) -->
    <g class="hero-walk px">
      <g class="bob" transform="translate(0, 382)">
        <ellipse cx="10" cy="34" rx="9" ry="3" fill="#000000" opacity="0.32" />
        <rect x="0" y="14" width="5" height="12" fill="#7c3aed" />
        <rect x="5" y="25" width="4" height="8" fill="#1e293b" />
        <rect x="11" y="25" width="4" height="8" fill="#1e293b" />
        <rect x="4" y="13" width="12" height="12" fill="#0ea5e9" />
        <rect x="6" y="15" width="8" height="6" fill="#38bdf8" />
        <rect x="5" y="3" width="10" height="10" fill="#fed7aa" />
        <rect x="4" y="1" width="12" height="4" fill="#0f172a" />
        <rect x="11" y="7" width="2" height="2" fill="#0f172a" />
      </g>
    </g>

    <!-- WALKING NPC 2: VILLAGE GUARD / TRAVELER -->
    <g class="guard-walk px">
      <g class="bob" transform="translate(0, 384)">
        <ellipse cx="9" cy="32" rx="8" ry="3" fill="#000000" opacity="0.3" />
        <rect x="5" y="24" width="3" height="7" fill="#334155" />
        <rect x="10" y="24" width="3" height="7" fill="#334155" />
        <rect x="4" y="12" width="10" height="12" fill="#e11d48" />
        <rect x="5" y="3" width="8" height="9" fill="#fed7aa" />
        <rect x="4" y="1" width="10" height="4" fill="#64748b" />
        <rect x="10" y="6" width="2" height="2" fill="#0f172a" />
      </g>
    </g>

    <!-- 5. FOREGROUND RIVER, BRIDGE, DOCK & CAMPFIRE MEADOW -->
    <g class="px">
      <!-- Riverbank -->
      <path d="M0,492 Q300,468 600,492 T1200,486 L1200,582 Q900,598 600,578 T0,586 Z" fill="{p['water_dark']}" />
      <path d="M0,502 Q300,480 600,502 T1200,496 L1200,570 Q900,584 600,566 T0,574 Z" fill="{p['water_mid']}" />

      <!-- Flowing Water Streaks -->
      <g fill="{p['water_hl']}" opacity="0.72">
        <rect x="40" y="518" width="36" height="3">
          <animate attributeName="x" values="-40;1220" dur="8s" repeatCount="indefinite" />
        </rect>
        <rect x="280" y="544" width="44" height="3">
          <animate attributeName="x" values="-60;1220" dur="10s" begin="-3s" repeatCount="indefinite" />
        </rect>
        <rect x="640" y="526" width="32" height="3">
          <animate attributeName="x" values="-40;1220" dur="7.5s" begin="-5s" repeatCount="indefinite" />
        </rect>
        <rect x="920" y="552" width="48" height="3">
          <animate attributeName="x" values="-60;1220" dur="9.5s" begin="-2s" repeatCount="indefinite" />
        </rect>
      </g>

      <!-- Jumping Pixel Fish -->
      <g class="fish-jump" transform="translate(760, 528)">
        <rect x="0" y="0" width="10" height="6" fill="#fb923c" />
        <rect x="10" y="2" width="4" height="2" fill="#fdba74" />
        <rect x="-4" y="1" width="4" height="4" fill="#ea580c" />
        <rect x="7" y="1" width="2" height="2" fill="#0f172a" />
      </g>
    </g>

    <!-- WOODEN FISHING DOCK + FISHERMAN NPC (x=320, y=452) -->
    <g class="px" transform="translate(320, 452)">
      <!-- Dock planks & posts -->
      <rect x="0" y="26" width="76" height="14" fill="#78350f" />
      <rect x="0" y="26" width="76" height="3" fill="#92400e" />
      <rect x="6" y="40" width="6" height="24" fill="#451a03" />
      <rect x="64" y="40" width="6" height="24" fill="#451a03" />
      <!-- Sitting Fisherman NPC -->
      <rect x="44" y="4" width="14" height="4" fill="#eab308" />
      <rect x="47" y="8" width="8" height="7" fill="#fed7aa" />
      <rect x="46" y="15" width="10" height="11" fill="#0284c7" />
      <rect x="52" y="26" width="4" height="8" fill="#1e293b" />
      <!-- Fishing rod & bobbing line -->
      <line x1="56" y1="18" x2="94" y2="6" stroke="#92400e" stroke-width="2.5" />
      <line x1="94" y1="6" x2="94" y2="62" stroke="#e2e8f0" stroke-width="1" opacity="0.8" />
      <rect x="92" y="60" width="5" height="5" fill="#ef4444">
        <animate attributeName="y" values="59;63;59" dur="1.8s" repeatCount="indefinite" />
      </rect>
    </g>

    <!-- RIVERSIDE CAMPFIRE & RESTING CAMPER (x=140, y=446) -->
    <circle cx="152" cy="462" r="34" fill="url(#fireGlow)" />
    <g class="px" transform="translate(140, 450)">
      <rect x="2" y="18" width="20" height="5" fill="#78350f" />
      <rect x="6" y="15" width="12" height="5" fill="#451a03" />
      <g class="flame1" style="transform-origin: 12px 18px;">
        <rect x="6" y="6" width="12" height="12" fill="#f97316" />
        <rect x="9" y="2" width="6" height="6" fill="#fb923c" />
      </g>
      <g class="flame2" style="transform-origin: 12px 18px;">
        <rect x="9" y="9" width="6" height="8" fill="#facc15" />
        <rect x="11" y="6" width="2" height="4" fill="#fef08a" />
      </g>
    </g>

    <!-- FOREGROUND FLOWERS -->
    <g class="px">
      <rect x="58" y="596" width="5" height="5" fill="#facc15" />
      <rect x="210" y="602" width="5" height="5" fill="#f472b6" />
      <rect x="440" y="598" width="5" height="5" fill="#38bdf8" />
      <rect x="720" y="600" width="5" height="5" fill="#facc15" />
      <rect x="935" y="596" width="5" height="5" fill="#f472b6" />
      <rect x="1115" y="602" width="5" height="5" fill="#38bdf8" />
    </g>

    <!-- FIREFLIES / BUTTERFLIES / LEAVES / RAIN -->
    {build_fireflies_or_butterflies(p)}
    {build_leaves(weather)}
    {build_rain(weather)}

    <!-- 6. RETRO RPG HUD OVERLAY (TOP-LEFT & TOP-RIGHT) -->
    <g transform="translate(22, 20)">
      <rect x="0" y="0" width="356" height="54" rx="10" fill="#0f172a" fill-opacity="0.78" stroke="#38bdf8" stroke-opacity="0.55" stroke-width="1.5" />
      <circle cx="18" cy="20" r="4.2" fill="#22c55e">
        <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite" />
      </circle>
      <text x="31" y="24" class="hud-title">TANPPHAT&apos;S 2D WORLD  •  LV.99</text>
      <text x="31" y="42" class="hud-sub">Python • JS • Bot • Web/CRM • rua-bot</text>
    </g>

    <g transform="translate(918, 20)">
      <rect x="0" y="0" width="260" height="54" rx="10" fill="#0f172a" fill-opacity="0.78" stroke="#c084fc" stroke-opacity="0.55" stroke-width="1.5" />
      <text x="16" y="24" class="hud-title">{p['phase_icon']} {time_str} ICT  •  {p['phase_label']}</text>
      <text x="16" y="42" class="hud-sub">{weather_icon} {weather}  •  {date_str} (LIVE)</text>
    </g>

    <!-- Subtle World Frame -->
    <rect x="0.75" y="0.75" width="{WIDTH-1.5}" height="{HEIGHT-1.5}" rx="18" fill="none" stroke="#38bdf8" stroke-opacity="0.28" stroke-width="1.5" />
  </g>
</svg>
"""
    return svg


def main():
    now = get_vietnam_now()
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "world.svg")
    svg_content = generate_svg(now)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"Generated {out_path} for {now.strftime('%Y-%m-%d %H:%M ICT')} ({get_phase(now.hour)}, {get_weather(now)})")


if __name__ == "__main__":
    main()
