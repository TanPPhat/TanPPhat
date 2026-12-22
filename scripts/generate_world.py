#!/usr/bin/env python3
"""
Generates a large full-page Top-Down 3/4 Stardew Valley-style living 2D pixel-art world
(900x1080) with real-time Vietnam (UTC+7) lighting, Stardew HUD clock, weather,
crops, chickens, cat, villagers, river, and Wizard/rua-bot tower.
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
    """Top-down 3/4 Stardew-style lush pixel tree."""
    c_dark = "#1e4d2b" if variant == 0 else "#1a432a"
    c_mid = "#2d703c" if variant == 0 else "#25603a"
    c_light = "#43944f" if variant == 0 else "#39824b"
    c_hi = "#66b565" if variant == 0 else "#56a360"
    return f"""
    <g class="px" transform="translate({x},{y})">
      <ellipse cx="22" cy="54" rx="20" ry="7" fill="#000000" opacity="0.22" />
      <rect x="16" y="34" width="12" height="22" fill="#6b3e26" />
      <rect x="19" y="34" width="4" height="20" fill="#875234" />
      <!-- Canopy layers -->
      <rect x="4" y="12" width="36" height="28" fill="{c_dark}" />
      <rect x="0" y="18" width="44" height="18" fill="{c_dark}" />
      <rect x="6" y="8" width="32" height="26" fill="{c_mid}" />
      <rect x="2" y="14" width="40" height="16" fill="{c_mid}" />
      <rect x="10" y="4" width="24" height="20" fill="{c_light}" />
      <rect x="6" y="10" width="30" height="12" fill="{c_light}" />
      <rect x="12" y="6" width="14" height="8" fill="{c_hi}" />
    </g>"""


def build_crop_patch(x: int, y: int, crop_type: str) -> str:
    """Top-down tilled soil plot with Stardew crops."""
    cells = []
    for row in range(3):
        for col in range(4):
            cx = col * 24
            cy = row * 24
            # Tilled dirt tile
            cells.append(f'<rect x="{cx}" y="{cy}" width="22" height="22" fill="#7c4a27" />')
            cells.append(f'<rect x="{cx+2}" y="{cy+2}" width="18" height="18" fill="#945b33" />')
            cells.append(f'<rect x="{cx+3}" y="{cy+5}" width="16" height="2" fill="#693d1f" />')
            cells.append(f'<rect x="{cx+3}" y="{cy+13}" width="16" height="2" fill="#693d1f" />')
            if crop_type == "parsnip":
                cells.append(f'<rect x="{cx+8}" y="{cy+10}" width="6" height="7" fill="#fef3c7" />')
                cells.append(f'<rect x="{cx+6}" y="{cy+4}" width="10" height="7" fill="#22c55e" />')
                cells.append(f'<rect x="{cx+8}" y="{cy+2}" width="6" height="4" fill="#4ade80" />')
            elif crop_type == "strawberry":
                cells.append(f'<rect x="{cx+5}" y="{cy+5}" width="12" height="11" fill="#15803d" />')
                cells.append(f'<rect x="{cx+7}" y="{cy+3}" width="8" height="6" fill="#22c55e" />')
                cells.append(f'<rect x="{cx+6}" y="{cy+10}" width="4" height="5" fill="#ef4444" />')
                cells.append(f'<rect x="{cx+12}" y="{cy+9}" width="4" height="5" fill="#dc2626" />')
            elif crop_type == "pumpkin":
                cells.append(f'<rect x="{cx+5}" y="{cy+7}" width="12" height="10" fill="#ea580c" />')
                cells.append(f'<rect x="{cx+7}" y="{cy+8}" width="8" height="8" fill="#f97316" />')
                cells.append(f'<rect x="{cx+10}" y="{cy+4}" width="3" height="4" fill="#16a34a" />')
            elif crop_type == "sunflower":
                cells.append(f'<rect x="{cx+10}" y="{cy+10}" width="3" height="9" fill="#16a34a" />')
                cells.append(f'<rect x="{cx+6}" y="{cy+2}" width="10" height="10" fill="#facc15" />')
                cells.append(f'<rect x="{cx+8}" y="{cy+4}" width="6" height="6" fill="#78350f" />')
    return f'<g class="px" transform="translate({x},{y})">{"".join(cells)}</g>'


def build_lamp(x: int, y: int, lights_on: bool) -> str:
    glow = (
        f'<circle cx="{x+6}" cy="{y+8}" r="42" fill="url(#warmGlow)" />'
        f'<rect x="{x+2}" y="{y+5}" width="8" height="8" fill="#fef08a" />'
        if lights_on
        else f'<rect x="{x+2}" y="{y+5}" width="8" height="8" fill="#cbd5e1" />'
    )
    return f"""
    <g class="px">
      {glow}
      <rect x="{x+4}" y="{y+13}" width="4" height="24" fill="#334155" />
      <rect x="{x+1}" y="{y+34}" width="10" height="4" fill="#1e293b" />
      <rect x="{x}" y="{y+2}" width="12" height="4" fill="#1e293b" />
    </g>"""


def build_weather_fx(weather: str, phase: str) -> str:
    rng = random.Random(99)
    if weather == "RAINY":
        drops = []
        for i in range(70):
            rx = rng.randint(10, WIDTH - 10)
            ry = rng.randint(-150, HEIGHT - 80)
            dur = round(rng.uniform(0.85, 1.4), 2)
            delay = round(rng.uniform(0.0, 1.4), 2)
            drops.append(
                f'<rect x="{rx}" y="{ry}" width="2" height="15" fill="#bae6fd" opacity="0.55">'
                f'<animate attributeName="y" values="{ry};{ry+360}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
                f'<animate attributeName="x" values="{rx};{rx-36}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
                f'</rect>'
            )
        return f'<g class="px">{"".join(drops)}</g>'

    if weather == "PETALS":
        petals = []
        cols = ["#fbcfe8", "#f9a8d4", "#f472b6", "#fef08a"]
        for i in range(24):
            py = rng.randint(60, HEIGHT - 60)
            dur = round(rng.uniform(7.5, 13.0), 1)
            delay = round(rng.uniform(0.0, 8.0), 1)
            c = cols[i % len(cols)]
            petals.append(
                f'<rect x="-15" y="{py}" width="5" height="4" fill="{c}" opacity="0.88">'
                f'<animate attributeName="x" values="-15;{WIDTH+20}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
                f'<animate attributeName="y" values="{py};{py+32};{py-12};{py+28}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
                f'</rect>'
            )
        return f'<g class="px">{"".join(petals)}</g>'

    # Sunny/Clear: Butterflies by day, Fireflies at evening/night
    if phase in ("EVENING", "NIGHT"):
        coords = [
            (95, 290), (260, 420), (410, 560), (540, 310), (740, 480),
            (180, 740), (390, 890), (620, 770), (810, 680), (140, 960),
            (510, 990), (760, 940),
        ]
        items = [
            f'<rect class="ff{(i%4)+1}" x="{fx}" y="{fy}" width="4" height="4" fill="#bef264" />'
            for i, (fx, fy) in enumerate(coords)
        ]
        return f'<g class="px">{"".join(items)}</g>'

    # Day butterflies
    bcoords = [(160, 440, "#f472b6"), (350, 520, "#facc15"), (640, 410, "#38bdf8"), (260, 730, "#fb923c"), (710, 690, "#f472b6")]
    items = []
    for i, (bx, by, col) in enumerate(bcoords):
        items.append(
            f'<g class="ff{(i%4)+1}">'
            f'<rect x="{bx}" y="{by}" width="5" height="4" fill="{col}" />'
            f'<rect x="{bx+5}" y="{by+1}" width="4" height="3" fill="#ffffff" />'
            f'</g>'
        )
    return f'<g class="px">{"".join(items)}</g>'


def generate_svg(now: datetime.datetime) -> str:
    phase = get_phase(now.hour)
    weather = get_weather(now)
    season = get_season(now.month)
    lights_on = phase in ("EVENING", "NIGHT")
    time_12 = now.strftime("%I:%M %p").lstrip("0")
    day_abbr = now.strftime("%a.")
    day_num = now.day

    # Lighting overlay for Stardew Valley real-time ambience
    overlay_map = {
        "MORNING": ("#fef08a", "0.08"),
        "DAY": ("#ffffff", "0.0"),
        "EVENING": ("#c2410c", "0.24"),
        "NIGHT": ("#090d2e", "0.54"),
    }
    ov_color, ov_op = overlay_map[phase]
    if weather == "RAINY" and phase == "DAY":
        ov_color, ov_op = "#1e3a5f", "0.20"

    win_col = "#fde047" if lights_on else "#93c5fd"
    weather_icon = {"SUNNY": "☀", "PETALS": "🌸", "RAINY": "🌧"}[weather]
    phase_icon = {"MORNING": "🌅", "DAY": "☀", "EVENING": "🌇", "NIGHT": "🌙"}[phase]

    # Surrounding border trees (Stardew forest perimeter)
    border_trees = (
        build_tree(10, 12, 0) + build_tree(58, 6, 1) + build_tree(112, 14, 0)
        + build_tree(168, 8, 1) + build_tree(224, 14, 0) + build_tree(282, 6, 1)
        + build_tree(340, 12, 0) + build_tree(398, 8, 1) + build_tree(458, 12, 0)
        + build_tree(518, 6, 1) + build_tree(578, 14, 0) + build_tree(636, 8, 1)
        + build_tree(10, 260, 1) + build_tree(12, 540, 0) + build_tree(14, 650, 1)
        + build_tree(842, 270, 0) + build_tree(844, 580, 1) + build_tree(840, 960, 0)
        + build_tree(20, 975, 0) + build_tree(82, 990, 1) + build_tree(775, 985, 1)
    )

    lamps = (
        build_lamp(258, 326, lights_on)
        + build_lamp(556, 326, lights_on)
        + build_lamp(556, 658, lights_on)
        + build_lamp(374, 742, lights_on)
        + build_lamp(526, 742, lights_on)
    )

    # Nighttime glowing light pools rendered ABOVE the night overlay so they shine warmly!
    night_lights = ""
    if lights_on:
        night_lights = """
        <g>
          <circle cx="150" cy="222" r="54" fill="url(#warmGlow)" />
          <circle cx="242" cy="222" r="54" fill="url(#warmGlow)" />
          <circle cx="510" cy="210" r="68" fill="url(#greenhouseGlow)" />
          <circle cx="770" cy="190" r="68" fill="url(#arcaneGlow)" />
          <circle cx="715" cy="525" r="56" fill="url(#warmGlow)" />
          <circle cx="235" cy="952" r="62" fill="url(#fireGlow)" />
          <circle cx="264" cy="334" r="44" fill="url(#warmGlow)" />
          <circle cx="562" cy="334" r="44" fill="url(#warmGlow)" />
          <circle cx="562" cy="666" r="44" fill="url(#warmGlow)" />
          <circle cx="380" cy="750" r="44" fill="url(#warmGlow)" />
          <circle cx="532" cy="750" r="44" fill="url(#warmGlow)" />
        </g>"""

    # Grass texture tufts
    rng_g = random.Random(123)
    grass_tufts = []
    for _ in range(95):
        gx = rng_g.randint(25, WIDTH - 25)
        gy = rng_g.randint(90, HEIGHT - 25)
        if 785 <= gy <= 905:
            continue
        grass_tufts.append(f'<rect x="{gx}" y="{gy}" width="4" height="3" fill="#4f9d4c" />')
        grass_tufts.append(f'<rect x="{gx+4}" y="{gy+2}" width="3" height="2" fill="#74c25d" />')

    # Flowers scattered on grass
    flower_cols = ["#facc15", "#f472b6", "#ffffff", "#60a5fa", "#fb923c"]
    flowers = []
    for i in range(28):
        fx = rng_g.randint(45, WIDTH - 45)
        fy = rng_g.randint(110, HEIGHT - 35)
        if 780 <= fy <= 910 or (70 <= fx <= 510 and 385 <= fy <= 655):
            continue
        fc = flower_cols[i % len(flower_cols)]
        flowers.append(f'<rect x="{fx}" y="{fy}" width="5" height="5" fill="{fc}" />')
        flowers.append(f'<rect x="{fx+1}" y="{fy+1}" width="3" height="3" fill="#fef08a" />')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="TanPPhat Stardew Valley Living 2D World">
  <defs>
    <radialGradient id="warmGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fde047" stop-opacity="0.65" />
      <stop offset="55%" stop-color="#f59e0b" stop-opacity="0.2" />
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="fireGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fb923c" stop-opacity="0.8" />
      <stop offset="55%" stop-color="#ea580c" stop-opacity="0.25" />
      <stop offset="100%" stop-color="#ea580c" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="arcaneGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.75" />
      <stop offset="55%" stop-color="#818cf8" stop-opacity="0.25" />
      <stop offset="100%" stop-color="#818cf8" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="greenhouseGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#86efac" stop-opacity="0.55" />
      <stop offset="60%" stop-color="#22c55e" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#22c55e" stop-opacity="0" />
    </radialGradient>
    <clipPath id="mapClip">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="18" />
    </clipPath>
  </defs>

  <style>
    .px {{ shape-rendering: crispEdges; }}
    .smoke1 {{ animation: rise 3.4s ease-out infinite; }}
    .smoke2 {{ animation: rise 3.4s ease-out infinite 1.1s; }}
    .smoke3 {{ animation: rise 3.4s ease-out infinite 2.2s; }}
    .bob {{ animation: bobStep 0.42s steps(2) infinite; }}
    .hero-patrol {{ animation: heroLoop 26s linear infinite; }}
    .villager1 {{ animation: townWalkA 14s linear infinite; }}
    .villager2 {{ animation: townWalkB 17s linear infinite; }}
    .chick1 {{ animation: peckA 7s ease-in-out infinite; }}
    .chick2 {{ animation: peckB 9s ease-in-out infinite 1.2s; }}
    .chick3 {{ animation: peckC 8s ease-in-out infinite 2.5s; }}
    .cat-tail {{ animation: wag 1.4s ease-in-out infinite; transform-origin: 342px 274px; }}
    .flame1 {{ animation: flicker 0.48s ease-in-out infinite alternate; }}
    .flame2 {{ animation: flicker 0.36s ease-in-out infinite alternate 0.16s; }}
    .hammer {{ animation: strike 1.1s ease-in-out infinite; transform-origin: 742px 544px; }}
    .spark {{ animation: popSpark 1.1s ease-out infinite 0.45s; }}
    .ff1 {{ animation: floatA 5.2s ease-in-out infinite; }}
    .ff2 {{ animation: floatB 6.4s ease-in-out infinite 1.1s; }}
    .ff3 {{ animation: floatA 4.6s ease-in-out infinite 2.2s; }}
    .ff4 {{ animation: floatB 5.8s ease-in-out infinite 0.6s; }}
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
      font-size: 9px;
      fill: #fef3c7;
    }}
    @keyframes rise {{
      0% {{ transform: translate(0px, 0px) scale(0.8); opacity: 0.85; }}
      65% {{ transform: translate(10px, -26px) scale(1.25); opacity: 0.45; }}
      100% {{ transform: translate(18px, -50px) scale(1.6); opacity: 0; }}
    }}
    @keyframes bobStep {{
      0% {{ transform: translateY(0px); }}
      100% {{ transform: translateY(-2.5px); }}
    }}
    @keyframes heroLoop {{
      0%   {{ transform: translate(192px, 318px); }}
      18%  {{ transform: translate(555px, 318px); }}
      42%  {{ transform: translate(555px, 685px); }}
      56%  {{ transform: translate(446px, 685px); }}
      70%  {{ transform: translate(446px, 922px); }}
      82%  {{ transform: translate(446px, 685px); }}
      92%  {{ transform: translate(192px, 685px); }}
      100% {{ transform: translate(192px, 318px); }}
    }}
    @keyframes townWalkA {{
      0%, 100% {{ transform: translate(605px, 665px); }}
      48% {{ transform: translate(780px, 665px); }}
      50% {{ transform: translate(780px, 665px) scaleX(-1); }}
      98% {{ transform: translate(605px, 665px) scaleX(-1); }}
    }}
    @keyframes townWalkB {{
      0%, 100% {{ transform: translate(665px, 338px); }}
      48% {{ transform: translate(810px, 338px); }}
      50% {{ transform: translate(810px, 338px) scaleX(-1); }}
      98% {{ transform: translate(665px, 338px) scaleX(-1); }}
    }}
    @keyframes peckA {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      45% {{ transform: translate(34px, 12px); }}
      75% {{ transform: translate(18px, -6px); }}
    }}
    @keyframes peckB {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50% {{ transform: translate(-28px, 10px); }}
    }}
    @keyframes peckC {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      40% {{ transform: translate(22px, -14px); }}
      80% {{ transform: translate(-12px, 6px); }}
    }}
    @keyframes wag {{
      0%, 100% {{ transform: rotate(-14deg); }}
      50% {{ transform: rotate(22deg); }}
    }}
    @keyframes flicker {{
      0% {{ transform: scaleY(0.84); opacity: 0.85; }}
      100% {{ transform: scaleY(1.16); opacity: 1; }}
    }}
    @keyframes strike {{
      0%, 100% {{ transform: rotate(-28deg); }}
      45% {{ transform: rotate(22deg); }}
    }}
    @keyframes popSpark {{
      0%, 40% {{ opacity: 0; transform: translate(0px, 0px); }}
      55% {{ opacity: 1; transform: translate(-8px, -10px); }}
      85% {{ opacity: 0; transform: translate(-16px, 4px); }}
      100% {{ opacity: 0; }}
    }}
    @keyframes floatA {{
      0%, 100% {{ transform: translate(0px, 0px); opacity: 0.25; }}
      40% {{ transform: translate(14px, -14px); opacity: 1; }}
      75% {{ transform: translate(-10px, -22px); opacity: 0.85; }}
    }}
    @keyframes floatB {{
      0%, 100% {{ transform: translate(0px, 0px); opacity: 0.2; }}
      45% {{ transform: translate(-16px, -14px); opacity: 1; }}
      80% {{ transform: translate(10px, -6px); opacity: 0.75; }}
    }}
  </style>

  <g clip-path="url(#mapClip)">
    <!-- 1. STARDEW LUSH GREEN GRASS BASE -->
    <rect width="{WIDTH}" height="{HEIGHT}" fill="#5eb356" />
    <!-- Subtle grass patches -->
    <rect class="px" x="0" y="0" width="{WIDTH}" height="92" fill="#3a7d44" />
    <ellipse cx="220" cy="480" rx="260" ry="180" fill="#68bf5e" opacity="0.55" />
    <ellipse cx="720" cy="520" rx="200" ry="150" fill="#53a34d" opacity="0.45" />
    <g class="px">{"".join(grass_tufts)}{"".join(flowers)}</g>

    <!-- 2. DIRT & COBBLESTONE PATHS (CONNECTING ALL ZONES) -->
    <g class="px">
      <!-- Main East-West Farm Road (y=328..372) -->
      <rect x="65" y="328" width="775" height="44" fill="#d4a36a" />
      <rect x="65" y="328" width="775" height="4" fill="#b8844c" />
      <rect x="65" y="368" width="775" height="4" fill="#b8844c" />
      <!-- Vertical Road from Farmhouse down to River -->
      <rect x="178" y="275" width="44" height="445" fill="#d4a36a" />
      <!-- Vertical Plaza Road (x=540..584) -->
      <rect x="540" y="260" width="44" height="460" fill="#d4a36a" />
      <!-- Lower Riverside Road (y=676..718) -->
      <rect x="178" y="676" width="640" height="42" fill="#d4a36a" />
      <!-- Path to Bridge (x=428..480) -->
      <rect x="428" y="718" width="52" height="270" fill="#d4a36a" />
      <!-- Cobblestone stepping tiles -->
      <rect x="190" y="340" width="18" height="12" fill="#e6be8a" />
      <rect x="280" y="346" width="22" height="12" fill="#c7955c" />
      <rect x="420" y="338" width="20" height="12" fill="#e6be8a" />
      <rect x="640" y="344" width="24" height="12" fill="#c7955c" />
      <rect x="552" y="450" width="20" height="14" fill="#e6be8a" />
      <rect x="550" y="570" width="22" height="14" fill="#c7955c" />
      <rect x="310" y="690" width="24" height="12" fill="#e6be8a" />
      <rect x="670" y="688" width="22" height="12" fill="#e6be8a" />
    </g>

    <!-- 3. NORTH-WEST ZONE: TANPPHAT'S STARDEW FARMHOUSE (x=86, y=106) -->
    <g class="px" transform="translate(86, 106)">
      <!-- Drop shadow -->
      <rect x="12" y="168" width="212" height="14" fill="#000000" opacity="0.22" />
      <!-- Rising chimney smoke -->
      <rect class="smoke1" x="180" y="-6" width="12" height="12" fill="#f1f5f9" rx="3" />
      <rect class="smoke2" x="184" y="-6" width="10" height="10" fill="#cbd5e1" rx="3" />
      <rect class="smoke3" x="178" y="-6" width="13" height="13" fill="#ffffff" rx="3" />
      <!-- Stone Chimney -->
      <rect x="174" y="6" width="22" height="48" fill="#78716c" />
      <rect x="170" y="6" width="30" height="6" fill="#57534e" />
      <!-- Wooden Porch & Steps -->
      <rect x="14" y="144" width="206" height="28" fill="#a16207" />
      <rect x="14" y="144" width="206" height="5" fill="#ca8a04" />
      <rect x="92" y="166" width="44" height="14" fill="#854d0e" />
      <!-- Timber House Walls -->
      <rect x="18" y="72" width="198" height="76" fill="#d97706" />
      <rect x="24" y="76" width="186" height="68" fill="#f59e0b" />
      <!-- Horizontal wooden log planks -->
      <rect x="24" y="92" width="186" height="3" fill="#b45309" />
      <rect x="24" y="108" width="186" height="3" fill="#b45309" />
      <rect x="24" y="124" width="186" height="3" fill="#b45309" />
      <!-- Classic Stardew Red-Brown Shingled Roof -->
      <polygon points="0,78 117,12 234,78" fill="#991b1b" />
      <polygon points="10,78 117,20 224,78" fill="#b91c1c" />
      <rect x="0" y="74" width="234" height="7" fill="#7f1d1d" />
      <!-- Roof Dormer Window -->
      <rect x="98" y="34" width="38" height="30" fill="#78350f" />
      <rect x="104" y="40" width="26" height="20" fill="{win_col}" />
      <!-- Front Door -->
      <rect x="98" y="100" width="34" height="48" fill="#78350f" />
      <rect x="103" y="105" width="24" height="43" fill="#92400e" />
      <rect x="120" y="126" width="4" height="4" fill="#facc15" />
      <!-- Glowing Windows + Flowerboxes -->
      <rect x="38" y="96" width="38" height="32" fill="#451a03" />
      <rect x="42" y="100" width="30" height="24" fill="{win_col}" />
      <rect x="56" y="100" width="2" height="24" fill="#78350f" />
      <rect x="42" y="111" width="30" height="2" fill="#78350f" />
      <rect x="36" y="128" width="42" height="8" fill="#78350f" />
      <rect x="40" y="124" width="6" height="5" fill="#f472b6" />
      <rect x="52" y="124" width="6" height="5" fill="#facc15" />
      <rect x="64" y="124" width="6" height="5" fill="#ef4444" />

      <rect x="156" y="96" width="38" height="32" fill="#451a03" />
      <rect x="160" y="100" width="30" height="24" fill="{win_col}" />
      <rect x="174" y="100" width="2" height="24" fill="#78350f" />
      <rect x="160" y="111" width="30" height="2" fill="#78350f" />
      <rect x="154" y="128" width="42" height="8" fill="#78350f" />
      <rect x="158" y="124" width="6" height="5" fill="#38bdf8" />
      <rect x="170" y="124" width="6" height="5" fill="#facc15" />
      <rect x="182" y="124" width="6" height="5" fill="#f472b6" />
      <!-- Mailbox & Shipping Bin -->
      <rect x="236" y="138" width="6" height="28" fill="#78350f" />
      <rect x="230" y="126" width="18" height="14" fill="#64748b" />
      <rect x="242" y="122" width="4" height="8" fill="#ef4444">
        <animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite" />
      </rect>
      <!-- Stardew Shipping Bin -->
      <rect x="260" y="138" width="36" height="28" fill="#78350f" />
      <rect x="264" y="142" width="28" height="20" fill="#a16207" />
      <rect x="258" y="134" width="40" height="6" fill="#92400e" />
    </g>

    <!-- PIXEL CAT WITH RED SCARF BY WATER BOWL (x=326, y=268) -->
    <g class="px">
      <!-- Water bowl -->
      <rect x="356" y="274" width="16" height="10" fill="#92400e" />
      <rect x="359" y="276" width="10" height="5" fill="#38bdf8" />
      <!-- Cat -->
      <rect class="cat-tail" x="342" y="272" width="11" height="3" fill="#94a3b8" />
      <rect x="326" y="268" width="16" height="14" fill="#cbd5e1" />
      <rect x="328" y="270" width="12" height="10" fill="#e2e8f0" />
      <rect x="325" y="267" width="18" height="4" fill="#ef4444" />
      <rect x="327" y="271" width="4" height="6" fill="#dc2626" />
      <rect x="326" y="256" width="16" height="11" fill="#cbd5e1" />
      <rect x="326" y="253" width="4" height="4" fill="#94a3b8" />
      <rect x="338" y="253" width="4" height="4" fill="#94a3b8" />
      <rect x="330" y="260" width="2" height="2" fill="#0f172a">
        <animate attributeName="height" values="2;2;0;2" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite" />
      </rect>
      <rect x="337" y="260" width="2" height="2" fill="#0f172a">
        <animate attributeName="height" values="2;2;0;2" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite" />
      </rect>
    </g>

    <!-- 4. NORTH-CENTER: STARDEW GREENHOUSE (x=428, y=132) -->
    <g class="px" transform="translate(428, 132)">
      <rect x="6" y="128" width="152" height="12" fill="#000000" opacity="0.2" />
      <!-- Brick base -->
      <rect x="10" y="96" width="144" height="36" fill="#9a3412" />
      <rect x="14" y="100" width="136" height="28" fill="#c2410c" />
      <!-- Glass dome & panels -->
      <rect x="10" y="34" width="144" height="64" fill="#bae6fd" opacity="0.82" />
      <polygon points="6,36 82,2 158,36" fill="#7dd3fc" opacity="0.85" />
      <!-- Plants glowing inside greenhouse -->
      <rect x="24" y="66" width="24" height="28" fill="#16a34a" />
      <rect x="62" y="58" width="32" height="36" fill="#22c55e" />
      <rect x="108" y="68" width="28" height="26" fill="#15803d" />
      <!-- Glass frame mullions -->
      <rect x="10" y="34" width="144" height="4" fill="#475569" />
      <rect x="10" y="64" width="144" height="3" fill="#475569" />
      <rect x="46" y="34" width="4" height="64" fill="#475569" />
      <rect x="80" y="12" width="4" height="86" fill="#475569" />
      <rect x="114" y="34" width="4" height="64" fill="#475569" />
      <!-- Door -->
      <rect x="66" y="90" width="32" height="42" fill="#78350f" />
      <rect x="70" y="94" width="24" height="38" fill="#bae6fd" opacity="0.8" />
    </g>

    <!-- 5. NORTH-EAST: WIZARD / RUA-BOT TOWER (x=712, y=106) -->
    <g class="px" transform="translate(712, 106)">
      <ellipse cx="58" cy="180" rx="48" ry="12" fill="#000000" opacity="0.24" />
      <!-- Levitating Crystal -->
      <g>
        <animateTransform attributeName="transform" type="translate" values="0,0; 0,-8; 0,0" dur="2.6s" repeatCount="indefinite" />
        <circle cx="58" cy="8" r="28" fill="url(#arcaneGlow)" />
        <polygon points="58,-10 70,8 58,26 46,8" fill="#38bdf8" />
        <polygon points="58,-4 65,8 58,20 51,8" fill="#e0f2fe" />
      </g>
      <!-- Pointed Wizard Roof -->
      <polygon points="10,76 58,14 106,76" fill="#4c1d95" />
      <polygon points="18,76 58,24 98,76" fill="#6d28d9" />
      <rect x="8" y="72" width="100" height="7" fill="#3b0764" />
      <!-- Stone Tower -->
      <rect x="22" y="79" width="72" height="102" fill="#475569" />
      <rect x="28" y="79" width="60" height="102" fill="#64748b" />
      <rect x="32" y="94" width="14" height="6" fill="#475569" />
      <rect x="64" y="114" width="14" height="6" fill="#475569" />
      <!-- Magic Window -->
      <rect x="46" y="98" width="24" height="32" fill="#1e1b4b" />
      <rect x="49" y="101" width="18" height="26" fill="#38bdf8">
        <animate attributeName="opacity" values="0.72;1;0.72" dur="2.1s" repeatCount="indefinite" />
      </rect>
      <!-- Door -->
      <rect x="44" y="148" width="28" height="33" fill="#3b0764" />
      <rect x="48" y="152" width="20" height="29" fill="#581c87" />
      <text x="35" y="142" class="sign">RUA-BOT</text>
    </g>

    <!-- 6. CENTRAL-WEST: STARDEW CROP FARM, SPRINKLERS & CHICKEN COOP -->
    <!-- Wooden Fence around Farm (x=66..512, y=396..660) -->
    <g class="px" fill="#854d0e">
      <rect x="66" y="396" width="446" height="6" />
      <rect x="66" y="654" width="446" height="6" />
      <rect x="66" y="396" width="6" height="264" />
      <rect x="506" y="396" width="6" height="264" />
    </g>

    <!-- 4 Rich Crop Patches -->
    {build_crop_patch(86, 418, "parsnip")}
    {build_crop_patch(204, 418, "strawberry")}
    {build_crop_patch(86, 514, "pumpkin")}
    {build_crop_patch(204, 514, "sunflower")}

    <!-- Animated Watering Sprinkler between plots (x=190, y=496) -->
    <g class="px" transform="translate(188, 494)">
      <rect x="0" y="0" width="12" height="12" fill="#475569" />
      <rect x="3" y="3" width="6" height="6" fill="#facc15" />
      <circle cx="6" cy="6" r="18" fill="none" stroke="#bae6fd" stroke-width="2" stroke-dasharray="4 6">
        <animate attributeName="r" values="6;26" dur="1.8s" repeatCount="indefinite" />
        <animate attributeName="opacity" values="0.9;0" dur="1.8s" repeatCount="indefinite" />
      </circle>
    </g>

    <!-- Stardew Scarecrow (x=316, y=462) -->
    <g class="px" transform="translate(316, 462)">
      <rect x="10" y="22" width="4" height="32" fill="#78350f" />
      <rect x="0" y="26" width="24" height="4" fill="#78350f" />
      <rect x="6" y="24" width="12" height="16" fill="#2563eb" />
      <rect x="6" y="12" width="12" height="12" fill="#f97316" />
      <rect x="4" y="8" width="16" height="5" fill="#92400e" />
      <rect x="8" y="16" width="2" height="2" fill="#0f172a" />
      <rect x="14" y="16" width="2" height="2" fill="#0f172a" />
    </g>

    <!-- CHICKEN COOP + 3 WALKING PIXEL CHICKENS (x=358, y=416) -->
    <g class="px" transform="translate(358, 416)">
      <rect x="8" y="102" width="126" height="10" fill="#000000" opacity="0.2" />
      <!-- Coop walls -->
      <rect x="12" y="48" width="118" height="58" fill="#d97706" />
      <rect x="16" y="52" width="110" height="50" fill="#f59e0b" />
      <!-- Curved Barn Roof -->
      <polygon points="4,52 34,12 108,12 138,52" fill="#b45309" />
      <polygon points="10,52 38,18 104,18 132,52" fill="#ca8a04" />
      <!-- Coop Doors -->
      <rect x="28" y="72" width="28" height="34" fill="#78350f" />
      <rect x="84" y="80" width="24" height="26" fill="#451a03" />
      <rect x="66" y="64" width="12" height="12" fill="{win_col}" />
    </g>

    <!-- 3 Animated Chickens pecking in yard (y=550..635) -->
    <g class="chick1 px" transform="translate(362, 558)">
      <rect x="2" y="4" width="12" height="10" fill="#ffffff" />
      <rect x="10" y="0" width="6" height="6" fill="#ffffff" />
      <rect x="12" y="-2" width="3" height="3" fill="#ef4444" />
      <rect x="16" y="2" width="3" height="2" fill="#f59e0b" />
      <rect x="5" y="14" width="2" height="3" fill="#f59e0b" />
      <rect x="9" y="14" width="2" height="3" fill="#f59e0b" />
    </g>
    <g class="chick2 px" transform="translate(432, 586)">
      <rect x="2" y="4" width="12" height="10" fill="#d97706" />
      <rect x="0" y="0" width="6" height="6" fill="#b45309" />
      <rect x="2" y="-2" width="3" height="3" fill="#ef4444" />
      <rect x="-3" y="2" width="3" height="2" fill="#facc15" />
      <rect x="5" y="14" width="2" height="3" fill="#f59e0b" />
      <rect x="9" y="14" width="2" height="3" fill="#f59e0b" />
    </g>
    <g class="chick3 px" transform="translate(388, 614)">
      <rect x="2" y="4" width="12" height="10" fill="#fef3c7" />
      <rect x="10" y="0" width="6" height="6" fill="#fef3c7" />
      <rect x="12" y="-2" width="3" height="3" fill="#ef4444" />
      <rect x="16" y="2" width="3" height="2" fill="#f59e0b" />
    </g>

    <!-- 7. CENTRAL-EAST: PELICAN PLAZA, ITEM SHOP & BLACKSMITH -->
    <!-- Cobblestone Town Square (x=602..838, y=396..656) -->
    <g class="px">
      <rect x="602" y="396" width="236" height="260" fill="#cbd5e1" rx="8" />
      <rect x="608" y="402" width="224" height="248" fill="#94a3b8" rx="6" />
      <rect x="614" y="408" width="212" height="236" fill="#cbd5e1" />
    </g>

    <!-- Pierre's / Item Shop Stall (x=624, y=418) -->
    <g class="px" transform="translate(624, 418)">
      <rect x="6" y="20" width="6" height="52" fill="#78350f" />
      <rect x="124" y="20" width="6" height="52" fill="#78350f" />
      <rect x="0" y="6" width="136" height="18" fill="#dc2626" />
      <rect x="18" y="6" width="16" height="18" fill="#fef3c7" />
      <rect x="52" y="6" width="16" height="18" fill="#fef3c7" />
      <rect x="86" y="6" width="16" height="18" fill="#fef3c7" />
      <rect x="120" y="6" width="16" height="18" fill="#fef3c7" />
      <!-- Merchant NPC -->
      <g class="bob">
        <rect x="62" y="30" width="12" height="10" fill="#fed7aa" />
        <rect x="60" y="26" width="16" height="5" fill="#15803d" />
        <rect x="60" y="40" width="16" height="12" fill="#b45309" />
      </g>
      <rect x="4" y="48" width="128" height="26" fill="#92400e" />
      <rect x="4" y="48" width="128" height="4" fill="#b45309" />
      <text x="34" y="66" class="sign">SEED SHOP</text>
    </g>

    <!-- Blacksmith Forge + Hammering Clint NPC (x=624, y=514) -->
    <g class="px" transform="translate(624, 514)">
      <rect x="8" y="20" width="184" height="86" fill="#475569" />
      <rect x="12" y="24" width="176" height="78" fill="#64748b" />
      <polygon points="0,24 100,-2 200,24" fill="#334155" />
      <!-- Glowing Furnace -->
      <rect x="136" y="54" width="36" height="44" fill="#1e293b" />
      <rect x="142" y="60" width="24" height="32" fill="#f97316">
        <animate attributeName="fill" values="#f97316;#facc15;#ea580c;#f97316" dur="1.3s" repeatCount="indefinite" />
      </rect>
      <!-- Anvil & Blacksmith -->
      <rect x="84" y="80" width="24" height="8" fill="#1e293b" />
      <rect x="90" y="88" width="12" height="10" fill="#0f172a" />
      <rect x="108" y="60" width="10" height="10" fill="#fed7aa" />
      <rect x="107" y="56" width="12" height="5" fill="#78350f" />
      <rect x="106" y="70" width="14" height="18" fill="#334155" />
      <rect x="26" y="60" width="34" height="26" fill="#1e293b" />
      <rect x="29" y="63" width="28" height="20" fill="{win_col}" />
    </g>
    <g class="hammer px">
      <rect x="724" y="592" width="16" height="3" fill="#78350f" />
      <rect x="720" y="588" width="7" height="10" fill="#cbd5e1" />
    </g>
    <g class="spark px">
      <rect x="724" y="598" width="3" height="3" fill="#fef08a" />
      <rect x="718" y="594" width="3" height="3" fill="#fb923c" />
    </g>

    <!-- 8. SOUTH ZONE: SHIMMERING RIVER, BRIDGE, DOCK & CAMPFIRE -->
    <g class="px">
      <!-- Riverbank & Water (y=792..902) -->
      <path d="M0,796 Q225,776 450,798 T900,792 L900,906 Q675,920 450,900 T0,908 Z" fill="#0369a1" />
      <path d="M0,806 Q225,786 450,808 T900,802 L900,894 Q675,908 450,888 T0,896 Z" fill="#0ea5e9" />
      <!-- Flowing water highlights -->
      <g fill="#bae6fd" opacity="0.72">
        <rect x="20" y="828" width="38" height="3"><animate attributeName="x" values="-40;920" dur="8.5s" repeatCount="indefinite" /></rect>
        <rect x="260" y="862" width="46" height="3"><animate attributeName="x" values="-50;920" dur="10s" begin="-3s" repeatCount="indefinite" /></rect>
        <rect x="580" y="838" width="34" height="3"><animate attributeName="x" values="-40;920" dur="7.5s" begin="-5s" repeatCount="indefinite" /></rect>
        <rect x="720" y="874" width="42" height="3"><animate attributeName="x" values="-50;920" dur="9.2s" begin="-1.5s" repeatCount="indefinite" /></rect>
      </g>
      <!-- Lily pads & lotus -->
      <ellipse cx="145" cy="836" rx="14" ry="8" fill="#15803d" />
      <rect x="142" y="831" width="6" height="5" fill="#f472b6" />
      <ellipse cx="765" cy="856" rx="16" ry="9" fill="#16a34a" />
      <rect x="762" y="851" width="6" height="5" fill="#fbcfe8" />
    </g>

    <!-- WOODEN BRIDGE OVER RIVER (x=422, y=780) -->
    <g class="px" transform="translate(422, 780)">
      <rect x="0" y="0" width="64" height="136" fill="#78350f" />
      <rect x="6" y="0" width="52" height="136" fill="#a16207" />
      <rect x="6" y="16" width="52" height="3" fill="#78350f" />
      <rect x="6" y="34" width="52" height="3" fill="#78350f" />
      <rect x="6" y="52" width="52" height="3" fill="#78350f" />
      <rect x="6" y="70" width="52" height="3" fill="#78350f" />
      <rect x="6" y="88" width="52" height="3" fill="#78350f" />
      <rect x="6" y="106" width="52" height="3" fill="#78350f" />
      <rect x="6" y="124" width="52" height="3" fill="#78350f" />
      <!-- Side rails -->
      <rect x="0" y="0" width="6" height="136" fill="#92400e" />
      <rect x="58" y="0" width="6" height="136" fill="#92400e" />
    </g>

    <!-- FISHERMAN ON WOODEN DOCK (x=616, y=754) -->
    <g class="px" transform="translate(616, 754)">
      <rect x="0" y="28" width="52" height="36" fill="#78350f" />
      <rect x="4" y="30" width="44" height="30" fill="#a16207" />
      <!-- Fisherman NPC -->
      <rect x="18" y="14" width="14" height="4" fill="#facc15" />
      <rect x="21" y="18" width="8" height="7" fill="#fed7aa" />
      <rect x="20" y="25" width="10" height="12" fill="#0284c7" />
      <!-- Fishing rod & bobbing float -->
      <line x1="28" y1="28" x2="58" y2="56" stroke="#78350f" stroke-width="2.5" />
      <line x1="58" y1="56" x2="58" y2="108" stroke="#e2e8f0" stroke-width="1" />
      <rect x="56" y="106" width="5" height="5" fill="#ef4444">
        <animate attributeName="y" values="105;109;105" dur="1.7s" repeatCount="indefinite" />
      </rect>
    </g>

    <!-- RIVERSIDE CAMPFIRE & LOGS (x=220, y=940) -->
    <g class="px" transform="translate(220, 940)">
      <rect x="4" y="18" width="24" height="6" fill="#78350f" />
      <rect x="8" y="14" width="16" height="6" fill="#451a03" />
      <g class="flame1" style="transform-origin: 16px 18px;">
        <rect x="8" y="5" width="16" height="13" fill="#f97316" />
        <rect x="11" y="1" width="10" height="7" fill="#fb923c" />
      </g>
      <g class="flame2" style="transform-origin: 16px 18px;">
        <rect x="11" y="8" width="10" height="9" fill="#facc15" />
        <rect x="14" y="5" width="4" height="4" fill="#fef08a" />
      </g>
      <!-- Sitting logs -->
      <rect x="-26" y="14" width="18" height="10" fill="#92400e" />
      <rect x="40" y="14" width="18" height="10" fill="#92400e" />
    </g>

    <!-- 9. STREETLAMPS & PERIMETER TREES -->
    {lamps}
    {border_trees}

    <!-- 10. LIVING WALKING NPCs -->
    <!-- MAIN HERO: TANPPHAT PATROLLING THE WHOLE VILLAGE -->
    <g class="hero-patrol px">
      <g class="bob">
        <ellipse cx="10" cy="30" rx="9" ry="3.5" fill="#000000" opacity="0.32" />
        <rect x="0" y="12" width="5" height="12" fill="#7c3aed" />
        <rect x="5" y="22" width="4" height="8" fill="#1e293b" />
        <rect x="11" y="22" width="4" height="8" fill="#1e293b" />
        <rect x="4" y="11" width="12" height="12" fill="#0ea5e9" />
        <rect x="5" y="1" width="10" height="10" fill="#fed7aa" />
        <rect x="3" y="-1" width="14" height="4" fill="#facc15" />
        <rect x="6" y="-3" width="8" height="3" fill="#eab308" />
        <rect x="11" y="5" width="2" height="2" fill="#0f172a" />
      </g>
    </g>

    <!-- VILLAGER NPC 1 (Walking South Plaza) -->
    <g class="villager1 px">
      <g class="bob">
        <ellipse cx="9" cy="28" rx="8" ry="3" fill="#000000" opacity="0.28" />
        <rect x="5" y="21" width="3" height="7" fill="#334155" />
        <rect x="10" y="21" width="3" height="7" fill="#334155" />
        <rect x="4" y="10" width="10" height="11" fill="#ec4899" />
        <rect x="5" y="1" width="8" height="9" fill="#fed7aa" />
        <rect x="4" y="-1" width="10" height="4" fill="#7c2d12" />
      </g>
    </g>

    <!-- VILLAGER NPC 2 (Walking East Road near Wizard Tower) -->
    <g class="villager2 px">
      <g class="bob">
        <ellipse cx="9" cy="28" rx="8" ry="3" fill="#000000" opacity="0.28" />
        <rect x="5" y="21" width="3" height="7" fill="#1e293b" />
        <rect x="10" y="21" width="3" height="7" fill="#1e293b" />
        <rect x="4" y="10" width="10" height="11" fill="#16a34a" />
        <rect x="5" y="1" width="8" height="9" fill="#fed7aa" />
        <rect x="4" y="-1" width="10" height="4" fill="#334155" />
      </g>
    </g>

    <!-- 11. REAL-TIME LIGHTING OVERLAY + WARM NIGHT GLOWS + WEATHER -->
    <rect width="{WIDTH}" height="{HEIGHT}" fill="{ov_color}" opacity="{ov_op}" />
    {night_lights}
    {build_weather_fx(weather, phase)}

    <!-- 12. CLASSIC STARDEW VALLEY WOODEN HUD -->
    <!-- Top-Left Profile Badge -->
    <g class="px" transform="translate(18, 16)">
      <rect x="0" y="0" width="292" height="58" rx="8" fill="#78350f" />
      <rect x="4" y="4" width="284" height="50" rx="6" fill="#b45309" />
      <rect x="8" y="8" width="276" height="42" rx="4" fill="#451a03" fill-opacity="0.82" />
      <circle cx="24" cy="24" r="4.5" fill="#22c55e">
        <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite" />
      </circle>
      <text x="36" y="28" class="hud-tag">TANPPHAT&apos;S VALLEY  •  LV.99</text>
      <text x="36" y="44" class="sign">Python • JS • Bot • Web/CRM • rua-bot</text>
    </g>

    <!-- Top-Right Authentic Stardew Valley Clock / Season / Gold Panel -->
    <g class="px" transform="translate(692, 16)">
      <rect x="0" y="0" width="190" height="96" rx="8" fill="#78350f" />
      <rect x="4" y="4" width="182" height="88" rx="6" fill="#d97706" />
      <rect x="8" y="8" width="174" height="80" rx="4" fill="#fef3c7" />
      <!-- Dividers -->
      <rect x="8" y="34" width="174" height="2" fill="#d97706" />
      <rect x="8" y="62" width="174" height="2" fill="#d97706" />
      <!-- Row 1: Day & Season -->
      <text x="18" y="26" class="hud-main">{day_abbr} {day_num} ({season})</text>
      <!-- Row 2: Live Clock & Weather -->
      <text x="18" y="53" class="hud-main">{phase_icon} {time_12}  {weather_icon}</text>
      <!-- Row 3: Gold (Contributions) -->
      <text x="18" y="80" class="hud-gold">🪙 3,907g  •  LIVE</text>
    </g>

    <!-- Bottom-Right Stardew Energy Bar -->
    <g class="px" transform="translate(854, 948)">
      <rect x="0" y="0" width="26" height="112" rx="6" fill="#78350f" />
      <rect x="4" y="4" width="18" height="104" rx="4" fill="#1e293b" />
      <rect x="6" y="18" width="14" height="88" rx="2" fill="#22c55e" />
      <rect x="6" y="18" width="5" height="88" fill="#4ade80" />
      <text x="9" y="15" class="sign">E</text>
    </g>

    <!-- Wooden Map Border -->
    <rect x="2" y="2" width="{WIDTH-4}" height="{HEIGHT-4}" rx="16" fill="none" stroke="#78350f" stroke-width="4" />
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
    print(f"Generated Stardew World {out_path} ({WIDTH}x{HEIGHT}) for {now.strftime('%H:%M ICT')} [{get_phase(now.hour)}, {get_weather(now)}]")


if __name__ == "__main__":
    main()
