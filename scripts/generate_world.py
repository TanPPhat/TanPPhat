#!/usr/bin/env python3
"""
Generates a high-detail, richly shaded Top-Down 3/4 Stardew Valley-style living 2D world
(900x1080) with real-time Vietnam (UTC+7) day/night lighting, volumetric lamp glows,
stone fountain, animated sprinkler, layered foliage, detailed buildings, and expressive
lifelike NPCs (with swinging limbs, emotes, speech bubbles, and natural idle animations).
"""

import datetime
import os
import random

WIDTH = 900
HEIGHT = 1080


def get_vietnam_now():
    tz_vn = datetime.timezone(datetime.timedelta(hours=7))
    return datetime.datetime.now(tz_vn)


def get_phase(hour: int) -> str:
    if 5 <= hour < 8:
        return "MORNING"
    if 8 <= hour < 17:
        return "DAY"
    if 17 <= hour < 19:
        return "EVENING"
    return "NIGHT"


def get_weather(now: datetime.datetime) -> str:
    seed = now.year * 100000 + now.timetuple().tm_yday * 10 + (now.hour // 3)
    rng = random.Random(seed)
    r = rng.random()
    if r < 0.62:
        return "SUNNY"
    if r < 0.84:
        return "PETALS"
    return "RAINY"


def get_season(month: int) -> str:
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    if month in (9, 10, 11):
        return "Fall"
    return "Winter"


def build_tree(x: int, y: int, variant: int = 0) -> str:
    """Lush layered Stardew-style oak/maple tree with depth, bark, and sunlit rim."""
    if variant == 0:
        c_deep, c_mid, c_hi, c_rim = "#163d24", "#266335", "#3f8c49", "#72c466"
    elif variant == 1:
        c_deep, c_mid, c_hi, c_rim = "#184231", "#236143", "#388a5d", "#63bd83"
    else:
        # Cozy autumn/blossom accent tree
        c_deep, c_mid, c_hi, c_rim = "#6b213a", "#a33357", "#d95b80", "#f9a8c4"

    return f"""
    <g transform="translate({x},{y})">
      <ellipse cx="26" cy="60" rx="26" ry="9" fill="#0b2414" opacity="0.28" />
      <!-- Textured trunk & roots -->
      <path d="M20,38 Q18,52 15,60 L37,60 Q34,52 32,38 Z" fill="#5c341f" />
      <path d="M22,38 L21,58 L27,58 L27,38 Z" fill="#7c4a2b" />
      <!-- Deep occlusion canopy -->
      <circle cx="14" cy="30" r="14" fill="{c_deep}" />
      <circle cx="38" cy="30" r="14" fill="{c_deep}" />
      <circle cx="26" cy="33" r="15" fill="{c_deep}" />
      <!-- Mid foliage clusters -->
      <circle cx="13" cy="24" r="13" fill="{c_mid}" />
      <circle cx="39" cy="24" r="13" fill="{c_mid}" />
      <circle cx="26" cy="18" r="16" fill="{c_mid}" />
      <circle cx="26" cy="28" r="14" fill="{c_mid}" />
      <!-- Sunlit upper clusters -->
      <circle cx="18" cy="16" r="10" fill="{c_hi}" />
      <circle cx="33" cy="18" r="9" fill="{c_hi}" />
      <circle cx="24" cy="11" r="10" fill="{c_hi}" />
      <!-- Rim highlights -->
      <ellipse cx="19" cy="11" rx="6" ry="3.5" fill="{c_rim}" opacity="0.85" />
      <ellipse cx="32" cy="14" rx="4.5" ry="2.5" fill="{c_rim}" opacity="0.65" />
    </g>"""


def build_crop_patch(x: int, y: int, crop_type: str) -> str:
    """Detailed tilled soil bed with organic furrowed crops."""
    cells = [
        '<rect x="-4" y="-4" width="104" height="80" rx="6" fill="#593319" opacity="0.45" />'
    ]
    for row in range(3):
        for col in range(4):
            cx = col * 24
            cy = row * 24
            # Tilled rounded dirt tile
            cells.append(f'<rect x="{cx}" y="{cy}" width="22" height="22" rx="4" fill="#6b3c1f" />')
            cells.append(f'<rect x="{cx+2}" y="{cy+2}" width="18" height="17" rx="3" fill="#8c522c" />')
            cells.append(f'<rect x="{cx+3}" y="{cy+6}" width="16" height="2" rx="1" fill="#5c3318" opacity="0.7" />')
            cells.append(f'<rect x="{cx+3}" y="{cy+13}" width="16" height="2" rx="1" fill="#5c3318" opacity="0.7" />')

            if crop_type == "parsnip":
                cells.append(f'<ellipse cx="{cx+11}" cy="{cy+14}" rx="4" ry="5" fill="#fef3c7" />')
                cells.append(f'<path d="M{cx+11},{cy+11} Q{cx+5},{cy+3} {cx+7},{cy+1} Q{cx+11},{cy+6} {cx+11},{cy+11} Z" fill="#16a34a" />')
                cells.append(f'<path d="M{cx+11},{cy+11} Q{cx+17},{cy+3} {cx+15},{cy+1} Q{cx+11},{cy+6} {cx+11},{cy+11} Z" fill="#4ade80" />')
            elif crop_type == "strawberry":
                cells.append(f'<circle cx="{cx+11}" cy="{cy+9}" r="7" fill="#15803d" />')
                cells.append(f'<circle cx="{cx+9}" cy="{cy+6}" r="5" fill="#22c55e" />')
                cells.append(f'<circle cx="{cx+8}" cy="{cy+12}" r="3" fill="#ef4444" />')
                cells.append(f'<circle cx="{cx+14}" cy="{cy+11}" r="2.8" fill="#dc2626" />')
                cells.append(f'<circle cx="{cx+7.5}" cy="{cy+11}" r="0.7" fill="#fef08a" />')
            elif crop_type == "pumpkin":
                cells.append(f'<ellipse cx="{cx+11}" cy="{cy+12}" rx="8" ry="6.5" fill="#c2410c" />')
                cells.append(f'<ellipse cx="{cx+11}" cy="{cy+12}" rx="6" ry="6" fill="#f97316" />')
                cells.append(f'<ellipse cx="{cx+11}" cy="{cy+12}" rx="2.8" ry="6" fill="#fb923c" />')
                cells.append(f'<rect x="{cx+10}" y="{cy+4}" width="2.5" height="4" rx="1" fill="#16a34a" />')
            elif crop_type == "sunflower":
                cells.append(f'<rect x="{cx+10}" y="{cy+10}" width="2.5" height="9" fill="#15803d" />')
                cells.append(f'<ellipse cx="{cx+7}" cy="{cy+14}" rx="3.5" ry="2" fill="#22c55e" />')
                cells.append(f'<circle cx="{cx+11}" cy="{cy+7}" r="6" fill="#facc15" />')
                cells.append(f'<circle cx="{cx+11}" cy="{cy+7}" r="3.4" fill="#78350f" />')
                cells.append(f'<circle cx="{cx+10}" cy="{cy+6}" r="1" fill="#d97706" />')
    return f'<g transform="translate({x},{y})">{"".join(cells)}</g>'


def build_lamp(x: int, y: int, lights_on: bool) -> str:
    glass = "#fef08a" if lights_on else "#cbd5e1"
    return f"""
    <g transform="translate({x},{y})">
      <ellipse cx="8" cy="40" rx="8" ry="3" fill="#0f172a" opacity="0.28" />
      <rect x="6" y="13" width="4" height="27" fill="#334155" />
      <rect x="7" y="13" width="1.5" height="27" fill="#64748b" />
      <rect x="2" y="36" width="12" height="5" rx="1.5" fill="#1e293b" />
      <!-- Lantern head -->
      <path d="M1,5 L8,0 L15,5 Z" fill="#1e293b" />
      <rect x="3" y="5" width="10" height="9" rx="2" fill="{glass}" stroke="#1e293b" stroke-width="1.5" />
    </g>"""


def build_weather_fx(weather: str, phase: str) -> str:
    rng = random.Random(99)
    if weather == "RAINY":
        drops = []
        for i in range(75):
            rx = rng.randint(10, WIDTH - 10)
            ry = rng.randint(-150, HEIGHT - 80)
            dur = round(rng.uniform(0.8, 1.35), 2)
            delay = round(rng.uniform(0.0, 1.4), 2)
            drops.append(
                f'<line x1="{rx}" y1="{ry}" x2="{rx-6}" y2="{ry+16}" stroke="#bae6fd" stroke-width="1.5" stroke-linecap="round" opacity="0.52">'
                f'<animateTransform attributeName="transform" type="translate" values="0,0; -48,380" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
                f'</line>'
            )
        # Water puddle ripples on river
        ripples = []
        for i in range(6):
            px = 90 + i * 135
            py = 830 + (i % 3) * 22
            ripples.append(
                f'<ellipse cx="{px}" cy="{py}" rx="4" ry="2" fill="none" stroke="#e0f2fe" stroke-width="1.2">'
                f'<animate attributeName="rx" values="2;16" dur="1.6s" begin="{i*0.3}s" repeatCount="indefinite" />'
                f'<animate attributeName="ry" values="1;6" dur="1.6s" begin="{i*0.3}s" repeatCount="indefinite" />'
                f'<animate attributeName="opacity" values="0.8;0" dur="1.6s" begin="{i*0.3}s" repeatCount="indefinite" />'
                f'</ellipse>'
            )
        return f'<g>{"".join(drops)}{"".join(ripples)}</g>'

    if weather == "PETALS":
        petals = []
        cols = ["#fbcfe8", "#f9a8d4", "#f472b6", "#fde68a"]
        for i in range(26):
            py = rng.randint(60, HEIGHT - 60)
            dur = round(rng.uniform(8.0, 14.0), 1)
            delay = round(rng.uniform(0.0, 8.0), 1)
            c = cols[i % len(cols)]
            petals.append(
                f'<ellipse cx="-14" cy="{py}" rx="4" ry="2.2" fill="{c}" opacity="0.9">'
                f'<animate attributeName="cx" values="-14;{WIDTH+20}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
                f'<animate attributeName="cy" values="{py};{py+34};{py-10};{py+28}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
                f'</ellipse>'
            )
        return f'<g>{"".join(petals)}</g>'

    if phase in ("EVENING", "NIGHT"):
        coords = [
            (95, 290), (260, 420), (410, 560), (540, 310), (740, 480),
            (180, 740), (390, 890), (620, 770), (810, 680), (140, 960),
            (510, 990), (760, 940),
        ]
        items = [
            f'<circle class="ff{(i%4)+1}" cx="{fx}" cy="{fy}" r="2.6" fill="#d9f99d" filter="url(#softGlow)" />'
            for i, (fx, fy) in enumerate(coords)
        ]
        return f'<g>{"".join(items)}</g>'

    bcoords = [(160, 440, "#f472b6"), (350, 520, "#facc15"), (640, 410, "#38bdf8"), (260, 730, "#fb923c"), (710, 690, "#f472b6")]
    items = []
    for i, (bx, by, col) in enumerate(bcoords):
        items.append(
            f'<g class="ff{(i%4)+1}">'
            f'<ellipse cx="{bx}" cy="{by}" rx="3.5" ry="2.5" fill="{col}" />'
            f'<ellipse cx="{bx+5}" cy="{by}" rx="3.5" ry="2.5" fill="{col}" />'
            f'<rect x="{bx+2}" y="{by-2}" width="1.5" height="4" fill="#1e293b" />'
            f'</g>'
        )
    return f'<g>{"".join(items)}</g>'


def build_chicken(x: int, y: int, body_col: str, shade_col: str, cls: str) -> str:
    return f"""
    <g class="{cls}" transform="translate({x},{y})">
      <ellipse cx="9" cy="18" rx="8" ry="3" fill="#000000" opacity="0.2" />
      <!-- Legs -->
      <line x1="6" y1="14" x2="6" y2="18" stroke="#d97706" stroke-width="1.5" />
      <line x1="12" y1="14" x2="12" y2="18" stroke="#d97706" stroke-width="1.5" />
      <!-- Plump body -->
      <ellipse cx="9" cy="10" rx="8.5" ry="6.5" fill="{body_col}" />
      <path d="M5,11 Q9,14 14,10" fill="none" stroke="{shade_col}" stroke-width="1.5" />
      <!-- Head & bobbing peck -->
      <g class="peck">
        <circle cx="14" cy="4" r="4.5" fill="{body_col}" />
        <circle cx="14.5" cy="-1" r="2" fill="#ef4444" />
        <circle cx="16.5" cy="-0.5" r="1.5" fill="#dc2626" />
        <polygon points="18,3 22,4.5 18,6" fill="#f59e0b" />
        <circle cx="15.5" cy="3.5" r="0.9" fill="#0f172a" />
      </g>
    </g>"""


def generate_svg(now: datetime.datetime) -> str:
    phase = get_phase(now.hour)
    weather = get_weather(now)
    season = get_season(now.month)
    lights_on = phase in ("EVENING", "NIGHT")
    time_12 = now.strftime("%I:%M %p").lstrip("0")
    day_abbr = now.strftime("%a.")
    day_num = now.day

    overlay_map = {
        "MORNING": ("#fde68a", "0.09"),
        "DAY": ("#ffffff", "0.0"),
        "EVENING": ("#9a3412", "0.26"),
        "NIGHT": ("#060926", "0.56"),
    }
    ov_color, ov_op = overlay_map[phase]
    if weather == "RAINY" and phase == "DAY":
        ov_color, ov_op = "#1e3a5f", "0.22"

    win_col = "url(#winWarm)" if lights_on else "url(#winDay)"
    weather_icon = {"SUNNY": "☀", "PETALS": "🌸", "RAINY": "🌧"}[weather]
    phase_icon = {"MORNING": "🌅", "DAY": "☀", "EVENING": "🌇", "NIGHT": "🌙"}[phase]

    # Lush border trees (mixing lush green + accent blossom trees for beauty)
    border_trees = (
        build_tree(8, 14, 0) + build_tree(58, 4, 1) + build_tree(116, 12, 2)
        + build_tree(176, 6, 0) + build_tree(236, 12, 1) + build_tree(298, 4, 0)
        + build_tree(358, 12, 1) + build_tree(418, 6, 2) + build_tree(478, 12, 0)
        + build_tree(538, 4, 1) + build_tree(598, 12, 0) + build_tree(658, 6, 1)
        + build_tree(4, 252, 1) + build_tree(4, 520, 0) + build_tree(6, 646, 2)
        + build_tree(842, 260, 0) + build_tree(844, 580, 1) + build_tree(840, 956, 0)
        + build_tree(14, 968, 0) + build_tree(78, 982, 2) + build_tree(776, 976, 1)
    )

    lamps = (
        build_lamp(256, 318, lights_on)
        + build_lamp(554, 318, lights_on)
        + build_lamp(554, 650, lights_on)
        + build_lamp(374, 736, lights_on)
        + build_lamp(526, 736, lights_on)
    )

    night_lights = ""
    if lights_on:
        night_lights = """
        <g>
          <circle cx="148" cy="218" r="64" fill="url(#warmGlow)" />
          <circle cx="256" cy="218" r="64" fill="url(#warmGlow)" />
          <circle cx="508" cy="206" r="78" fill="url(#greenhouseGlow)" />
          <circle cx="770" cy="186" r="78" fill="url(#arcaneGlow)" />
          <circle cx="672" cy="588" r="56" fill="url(#warmGlow)" />
          <circle cx="776" cy="588" r="66" fill="url(#fireGlow)" />
          <circle cx="236" cy="952" r="74" fill="url(#fireGlow)" />
          <circle cx="264" cy="328" r="54" fill="url(#warmGlow)" />
          <circle cx="562" cy="328" r="54" fill="url(#warmGlow)" />
          <circle cx="562" cy="660" r="54" fill="url(#warmGlow)" />
          <circle cx="382" cy="746" r="54" fill="url(#warmGlow)" />
          <circle cx="534" cy="746" r="54" fill="url(#warmGlow)" />
        </g>"""

    # Grass texture & wildflowers
    rng_g = random.Random(2026)
    grass_details = []
    for _ in range(110):
        gx = rng_g.randint(24, WIDTH - 24)
        gy = rng_g.randint(92, HEIGHT - 24)
        if 782 <= gy <= 908:
            continue
        grass_details.append(
            f'<path d="M{gx},{gy} l-2,-4 M{gx+2},{gy} l0,-5 M{gx+4},{gy} l2,-4" '
            f'stroke="#3d8740" stroke-width="1.3" stroke-linecap="round" opacity="0.65" />'
        )
    flower_cols = ["#facc15", "#f472b6", "#ffffff", "#60a5fa", "#fb923c"]
    for i in range(32):
        fx = rng_g.randint(44, WIDTH - 44)
        fy = rng_g.randint(112, HEIGHT - 34)
        if 778 <= fy <= 912 or (72 <= fx <= 510 and 385 <= fy <= 655):
            continue
        fc = flower_cols[i % len(flower_cols)]
        grass_details.append(f'<circle cx="{fx}" cy="{fy}" r="3.2" fill="{fc}" />')
        grass_details.append(f'<circle cx="{fx}" cy="{fy}" r="1.4" fill="#fef08a" />')

    # Stepping pebbles along dirt roads
    pebbles = []
    for i in range(42):
        px = rng_g.randint(80, 810)
        py = rng_g.choice([rng_g.randint(334, 366), rng_g.randint(682, 712)])
        pebbles.append(f'<ellipse cx="{px}" cy="{py}" rx="6" ry="3.5" fill="#e6c391" opacity="0.6" />')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="TanPPhat Stardew Valley High-Detail Living 2D World">
  <defs>
    <linearGradient id="grassBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#69bd5c" />
      <stop offset="50%" stop-color="#56ad50" />
      <stop offset="100%" stop-color="#489948" />
    </linearGradient>

    <linearGradient id="dirtGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#dfb178" />
      <stop offset="50%" stop-color="#cf9b61" />
      <stop offset="100%" stop-color="#bf8a52" />
    </linearGradient>

    <linearGradient id="waterGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0369a1" />
      <stop offset="28%" stop-color="#0ea5e9" />
      <stop offset="72%" stop-color="#38bdf8" />
      <stop offset="100%" stop-color="#0284c7" />
    </linearGradient>

    <linearGradient id="roofRed" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#dc2626" />
      <stop offset="65%" stop-color="#b91c1c" />
      <stop offset="100%" stop-color="#7f1d1d" />
    </linearGradient>

    <linearGradient id="towerRoof" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7c3aed" />
      <stop offset="55%" stop-color="#5b21b6" />
      <stop offset="100%" stop-color="#2e1065" />
    </linearGradient>

    <linearGradient id="glassSheen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.92" />
      <stop offset="48%" stop-color="#7dd3fc" stop-opacity="0.72" />
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.85" />
    </linearGradient>

    <linearGradient id="winWarm" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fef08a" />
      <stop offset="100%" stop-color="#f59e0b" />
    </linearGradient>

    <linearGradient id="winDay" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e0f2fe" />
      <stop offset="100%" stop-color="#38bdf8" />
    </linearGradient>

    <radialGradient id="warmGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.68" />
      <stop offset="50%" stop-color="#f59e0b" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="fireGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fb923c" stop-opacity="0.82" />
      <stop offset="50%" stop-color="#ea580c" stop-opacity="0.26" />
      <stop offset="100%" stop-color="#ea580c" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="arcaneGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.82" />
      <stop offset="52%" stop-color="#818cf8" stop-opacity="0.28" />
      <stop offset="100%" stop-color="#818cf8" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="greenhouseGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#86efac" stop-opacity="0.58" />
      <stop offset="60%" stop-color="#22c55e" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#22c55e" stop-opacity="0" />
    </radialGradient>

    <filter id="softGlow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.5" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>

    <clipPath id="mapClip">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="18" />
    </clipPath>
  </defs>

  <style>
    .smoke1 {{ animation: rise 3.6s ease-out infinite; }}
    .smoke2 {{ animation: rise 3.6s ease-out infinite 1.2s; }}
    .smoke3 {{ animation: rise 3.6s ease-out infinite 2.4s; }}
    .breathe {{ animation: idleBreath 2.6s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom center; }}
    .bob {{ animation: bobStep 0.42s ease-in-out infinite alternate; }}
    .armL {{ animation: swingA 0.42s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: top center; }}
    .armR {{ animation: swingB 0.42s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: top center; }}
    .legL {{ animation: swingB 0.42s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: top center; }}
    .legR {{ animation: swingA 0.42s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: top center; }}
    .hero-patrol {{ animation: heroLoop 28s linear infinite; }}
    .villager1 {{ animation: townWalkA 16s linear infinite; }}
    .villager2 {{ animation: townWalkB 18s linear infinite; }}
    .chick1 {{ animation: wanderA 8s ease-in-out infinite; }}
    .chick2 {{ animation: wanderB 10s ease-in-out infinite 1.3s; }}
    .chick3 {{ animation: wanderC 9s ease-in-out infinite 2.4s; }}
    .peck {{ animation: peckDip 2.8s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom left; }}
    .cat-tail {{ animation: wag 1.7s ease-in-out infinite; transform-box: fill-box; transform-origin: left center; }}
    .flame1 {{ animation: flicker 0.5s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: bottom center; }}
    .flame2 {{ animation: flicker 0.36s ease-in-out infinite alternate 0.16s; transform-box: fill-box; transform-origin: bottom center; }}
    .hammer {{ animation: strike 1.15s ease-in-out infinite; transform-origin: 742px 588px; }}
    .spark {{ animation: popSpark 1.15s ease-out infinite 0.46s; }}
    .emote1 {{ animation: emotePop 7s ease-in-out infinite; }}
    .emote2 {{ animation: emotePop 8.5s ease-in-out infinite 2.5s; }}
    .emote3 {{ animation: emotePop 9.5s ease-in-out infinite 4.2s; }}
    .ff1 {{ animation: floatA 5.4s ease-in-out infinite; }}
    .ff2 {{ animation: floatB 6.8s ease-in-out infinite 1.1s; }}
    .ff3 {{ animation: floatA 4.9s ease-in-out infinite 2.3s; }}
    .ff4 {{ animation: floatB 6.1s ease-in-out infinite 0.6s; }}
    .fish-jump {{ animation: jumpFish 8s ease-in-out infinite 1.4s; }}
    .hud-main {{
      font-family: "JetBrains Mono", Consolas, monospace;
      font-weight: 800;
      font-size: 13px;
      fill: #451a03;
    }}
    .hud-gold {{
      font-family: "JetBrains Mono", Consolas, monospace;
      font-weight: 800;
      font-size: 13px;
      fill: #92400e;
    }}
    .hud-tag {{
      font-family: "JetBrains Mono", Consolas, monospace;
      font-weight: 800;
      font-size: 12px;
      fill: #fef3c7;
    }}
    .sign {{
      font-family: "JetBrains Mono", Consolas, monospace;
      font-weight: 700;
      font-size: 9.5px;
      fill: #fef3c7;
    }}
    .bubble-txt {{
      font-family: "JetBrains Mono", Consolas, monospace;
      font-weight: 700;
      font-size: 9px;
      fill: #1e293b;
    }}
    @keyframes rise {{
      0% {{ transform: translate(0px, 0px) scale(0.75); opacity: 0.78; }}
      65% {{ transform: translate(12px, -28px) scale(1.25); opacity: 0.42; }}
      100% {{ transform: translate(22px, -54px) scale(1.65); opacity: 0; }}
    }}
    @keyframes idleBreath {{
      0%, 100% {{ transform: scaleY(1); }}
      50% {{ transform: scaleY(1.035); }}
    }}
    @keyframes bobStep {{
      0% {{ transform: translateY(0px); }}
      100% {{ transform: translateY(-2px); }}
    }}
    @keyframes swingA {{
      0% {{ transform: rotate(-22deg); }}
      100% {{ transform: rotate(22deg); }}
    }}
    @keyframes swingB {{
      0% {{ transform: rotate(22deg); }}
      100% {{ transform: rotate(-22deg); }}
    }}
    @keyframes heroLoop {{
      0%   {{ transform: translate(190px, 316px); }}
      18%  {{ transform: translate(556px, 316px); }}
      40%  {{ transform: translate(556px, 682px); }}
      55%  {{ transform: translate(446px, 682px); }}
      68%  {{ transform: translate(446px, 918px); }}
      80%  {{ transform: translate(446px, 682px); }}
      91%  {{ transform: translate(190px, 682px); }}
      100% {{ transform: translate(190px, 316px); }}
    }}
    @keyframes townWalkA {{
      0%, 100% {{ transform: translate(602px, 668px); }}
      48% {{ transform: translate(780px, 668px); }}
      50% {{ transform: translate(780px, 668px) scaleX(-1); }}
      98% {{ transform: translate(602px, 668px) scaleX(-1); }}
    }}
    @keyframes townWalkB {{
      0%, 100% {{ transform: translate(665px, 332px); }}
      48% {{ transform: translate(812px, 332px); }}
      50% {{ transform: translate(812px, 332px) scaleX(-1); }}
      98% {{ transform: translate(665px, 332px) scaleX(-1); }}
    }}
    @keyframes wanderA {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      45% {{ transform: translate(36px, 12px); }}
      75% {{ transform: translate(18px, -8px); }}
    }}
    @keyframes wanderB {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50% {{ transform: translate(-30px, 10px); }}
    }}
    @keyframes wanderC {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      40% {{ transform: translate(24px, -14px); }}
      80% {{ transform: translate(-12px, 6px); }}
    }}
    @keyframes peckDip {{
      0%, 72%, 100% {{ transform: rotate(0deg); }}
      82% {{ transform: rotate(28deg); }}
      90% {{ transform: rotate(10deg); }}
    }}
    @keyframes wag {{
      0%, 100% {{ transform: rotate(-18deg); }}
      50% {{ transform: rotate(24deg); }}
    }}
    @keyframes flicker {{
      0% {{ transform: scaleY(0.84) scaleX(0.95); opacity: 0.88; }}
      100% {{ transform: scaleY(1.16) scaleX(1.06); opacity: 1; }}
    }}
    @keyframes strike {{
      0%, 100% {{ transform: rotate(-34deg); }}
      42% {{ transform: rotate(20deg); }}
    }}
    @keyframes popSpark {{
      0%, 38% {{ opacity: 0; transform: translate(0px, 0px); }}
      52% {{ opacity: 1; transform: translate(-10px, -12px); }}
      85% {{ opacity: 0; transform: translate(-22px, 4px); }}
      100% {{ opacity: 0; }}
    }}
    @keyframes emotePop {{
      0%, 62%, 100% {{ opacity: 0; transform: translateY(4px) scale(0.8); }}
      70%, 88% {{ opacity: 1; transform: translateY(-4px) scale(1); }}
      95% {{ opacity: 0; transform: translateY(-10px) scale(0.9); }}
    }}
    @keyframes jumpFish {{
      0%, 74%, 100% {{ transform: translate(0px, 16px) rotate(-20deg); opacity: 0; }}
      82% {{ transform: translate(16px, -22px) rotate(10deg); opacity: 1; }}
      90% {{ transform: translate(34px, -24px) rotate(35deg); opacity: 1; }}
      97% {{ transform: translate(50px, 14px) rotate(60deg); opacity: 0; }}
    }}
    @keyframes floatA {{
      0%, 100% {{ transform: translate(0px, 0px); opacity: 0.28; }}
      40% {{ transform: translate(14px, -14px); opacity: 1; }}
      75% {{ transform: translate(-10px, -22px); opacity: 0.85; }}
    }}
    @keyframes floatB {{
      0%, 100% {{ transform: translate(0px, 0px); opacity: 0.22; }}
      45% {{ transform: translate(-16px, -14px); opacity: 1; }}
      80% {{ transform: translate(10px, -6px); opacity: 0.78; }}
    }}
  </style>

  <g clip-path="url(#mapClip)">
    <!-- 1. LUSH SHADED GRASS TERRAIN -->
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#grassBase)" />
    <rect x="0" y="0" width="{WIDTH}" height="96" fill="#2f6e39" />
    <ellipse cx="240" cy="480" rx="280" ry="185" fill="#74c963" opacity="0.32" />
    <ellipse cx="720" cy="520" rx="220" ry="160" fill="#469644" opacity="0.3" />
    <g>{"".join(grass_details)}</g>

    <!-- 2. ROUNDED DIRT & COBBLESTONE ROADS WITH EDGING -->
    <g>
      <!-- Soft road shadow border -->
      <rect x="62" y="324" width="782" height="52" rx="14" fill="#9c6f41" opacity="0.55" />
      <rect x="174" y="272" width="52" height="452" rx="14" fill="#9c6f41" opacity="0.55" />
      <rect x="536" y="258" width="52" height="466" rx="14" fill="#9c6f41" opacity="0.55" />
      <rect x="174" y="672" width="648" height="50" rx="14" fill="#9c6f41" opacity="0.55" />
      <rect x="424" y="714" width="60" height="278" rx="14" fill="#9c6f41" opacity="0.55" />

      <!-- Dirt gradient fill -->
      <rect x="66" y="328" width="774" height="44" rx="12" fill="url(#dirtGrad)" />
      <rect x="178" y="276" width="44" height="444" rx="12" fill="url(#dirtGrad)" />
      <rect x="540" y="262" width="44" height="458" rx="12" fill="url(#dirtGrad)" />
      <rect x="178" y="676" width="640" height="42" rx="12" fill="url(#dirtGrad)" />
      <rect x="428" y="718" width="52" height="270" rx="12" fill="url(#dirtGrad)" />
      {"".join(pebbles)}
    </g>

    <!-- 3. NORTH-WEST: DETAILED STARDEW FARMHOUSE (x=86, y=104) -->
    <g transform="translate(86, 104)">
      <ellipse cx="118" cy="176" rx="116" ry="14" fill="#0f2b16" opacity="0.3" />
      <!-- Rising chimney smoke -->
      <circle class="smoke1" cx="186" cy="4" r="7" fill="#f1f5f9" />
      <circle class="smoke2" cx="189" cy="4" r="6" fill="#cbd5e1" />
      <circle class="smoke3" cx="183" cy="4" r="8" fill="#ffffff" />
      <!-- Stone Chimney -->
      <rect x="174" y="6" width="24" height="48" rx="2" fill="#64748b" />
      <rect x="170" y="4" width="32" height="7" rx="2" fill="#475569" />
      <rect x="176" y="16" width="9" height="4" fill="#475569" opacity="0.55" />
      <rect x="186" y="30" width="9" height="4" fill="#475569" opacity="0.55" />

      <!-- Wooden Porch & Steps -->
      <rect x="14" y="144" width="206" height="30" rx="4" fill="#92400e" />
      <rect x="14" y="144" width="206" height="6" fill="#d97706" />
      <rect x="92" y="166" width="46" height="14" rx="3" fill="#78350f" />
      <rect x="94" y="170" width="42" height="3" fill="#b45309" />

      <!-- Timber Cabin Walls -->
      <rect x="18" y="72" width="198" height="76" rx="3" fill="#d97706" />
      <rect x="24" y="76" width="186" height="68" fill="#f59e0b" />
      <g stroke="#b45309" stroke-width="2" opacity="0.55">
        <line x1="24" y1="89" x2="210" y2="89" />
        <line x1="24" y1="102" x2="210" y2="102" />
        <line x1="24" y1="115" x2="210" y2="115" />
        <line x1="24" y1="128" x2="210" y2="128" />
      </g>
      <!-- Corner posts -->
      <rect x="18" y="72" width="8" height="76" fill="#78350f" />
      <rect x="208" y="72" width="8" height="76" fill="#78350f" />

      <!-- Shingled Red Roof -->
      <path d="M-4,80 L117,10 L238,80 L234,85 L117,22 L0,85 Z" fill="#7f1d1d" />
      <polygon points="0,78 117,10 234,78" fill="url(#roofRed)" />
      <!-- Dormer Window -->
      <rect x="96" y="32" width="42" height="32" rx="4" fill="#78350f" />
      <rect x="102" y="38" width="30" height="22" rx="2" fill="{win_col}" />
      <line x1="117" y1="38" x2="117" y2="60" stroke="#78350f" stroke-width="2" />

      <!-- Front Door -->
      <rect x="98" y="98" width="36" height="50" rx="3" fill="#78350f" />
      <rect x="103" y="103" width="26" height="45" rx="2" fill="#9a3412" />
      <circle cx="122" cy="126" r="2.6" fill="#facc15" />

      <!-- Multi-pane Glowing Windows & Flowerboxes -->
      <rect x="38" y="94" width="40" height="34" rx="3" fill="#451a03" />
      <rect x="42" y="98" width="32" height="26" rx="2" fill="{win_col}" />
      <line x1="58" y1="98" x2="58" y2="124" stroke="#78350f" stroke-width="2" />
      <line x1="42" y1="111" x2="74" y2="111" stroke="#78350f" stroke-width="2" />
      <rect x="35" y="128" width="46" height="8" rx="2" fill="#78350f" />
      <circle cx="44" cy="126" r="3.5" fill="#f472b6" />
      <circle cx="58" cy="125" r="3.5" fill="#facc15" />
      <circle cx="72" cy="126" r="3.5" fill="#ef4444" />

      <rect x="156" y="94" width="40" height="34" rx="3" fill="#451a03" />
      <rect x="160" y="98" width="32" height="26" rx="2" fill="{win_col}" />
      <line x1="176" y1="98" x2="176" y2="124" stroke="#78350f" stroke-width="2" />
      <line x1="160" y1="111" x2="192" y2="111" stroke="#78350f" stroke-width="2" />
      <rect x="153" y="128" width="46" height="8" rx="2" fill="#78350f" />
      <circle cx="162" cy="126" r="3.5" fill="#38bdf8" />
      <circle cx="176" cy="125" r="3.5" fill="#facc15" />
      <circle cx="190" cy="126" r="3.5" fill="#f472b6" />

      <!-- Mailbox & Shipping Bin -->
      <rect x="236" y="138" width="6" height="28" fill="#78350f" />
      <rect x="228" y="124" width="22" height="16" rx="4" fill="#64748b" />
      <rect x="242" y="118" width="4" height="9" fill="#ef4444">
        <animate attributeName="opacity" values="1;0.35;1" dur="1.6s" repeatCount="indefinite" />
      </rect>
      <rect x="260" y="138" width="38" height="28" rx="3" fill="#78350f" />
      <rect x="264" y="142" width="30" height="20" rx="2" fill="#a16207" />
      <rect x="258" y="133" width="42" height="7" rx="2" fill="#92400e" />
    </g>

    <!-- FLUFFY CAT WITH RED SCARF (Avatar Easter egg!) -->
    <g transform="translate(324, 252)">
      <ellipse cx="14" cy="30" rx="12" ry="4" fill="#000000" opacity="0.22" />
      <!-- Water bowl -->
      <ellipse cx="38" cy="27" rx="9" ry="5" fill="#78350f" />
      <ellipse cx="38" cy="26" rx="6.5" ry="3" fill="#38bdf8" />
      <!-- Fluffy wagging tail -->
      <path class="cat-tail" d="M22,22 Q32,16 30,9" fill="none" stroke="#94a3b8" stroke-width="5" stroke-linecap="round" />
      <!-- Body (breathing) -->
      <g class="breathe">
        <ellipse cx="14" cy="21" rx="10" ry="8.5" fill="#cbd5e1" />
        <ellipse cx="14" cy="22" rx="6.5" ry="5.5" fill="#e2e8f0" />
        <!-- Cozy Red Scarf -->
        <rect x="5" y="14" width="18" height="5" rx="2.5" fill="#ef4444" />
        <path d="M9,18 L14,18 L13,26 L8,25 Z" fill="#dc2626" />
        <!-- Rounded Cat Head & Ears -->
        <polygon points="6,8 8,0 13,6" fill="#94a3b8" />
        <polygon points="7.5,6.5 8.5,2.5 11.5,6" fill="#fbcfe8" />
        <polygon points="15,6 20,0 22,8" fill="#94a3b8" />
        <polygon points="16.5,6 19.5,2.5 20.5,6.5" fill="#fbcfe8" />
        <ellipse cx="14" cy="10" rx="9.5" ry="7.5" fill="#cbd5e1" />
        <ellipse cx="14" cy="11" rx="6" ry="4" fill="#f1f5f9" />
        <!-- Blinking Eyes -->
        <ellipse cx="10.5" cy="9.5" rx="1.6" ry="1.8" fill="#0f172a">
          <animate attributeName="ry" values="1.8;1.8;0.2;1.8" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite" />
        </ellipse>
        <ellipse cx="17.5" cy="9.5" rx="1.6" ry="1.8" fill="#0f172a">
          <animate attributeName="ry" values="1.8;1.8;0.2;1.8" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite" />
        </ellipse>
        <polygon points="13,11.5 15,11.5 14,13" fill="#f472b6" />
      </g>
      <!-- Purring / Love Emote -->
      <g class="emote2" transform="translate(8, -14)">
        <rect x="0" y="0" width="22" height="16" rx="6" fill="#ffffff" stroke="#94a3b8" stroke-width="1" />
        <text x="5" y="11" class="bubble-txt" fill="#ef4444">♥</text>
      </g>
    </g>

    <!-- 4. NORTH-CENTER: GLASS GREENHOUSE (x=428, y=130) -->
    <g transform="translate(428, 130)">
      <ellipse cx="82" cy="136" rx="80" ry="12" fill="#0f2b16" opacity="0.26" />
      <rect x="10" y="96" width="144" height="36" rx="3" fill="#9a3412" />
      <rect x="14" y="100" width="136" height="28" fill="#c2410c" />
      <!-- Plants inside -->
      <rect x="10" y="34" width="144" height="64" fill="#14532d" opacity="0.88" />
      <circle cx="38" cy="78" r="18" fill="#22c55e" />
      <circle cx="82" cy="70" r="22" fill="#16a34a" />
      <circle cx="126" cy="78" r="18" fill="#4ade80" />
      <!-- Translucent Reflective Glass Roof & Panels -->
      <rect x="10" y="34" width="144" height="64" fill="url(#glassSheen)" />
      <polygon points="4,36 82,0 160,36" fill="url(#glassSheen)" />
      <line x1="10" y1="34" x2="154" y2="34" stroke="#334155" stroke-width="3.5" />
      <line x1="10" y1="64" x2="154" y2="64" stroke="#475569" stroke-width="2.5" />
      <line x1="46" y1="34" x2="46" y2="98" stroke="#475569" stroke-width="2.5" />
      <line x1="82" y1="4" x2="82" y2="98" stroke="#334155" stroke-width="3" />
      <line x1="118" y1="34" x2="118" y2="98" stroke="#475569" stroke-width="2.5" />
      <rect x="66" y="88" width="32" height="44" rx="3" fill="#78350f" />
      <rect x="70" y="92" width="24" height="38" rx="2" fill="url(#glassSheen)" />
    </g>

    <!-- 5. NORTH-EAST: WIZARD / RUA-BOT ARCANE TOWER (x=712, y=104) -->
    <g transform="translate(712, 104)">
      <ellipse cx="58" cy="184" rx="52" ry="13" fill="#0f2b16" opacity="0.32" />
      <!-- Floating Crystal + Spinning Rune Ring -->
      <g transform="translate(58, 6)">
        <ellipse cx="0" cy="4" rx="24" ry="8" fill="none" stroke="#7dd3fc" stroke-width="1.5" stroke-dasharray="8 6">
          <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="8s" repeatCount="indefinite" />
        </ellipse>
        <g>
          <animateTransform attributeName="transform" type="translate" values="0,0; 0,-9; 0,0" dur="2.6s" repeatCount="indefinite" />
          <circle cx="0" cy="0" r="28" fill="url(#arcaneGlow)" />
          <polygon points="0,-18 12,0 0,18 -12,0" fill="#38bdf8" filter="url(#softGlow)" />
          <polygon points="0,-12 6,0 0,12 -6,0" fill="#e0f2fe" />
        </g>
      </g>
      <!-- Tower Spire Roof -->
      <polygon points="8,78 58,12 108,78" fill="url(#towerRoof)" />
      <rect x="6" y="72" width="104" height="8" rx="3" fill="#2e1065" />
      <!-- Curved Stone Masonry Body -->
      <rect x="22" y="79" width="72" height="104" rx="6" fill="#475569" />
      <rect x="28" y="79" width="60" height="104" fill="#64748b" />
      <rect x="34" y="96" width="14" height="6" rx="2" fill="#475569" opacity="0.65" />
      <rect x="64" y="114" width="14" height="6" rx="2" fill="#475569" opacity="0.65" />
      <rect x="32" y="136" width="12" height="6" rx="2" fill="#475569" opacity="0.65" />
      <!-- Glowing Arched Arcane Window -->
      <path d="M46,130 L46,108 Q58,92 70,108 L70,130 Z" fill="#1e1b4b" />
      <path d="M49,128 L49,110 Q58,98 67,110 L67,128 Z" fill="#38bdf8">
        <animate attributeName="opacity" values="0.72;1;0.72" dur="2.1s" repeatCount="indefinite" />
      </path>
      <!-- Door & Banner -->
      <rect x="44" y="148" width="28" height="35" rx="4" fill="#3b0764" />
      <rect x="48" y="152" width="20" height="31" rx="3" fill="#581c87" />
      <text x="34" y="143" class="sign">RUA-BOT</text>
    </g>

    <!-- 6. CENTRAL-WEST: CROP FARM, SPRINKLER & CHICKEN COOP -->
    <g fill="#78350f">
      <rect x="64" y="394" width="450" height="7" rx="3" />
      <rect x="64" y="654" width="450" height="7" rx="3" />
      <rect x="64" y="394" width="7" height="267" rx="3" />
      <rect x="507" y="394" width="7" height="267" rx="3" />
    </g>

    {build_crop_patch(86, 418, "parsnip")}
    {build_crop_patch(204, 418, "strawberry")}
    {build_crop_patch(86, 514, "pumpkin")}
    {build_crop_patch(204, 514, "sunflower")}

    <!-- Animated Rotating Water Sprinkler -->
    <g transform="translate(188, 494)">
      <rect x="0" y="0" width="12" height="12" rx="3" fill="#334155" />
      <circle cx="6" cy="6" r="3.5" fill="#facc15" />
      <circle cx="6" cy="6" r="14" fill="none" stroke="#bae6fd" stroke-width="2" stroke-dasharray="5 6">
        <animate attributeName="r" values="6;28" dur="1.8s" repeatCount="indefinite" />
        <animate attributeName="opacity" values="0.9;0" dur="1.8s" repeatCount="indefinite" />
      </circle>
    </g>

    <!-- Scarecrow -->
    <g transform="translate(316, 462)">
      <ellipse cx="12" cy="54" rx="10" ry="3.5" fill="#000000" opacity="0.22" />
      <rect x="10" y="22" width="4" height="32" fill="#78350f" />
      <rect x="-1" y="26" width="26" height="4.5" rx="2" fill="#78350f" />
      <rect x="6" y="24" width="12" height="18" rx="2" fill="#2563eb" />
      <circle cx="12" cy="18" r="6.5" fill="#f97316" />
      <polygon points="3,13 12,3 21,13" fill="#92400e" />
      <circle cx="10" cy="17" r="1" fill="#0f172a" />
      <circle cx="14" cy="17" r="1" fill="#0f172a" />
    </g>

    <!-- Detailed Chicken Coop -->
    <g transform="translate(358, 414)">
      <ellipse cx="72" cy="108" rx="68" ry="11" fill="#0f2b16" opacity="0.26" />
      <rect x="12" y="48" width="118" height="58" rx="3" fill="#d97706" />
      <rect x="16" y="52" width="110" height="50" fill="#f59e0b" />
      <polygon points="4,52 34,10 108,10 138,52" fill="#b45309" />
      <polygon points="10,52 38,16 104,16 132,52" fill="#ca8a04" />
      <rect x="28" y="70" width="28" height="36" rx="3" fill="#78350f" />
      <rect x="84" y="78" width="24" height="28" rx="2" fill="#451a03" />
      <rect x="66" y="62" width="12" height="12" rx="2" fill="{win_col}" />
    </g>

    <!-- 3 Lifelike Pecking Chickens -->
    {build_chicken(360, 558, "#ffffff", "#e2e8f0", "chick1")}
    {build_chicken(432, 586, "#d97706", "#92400e", "chick2")}
    {build_chicken(388, 614, "#fef3c7", "#eab308", "chick3")}

    <!-- 7. CENTRAL-EAST: PELICAN PLAZA, FOUNTAIN, SHOP & BLACKSMITH -->
    <g>
      <rect x="602" y="394" width="238" height="264" rx="12" fill="#94a3b8" />
      <rect x="608" y="400" width="226" height="252" rx="10" fill="#cbd5e1" />
      <rect x="614" y="406" width="214" height="240" rx="8" fill="#e2e8f0" />
    </g>

    <!-- Central Town Fountain (x=721, y=496) -->
    <g transform="translate(721, 496)">
      <ellipse cx="0" cy="4" rx="28" ry="15" fill="#64748b" />
      <ellipse cx="0" cy="2" rx="24" ry="12" fill="#0ea5e9" />
      <ellipse cx="0" cy="2" rx="8" ry="4" fill="none" stroke="#e0f2fe" stroke-width="1.5">
        <animate attributeName="rx" values="4;20" dur="1.8s" repeatCount="indefinite" />
        <animate attributeName="ry" values="2;10" dur="1.8s" repeatCount="indefinite" />
        <animate attributeName="opacity" values="0.9;0" dur="1.8s" repeatCount="indefinite" />
      </ellipse>
      <rect x="-4" y="-12" width="8" height="14" rx="2" fill="#94a3b8" />
      <path d="M0,-14 Q-10,-8 -12,2" fill="none" stroke="#bae6fd" stroke-width="2" />
      <path d="M0,-14 Q10,-8 12,2" fill="none" stroke="#bae6fd" stroke-width="2" />
    </g>

    <!-- Seed Shop Stall + Merchant NPC -->
    <g transform="translate(622, 412)">
      <rect x="8" y="18" width="6" height="50" fill="#78350f" />
      <rect x="122" y="18" width="6" height="50" fill="#78350f" />
      <!-- Merchant NPC with breathing & wave -->
      <g class="breathe">
        <rect x="61" y="38" width="14" height="14" rx="3" fill="#b45309" />
        <circle cx="68" cy="31" r="6.5" fill="#fed7aa" />
        <path d="M61,29 Q68,20 75,29 Z" fill="#15803d" />
        <circle cx="66" cy="31" r="1" fill="#0f172a" />
        <circle cx="70" cy="31" r="1" fill="#0f172a" />
      </g>
      <g class="emote3" transform="translate(76, 12)">
        <rect x="0" y="0" width="24" height="15" rx="6" fill="#ffffff" stroke="#94a3b8" stroke-width="1" />
        <text x="6" y="11" class="bubble-txt">Hi!</text>
      </g>
      <!-- Striped Awning -->
      <rect x="0" y="4" width="136" height="18" rx="4" fill="#dc2626" />
      <rect x="18" y="4" width="16" height="18" fill="#fef3c7" />
      <rect x="52" y="4" width="16" height="18" fill="#fef3c7" />
      <rect x="86" y="4" width="16" height="18" fill="#fef3c7" />
      <rect x="120" y="4" width="12" height="18" fill="#fef3c7" />
      <!-- Wooden Counter & Goods -->
      <rect x="4" y="46" width="128" height="24" rx="3" fill="#92400e" />
      <rect x="4" y="46" width="128" height="4" fill="#d97706" />
      <circle cx="22" cy="44" r="4" fill="#ef4444" />
      <circle cx="32" cy="44" r="4" fill="#22c55e" />
      <rect x="96" y="38" width="6" height="8" rx="2" fill="#38bdf8" />
      <rect x="106" y="38" width="6" height="8" rx="2" fill="#a855f7" />
      <text x="36" y="62" class="sign">SEED SHOP</text>
    </g>

    <!-- Blacksmith Forge + Clint Hammering NPC -->
    <g transform="translate(622, 536)">
      <ellipse cx="100" cy="108" rx="96" ry="11" fill="#0f2b16" opacity="0.24" />
      <rect x="8" y="16" width="184" height="86" rx="4" fill="#475569" />
      <rect x="12" y="20" width="176" height="78" fill="#64748b" />
      <polygon points="0,22 100,-6 200,22" fill="#334155" />
      <!-- Glowing Furnace -->
      <path d="M136,96 L136,64 Q154,48 172,64 L172,96 Z" fill="#1e293b" />
      <path d="M141,94 L141,68 Q154,56 167,68 L167,94 Z" fill="#f97316">
        <animate attributeName="fill" values="#f97316;#facc15;#ea580c;#f97316" dur="1.3s" repeatCount="indefinite" />
      </path>
      <!-- Anvil & Blacksmith -->
      <rect x="86" y="76" width="24" height="8" rx="2" fill="#1e293b" />
      <rect x="92" y="84" width="12" height="12" fill="#0f172a" />
      <g class="breathe">
        <rect x="108" y="66" width="14" height="22" rx="3" fill="#334155" />
        <circle cx="115" cy="59" r="6" fill="#fed7aa" />
        <rect x="110" y="61" width="10" height="4" rx="1" fill="#78350f" />
      </g>
      <!-- Glowing Forge Window -->
      <rect x="26" y="54" width="36" height="28" rx="3" fill="#1e293b" />
      <rect x="29" y="57" width="30" height="22" rx="2" fill="{win_col}" />
    </g>
    <g class="hammer">
      <rect x="720" y="588" width="18" height="3.5" rx="1" fill="#78350f" />
      <rect x="716" y="583" width="8" height="12" rx="1.5" fill="#e2e8f0" />
    </g>
    <g class="spark">
      <circle cx="722" cy="594" r="2.2" fill="#fef08a" filter="url(#softGlow)" />
      <circle cx="715" cy="588" r="2" fill="#fb923c" filter="url(#softGlow)" />
      <circle cx="728" cy="586" r="1.5" fill="#ffffff" />
    </g>

    <!-- 8. SOUTH: RIVER, ARCHED BRIDGE, DOCK & CAMPFIRE -->
    <g>
      <path d="M0,790 Q225,770 450,792 T900,786 L900,912 Q675,926 450,906 T0,914 Z" fill="#d6b27c" opacity="0.55" />
      <path d="M0,796 Q225,776 450,798 T900,792 L900,906 Q675,920 450,900 T0,908 Z" fill="url(#waterGrad)" />
      <!-- Animated Shimmering River Streaks -->
      <g fill="#e0f2fe" opacity="0.65">
        <rect x="20" y="828" width="44" height="3" rx="1.5"><animate attributeName="x" values="-50;930" dur="8.5s" repeatCount="indefinite" /></rect>
        <rect x="260" y="860" width="52" height="3" rx="1.5"><animate attributeName="x" values="-60;930" dur="10s" begin="-3s" repeatCount="indefinite" /></rect>
        <rect x="580" y="838" width="38" height="3" rx="1.5"><animate attributeName="x" values="-50;930" dur="7.5s" begin="-5s" repeatCount="indefinite" /></rect>
        <rect x="720" y="876" width="48" height="3" rx="1.5"><animate attributeName="x" values="-60;930" dur="9.2s" begin="-1.5s" repeatCount="indefinite" /></rect>
      </g>
      <!-- Lily Pads & Lotus Flowers -->
      <ellipse cx="145" cy="836" rx="16" ry="9" fill="#15803d" />
      <circle cx="145" cy="833" r="4.5" fill="#f472b6" />
      <ellipse cx="765" cy="856" rx="18" ry="10" fill="#16a34a" />
      <circle cx="765" cy="853" r="5" fill="#fbcfe8" />
      <!-- Jumping Orange Koi Fish -->
      <g class="fish-jump" transform="translate(260, 848)">
        <ellipse cx="8" cy="4" rx="8" ry="4" fill="#fb923c" />
        <polygon points="0,4 -6,0 -6,8" fill="#ea580c" />
        <circle cx="12" cy="3" r="1.2" fill="#0f172a" />
      </g>
    </g>

    <!-- Wooden Bridge over River -->
    <g transform="translate(422, 778)">
      <rect x="0" y="0" width="64" height="140" rx="3" fill="#78350f" />
      <rect x="6" y="0" width="52" height="140" fill="#a16207" />
      <g stroke="#78350f" stroke-width="2.5">
        <line x1="6" y1="18" x2="58" y2="18" />
        <line x1="6" y1="36" x2="58" y2="36" />
        <line x1="6" y1="54" x2="58" y2="54" />
        <line x1="6" y1="72" x2="58" y2="72" />
        <line x1="6" y1="90" x2="58" y2="90" />
        <line x1="6" y1="108" x2="58" y2="108" />
        <line x1="6" y1="126" x2="58" y2="126" />
      </g>
      <rect x="0" y="0" width="6" height="140" fill="#92400e" />
      <rect x="58" y="0" width="6" height="140" fill="#92400e" />
    </g>

    <!-- Wooden Fishing Dock & Seated Fisherman -->
    <g transform="translate(614, 752)">
      <rect x="0" y="28" width="54" height="38" rx="3" fill="#78350f" />
      <rect x="4" y="30" width="46" height="32" fill="#a16207" />
      <g class="breathe">
        <rect x="20" y="24" width="12" height="14" rx="3" fill="#0284c7" />
        <circle cx="26" cy="18" r="6" fill="#fed7aa" />
        <ellipse cx="26" cy="14" rx="10" ry="3.5" fill="#eab308" />
        <ellipse cx="26" cy="12" rx="5.5" ry="3" fill="#facc15" />
      </g>
      <path d="M30,28 Q48,30 62,54" fill="none" stroke="#78350f" stroke-width="2.5" />
      <line x1="62" y1="54" x2="62" y2="112" stroke="#e2e8f0" stroke-width="1" />
      <circle cx="62" cy="112" r="3.5" fill="#ef4444">
        <animate attributeName="cy" values="110;115;110" dur="1.7s" repeatCount="indefinite" />
      </circle>
    </g>

    <!-- Riverside Campfire & Logs -->
    <g transform="translate(220, 940)">
      <ellipse cx="16" cy="24" rx="22" ry="7" fill="#000000" opacity="0.24" />
      <rect x="4" y="18" width="24" height="6" rx="2" fill="#78350f" />
      <rect x="8" y="14" width="16" height="6" rx="2" fill="#451a03" />
      <g class="flame1">
        <path d="M8,18 Q16,-2 24,18 Z" fill="#f97316" />
      </g>
      <g class="flame2">
        <path d="M11,18 Q16,4 21,18 Z" fill="#facc15" />
      </g>
      <rect x="-26" y="14" width="18" height="10" rx="4" fill="#92400e" />
      <rect x="40" y="14" width="18" height="10" rx="4" fill="#92400e" />
    </g>

    <!-- 9. STREETLAMPS & FOREST BORDER -->
    {lamps}
    {border_trees}

    <!-- 10. LIFELIKE ANIMATED NPCs (SWINGING ARMS/LEGS & EMOTES) -->
    <!-- MAIN HERO: TANPPHAT -->
    <g class="hero-patrol">
      <g class="bob">
        <ellipse cx="12" cy="34" rx="10" ry="3.5" fill="#000000" opacity="0.32" />
        <!-- Cape -->
        <path d="M5,14 L0,27 L8,24 Z" fill="#7c3aed" />
        <!-- Swinging Legs -->
        <rect class="legL" x="7" y="23" width="4" height="10" rx="2" fill="#1e293b" />
        <rect class="legR" x="13" y="23" width="4" height="10" rx="2" fill="#1e293b" />
        <!-- Jacket / Overalls -->
        <rect x="6" y="12" width="12" height="13" rx="4" fill="#0ea5e9" />
        <rect class="armL" x="3" y="13" width="3.5" height="9" rx="1.5" fill="#38bdf8" />
        <rect class="armR" x="17.5" y="13" width="3.5" height="9" rx="1.5" fill="#38bdf8" />
        <!-- Head & Farmer Sunhat -->
        <circle cx="12" cy="7" r="6.2" fill="#fed7aa" />
        <circle cx="14" cy="6.5" r="1" fill="#0f172a" />
        <ellipse cx="12" cy="2.5" rx="10" ry="3" fill="#eab308" />
        <ellipse cx="12" cy="1" rx="5.5" ry="3.2" fill="#facc15" />
        <!-- Floating Speech Bubble -->
        <g class="emote1" transform="translate(-14, -22)">
          <rect x="0" y="0" width="54" height="16" rx="6" fill="#ffffff" stroke="#94a3b8" stroke-width="1" />
          <text x="6" y="11" class="bubble-txt">rua-bot!</text>
        </g>
      </g>
    </g>

    <!-- VILLAGER 1 (Walking South Plaza) -->
    <g class="villager1">
      <g class="bob">
        <ellipse cx="10" cy="31" rx="8.5" ry="3" fill="#000000" opacity="0.28" />
        <rect class="legL" x="6" y="22" width="3.5" height="8" rx="1.5" fill="#334155" />
        <rect class="legR" x="11" y="22" width="3.5" height="8" rx="1.5" fill="#334155" />
        <path d="M4,24 L16,24 L14,12 L6,12 Z" fill="#ec4899" />
        <rect class="armL" x="3" y="13" width="3" height="8" rx="1.5" fill="#fbcfe8" />
        <rect class="armR" x="14" y="13" width="3" height="8" rx="1.5" fill="#fbcfe8" />
        <circle cx="10" cy="7" r="5.5" fill="#fed7aa" />
        <path d="M4,8 Q10,-2 16,8 L15,12 L5,12 Z" fill="#7c2d12" />
        <circle cx="12" cy="7" r="0.9" fill="#0f172a" />
      </g>
    </g>

    <!-- VILLAGER 2 (Walking East Road near Arcane Tower) -->
    <g class="villager2">
      <g class="bob">
        <ellipse cx="10" cy="31" rx="8.5" ry="3" fill="#000000" opacity="0.28" />
        <rect class="legL" x="6" y="22" width="3.5" height="8" rx="1.5" fill="#1e293b" />
        <rect class="legR" x="11" y="22" width="3.5" height="8" rx="1.5" fill="#1e293b" />
        <rect x="5" y="12" width="10" height="12" rx="3" fill="#16a34a" />
        <rect class="armL" x="2.5" y="13" width="3" height="8" rx="1.5" fill="#22c55e" />
        <rect class="armR" x="14.5" y="13" width="3" height="8" rx="1.5" fill="#22c55e" />
        <circle cx="10" cy="7" r="5.5" fill="#fed7aa" />
        <path d="M4,6 Q10,-1 16,6 Z" fill="#334155" />
        <circle cx="12" cy="7" r="0.9" fill="#0f172a" />
      </g>
    </g>

    <!-- 11. REAL-TIME LIGHTING, NIGHT GLOWS & WEATHER -->
    <rect width="{WIDTH}" height="{HEIGHT}" fill="{ov_color}" opacity="{ov_op}" />
    {night_lights}
    {build_weather_fx(weather, phase)}

    <!-- 12. AUTHENTIC STARDEW VALLEY WOODEN HUD -->
    <g transform="translate(18, 16)">
      <rect x="0" y="0" width="298" height="58" rx="10" fill="#5c2808" />
      <rect x="4" y="4" width="290" height="50" rx="8" fill="#b45309" />
      <rect x="8" y="8" width="282" height="42" rx="6" fill="#451a03" fill-opacity="0.88" />
      <circle cx="24" cy="24" r="4.5" fill="#22c55e">
        <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite" />
      </circle>
      <text x="36" y="28" class="hud-tag">TANPPHAT&apos;S VALLEY  •  LV.99</text>
      <text x="36" y="44" class="sign">Python • JS • Bot • Web/CRM • rua-bot</text>
    </g>

    <g transform="translate(690, 16)">
      <rect x="0" y="0" width="192" height="96" rx="10" fill="#5c2808" />
      <rect x="4" y="4" width="184" height="88" rx="8" fill="#d97706" />
      <rect x="8" y="8" width="176" height="80" rx="6" fill="#fef3c7" />
      <line x1="8" y1="34" x2="184" y2="34" stroke="#d97706" stroke-width="2" />
      <line x1="8" y1="62" x2="184" y2="62" stroke="#d97706" stroke-width="2" />
      <text x="18" y="26" class="hud-main">{day_abbr} {day_num} ({season})</text>
      <text x="18" y="53" class="hud-main">{phase_icon} {time_12}  {weather_icon}</text>
      <text x="18" y="80" class="hud-gold">🪙 3,907g  •  LIVE</text>
    </g>

    <!-- Energy Bar -->
    <g transform="translate(854, 946)">
      <rect x="0" y="0" width="26" height="112" rx="7" fill="#5c2808" />
      <rect x="4" y="4" width="18" height="104" rx="5" fill="#1e293b" />
      <rect x="6" y="18" width="14" height="88" rx="3" fill="#22c55e" />
      <rect x="6" y="18" width="5" height="88" rx="2" fill="#4ade80" />
      <text x="9.5" y="15" class="sign">E</text>
    </g>

    <!-- Frame Border -->
    <rect x="2" y="2" width="{WIDTH-4}" height="{HEIGHT-4}" rx="16" fill="none" stroke="#5c2808" stroke-width="4" />
  </g>
</svg>
"""


def main():
    now = get_vietnam_now()
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "world.svg")
    svg_content = generate_svg(now)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"Generated HD Stardew World {out_path} ({WIDTH}x{HEIGHT}) for {now.strftime('%H:%M ICT')} [{get_phase(now.hour)}, {get_weather(now)}]")


if __name__ == "__main__":
    main()
