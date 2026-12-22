#!/usr/bin/env python3
"""
Generates an Isometric 3D + Animated SVG GitHub Profile Showcase (960x760)
for TanPPhat, inspired by the Block Party voxel aesthetic:
- 3D voxel-brick stacked TANPPHAT. title
- Dark high-contrast concert/village hero with diagonal stage spotlights
- Live GitHub Leaderboard stats (via GitHub API with offline fallback) + VN UTC+7 clock
- Isometric 3D Christmas Discord Village & DJ Stage with CSS animations:
  falling snow, flickering bonfire + rising embers, twinkling tree lights,
  animated stage equalizer, levitating Rua-Bot crystal, and bouncing voxel crowd
- Two bottom Bento cards: "The Discord Village" (vinyl tracklist) & "Enter the Live Village" (isometric stepping stones)
"""

import datetime
import json
import os
import random
import urllib.request

WIDTH = 960
HEIGHT = 760
GITHUB_USER = os.environ.get("GITHUB_USER", "TanPPhat")

# 3D Isometric projection constants
ISO_X = 14.0
ISO_Y = 7.5
ISO_Z = 14.0


def iso_pt(gx: float, gy: float, gz: float, ox: float, oy: float):
    sx = ox + (gx - gy) * ISO_X
    sy = oy + (gx + gy) * ISO_Y - gz * ISO_Z
    return sx, sy


def pts_str(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def iso_box(
    gx: float,
    gy: float,
    gz: float,
    dx: float,
    dy: float,
    dz: float,
    ox: float,
    oy: float,
    c_top: str,
    c_left: str,
    c_right: str,
    stroke: str = "none",
    stroke_w: float = 0.5,
    stud: bool = False,
    stud_color: str = "",
) -> str:
    """Draws an isometric 3D box from (gx,gy,gz) with dimensions (dx,dy,dz)."""
    p000 = iso_pt(gx, gy, gz, ox, oy)
    p100 = iso_pt(gx + dx, gy, gz, ox, oy)
    p110 = iso_pt(gx + dx, gy + dy, gz, ox, oy)
    p010 = iso_pt(gx, gy + dy, gz, ox, oy)

    p001 = iso_pt(gx, gy, gz + dz, ox, oy)
    p101 = iso_pt(gx + dx, gy, gz + dz, ox, oy)
    p111 = iso_pt(gx + dx, gy + dy, gz + dz, ox, oy)
    p011 = iso_pt(gx, gy + dy, gz + dz, ox, oy)

    s_attr = f' stroke="{stroke}" stroke-width="{stroke_w}"' if stroke != "none" else ""
    out = [
        f'<polygon points="{pts_str([p010, p110, p111, p011])}" fill="{c_left}"{s_attr}/>',
        f'<polygon points="{pts_str([p100, p110, p111, p101])}" fill="{c_right}"{s_attr}/>',
        f'<polygon points="{pts_str([p001, p101, p111, p011])}" fill="{c_top}"{s_attr}/>',
    ]
    if stud:
        sc = stud_color or c_top
        cx, cy = iso_pt(gx + dx * 0.5, gy + dy * 0.5, gz + dz, ox, oy)
        rx = min(dx, dy) * ISO_X * 0.34
        ry = rx * 0.54
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy + 1.4:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{c_right}" opacity="0.65"/>')
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy - 0.6:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{sc}"/>')
    return "\n".join(out)


def get_vietnam_now():
    tz_vn = datetime.timezone(datetime.timedelta(hours=7))
    return datetime.datetime.now(tz_vn)


def fetch_github_stats(username: str):
    """Fetches real GitHub stats when online; falls back gracefully offline."""
    stats = {
        "commits": 3927,
        "repos": 2,
        "stars": 0,
        "followers": 0,
    }
    proto = "https" + "://"
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    headers = {
        "User-Agent": "TanPPhat-World-Generator",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        req = urllib.request.Request(f"{proto}api.github.com/users/{username}", headers=headers)
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if isinstance(data.get("public_repos"), int):
                stats["repos"] = data["public_repos"]
            if isinstance(data.get("followers"), int):
                stats["followers"] = data["followers"]
    except Exception:
        pass

    try:
        req = urllib.request.Request(
            f"{proto}api.github.com/users/{username}/repos?per_page=100",
            headers=headers,
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
            if isinstance(repos, list):
                stats["stars"] = sum(r.get("stargazers_count", 0) for r in repos if isinstance(r, dict))
    except Exception:
        pass

    if token:
        try:
            gql = json.dumps(
                {
                    "query": """
                    query($login: String!) {
                      user(login: $login) {
                        contributionsCollection {
                          contributionCalendar {
                            totalContributions
                          }
                        }
                      }
                    }
                    """,
                    "variables": {"login": username},
                }
            ).encode("utf-8")
            gql_headers = dict(headers)
            gql_headers["Content-Type"] = "application/json"
            req = urllib.request.Request(f"{proto}api.github.com/graphql", data=gql, headers=gql_headers)
            with urllib.request.urlopen(req, timeout=6) as resp:
                gdata = json.loads(resp.read().decode("utf-8"))
                total = (
                    gdata.get("data", {})
                    .get("user", {})
                    .get("contributionsCollection", {})
                    .get("contributionCalendar", {})
                    .get("totalContributions")
                )
                if isinstance(total, int) and total > 0:
                    stats["commits"] = total
        except Exception:
            pass

    return stats


VOXEL_FONT = {
    "T": [
        "11111",
        "00100",
        "00100",
        "00100",
        "00100",
    ],
    "A": [
        "01110",
        "10001",
        "11111",
        "10001",
        "10001",
    ],
    "N": [
        "10001",
        "11001",
        "10101",
        "10011",
        "10001",
    ],
    "P": [
        "11110",
        "10001",
        "11110",
        "10000",
        "10000",
    ],
    "H": [
        "10001",
        "10001",
        "11111",
        "10001",
        "10001",
    ],
    ".": [
        "00",
        "00",
        "00",
        "11",
        "11",
    ],
}


def draw_voxel_word(word: str, start_x: float, start_y: float, cell: float = 13.0, depth: float = 5.5) -> str:
    """Renders 3D extruded Lego-brick letters with crisp front/right/bottom bevels."""
    parts = []
    cursor_x = start_x

    for ch in word:
        grid = VOXEL_FONT.get(ch)
        if not grid:
            cursor_x += cell * 2
            continue
        is_dot = ch == "."
        rows = len(grid)
        cols = len(grid[0])

        for r in range(rows):
            for c in range(cols - 1, -1, -1):
                if grid[r][c] != "1":
                    continue
                bx = cursor_x + c * cell
                by = start_y + r * cell

                if is_dot:
                    c_front, c_side, c_bot, c_hi = "#ef4444", "#b91c1c", "#7f1d1d", "#fca5a5"
                else:
                    if r == 0:
                        c_front, c_side, c_bot, c_hi = "#f8fafc", "#cbd5e1", "#94a3b8", "#ffffff"
                    elif r <= 2:
                        c_front, c_side, c_bot, c_hi = "#e2e8f0", "#94a3b8", "#64748b", "#f8fafc"
                    else:
                        c_front, c_side, c_bot, c_hi = "#cbd5e1", "#64748b", "#475569", "#e2e8f0"

                gap = 0.7
                w = cell - gap
                h = cell - gap
                dx = depth
                dy = depth * 0.72

                bot_pts = f"{bx:.1f},{by+h:.1f} {bx+w:.1f},{by+h:.1f} {bx+w+dx:.1f},{by+h+dy:.1f} {bx+dx:.1f},{by+h+dy:.1f}"
                side_pts = f"{bx+w:.1f},{by:.1f} {bx+w+dx:.1f},{by+dy:.1f} {bx+w+dx:.1f},{by+h+dy:.1f} {bx+w:.1f},{by+h:.1f}"

                cls = "live-dot" if is_dot else "brick-cell"
                parts.append(
                    f'<g class="{cls}">'
                    f'<polygon points="{bot_pts}" fill="{c_bot}"/>'
                    f'<polygon points="{side_pts}" fill="{c_side}"/>'
                    f'<rect x="{bx:.1f}" y="{by:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.2" fill="{c_front}" stroke="#0f172a" stroke-opacity="0.35" stroke-width="0.6"/>'
                    f'<rect x="{bx+1.4:.1f}" y="{by+1.2:.1f}" width="{w-3.0:.1f}" height="2.0" rx="0.8" fill="{c_hi}" opacity="0.85"/>'
                    f"</g>"
                )

        cursor_x += (cols + 0.9) * cell

    return "\n".join(parts)


def draw_voxel_character(
    gx: float,
    gy: float,
    gz: float,
    ox: float,
    oy: float,
    coat_top: str,
    coat_left: str,
    coat_right: str,
    hat_top: str,
    hat_left: str,
    hat_right: str,
    skin_top: str = "#fde68a",
    skin_left: str = "#fcd34d",
    skin_right: str = "#f59e0b",
    is_cat_santa: bool = False,
    bounce_cls: str = "crowd-bob",
    delay: float = 0.0,
) -> str:
    """Draws an isometric 3D Lego/Voxel character on the baseplate."""
    parts = [f'<g class="{bounce_cls}" style="animation-delay:{delay:.2f}s">']
    parts.append(iso_box(gx + 0.12, gy + 0.12, gz, 0.72, 0.72, 0.45, ox, oy, "#334155", "#1e293b", "#0f172a"))
    parts.append(iso_box(gx + 0.06, gy + 0.06, gz + 0.45, 0.84, 0.84, 0.78, ox, oy, coat_top, coat_left, coat_right))
    if is_cat_santa:
        parts.append(iso_box(gx + 0.04, gy + 0.04, gz + 1.15, 0.88, 0.88, 0.22, ox, oy, "#ef4444", "#dc2626", "#991b1b"))
        parts.append(iso_box(gx + 0.1, gy + 0.1, gz + 1.37, 0.76, 0.76, 0.68, ox, oy, "#e5e7eb", "#d1d5db", "#9ca3af"))
        ex1, ey1 = iso_pt(gx + 0.3, gy + 0.87, gz + 1.72, ox, oy)
        ex2, ey2 = iso_pt(gx + 0.62, gy + 0.87, gz + 1.72, ox, oy)
        parts.append(f'<circle cx="{ex1:.1f}" cy="{ey1:.1f}" r="1.5" fill="#0f172a"/>')
        parts.append(f'<circle cx="{ex2:.1f}" cy="{ey2:.1f}" r="1.5" fill="#0f172a"/>')
        parts.append(iso_box(gx + 0.06, gy + 0.06, gz + 2.02, 0.84, 0.84, 0.2, ox, oy, "#ffffff", "#e2e8f0", "#cbd5e1"))
        parts.append(iso_box(gx + 0.16, gy + 0.16, gz + 2.22, 0.64, 0.64, 0.34, ox, oy, "#ef4444", "#dc2626", "#991b1b"))
        parts.append(iso_box(gx + 0.28, gy + 0.28, gz + 2.56, 0.4, 0.4, 0.28, ox, oy, "#f87171", "#dc2626", "#991b1b"))
        parts.append(iso_box(gx + 0.36, gy + 0.36, gz + 2.84, 0.24, 0.24, 0.22, ox, oy, "#ffffff", "#f1f5f9", "#cbd5e1"))
    else:
        parts.append(iso_box(gx + 0.12, gy + 0.12, gz + 1.23, 0.72, 0.72, 0.62, ox, oy, skin_top, skin_left, skin_right))
        parts.append(iso_box(gx + 0.08, gy + 0.08, gz + 1.82, 0.8, 0.8, 0.3, ox, oy, hat_top, hat_left, hat_right))
    parts.append("</g>")
    return "\n".join(parts)


def build_isometric_village(ox: float, oy: float) -> str:
    """Builds the centerpiece 12x12 studded isometric Christmas Discord Stage & Village."""
    parts = []
    N = 12

    # Baseplate drop shadow
    sp0 = iso_pt(0, 0, -0.3, ox, oy + 14)
    sp1 = iso_pt(N, 0, -0.3, ox, oy + 14)
    sp2 = iso_pt(N, N, -0.3, ox, oy + 14)
    sp3 = iso_pt(0, N, -0.3, ox, oy + 14)
    parts.append(f'<polygon points="{pts_str([sp0, sp1, sp2, sp3])}" fill="#000000" opacity="0.55"/>')

    # Main 12x12 Isometric Baseplate
    parts.append(
        iso_box(0, 0, -0.55, N, N, 0.55, ox, oy, "#343642", "#22242d", "#171820", stroke="#111218", stroke_w=0.8)
    )

    # Studs + snowy corner patches
    for gx in range(N):
        for gy in range(N):
            is_snow = (gx < 4 and gy < 5) or (gx < 3 and gy > 8) or (gx > 8 and gy > 9)
            cx, cy = iso_pt(gx + 0.5, gy + 0.5, 0.0, ox, oy)
            if is_snow:
                p0 = iso_pt(gx, gy, 0.02, ox, oy)
                p1 = iso_pt(gx + 1, gy, 0.02, ox, oy)
                p2 = iso_pt(gx + 1, gy + 1, 0.02, ox, oy)
                p3 = iso_pt(gx, gy + 1, 0.02, ox, oy)
                parts.append(f'<polygon points="{pts_str([p0, p1, p2, p3])}" fill="#dbeafe" opacity="0.88"/>')
                parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy - 0.5:.1f}" rx="4.2" ry="2.2" fill="#eff6ff" opacity="0.9"/>')
            else:
                parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy + 0.9:.1f}" rx="4.2" ry="2.2" fill="#1c1e26" opacity="0.8"/>')
                parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy - 0.4:.1f}" rx="4.2" ry="2.2" fill="#464959"/>')

    # Festive front entry tile
    parts.append(iso_box(4.8, 9.2, 0.0, 1.8, 1.8, 0.12, ox, oy, "#f8fafc", "#cbd5e1", "#94a3b8"))
    parts.append(iso_box(5.2, 9.6, 0.12, 1.0, 1.0, 0.08, ox, oy, "#ef4444", "#b91c1c", "#7f1d1d"))

    # 1. BACK-LEFT: Cozy Snow-Topped Discord Lodge + Rua-Bot Crystal
    parts.append(iso_box(0.5, 0.6, 0.0, 3.6, 3.2, 0.45, ox, oy, "#64748b", "#475569", "#334155"))
    parts.append(iso_box(0.7, 0.8, 0.45, 3.2, 2.8, 2.1, ox, oy, "#92400e", "#78350f", "#5c280b"))
    parts.append(iso_box(3.85, 1.5, 1.05, 0.12, 1.1, 0.85, ox, oy, "#fef08a", "#fbbf24", "#fde047"))
    parts.append(iso_box(1.5, 3.55, 1.05, 1.1, 0.12, 0.85, ox, oy, "#fef08a", "#fde047", "#f59e0b"))
    parts.append(iso_box(0.4, 0.5, 2.55, 3.8, 3.4, 0.48, ox, oy, "#f8fafc", "#cbd5e1", "#94a3b8"))
    parts.append(iso_box(0.85, 0.95, 3.03, 2.9, 2.5, 0.48, ox, oy, "#ffffff", "#e2e8f0", "#cbd5e1"))
    parts.append(iso_box(1.35, 1.45, 3.51, 1.9, 1.5, 0.42, ox, oy, "#ffffff", "#f1f5f9", "#cbd5e1"))
    parts.append(iso_box(1.0, 1.0, 3.2, 0.65, 0.65, 1.25, ox, oy, "#991b1b", "#7f1d1d", "#450a0a"))
    smx, smy = iso_pt(1.3, 1.3, 4.6, ox, oy)
    parts.append(f'<circle class="smoke-puff" cx="{smx:.1f}" cy="{smy:.1f}" r="4.5" fill="#e2e8f0" opacity="0.45" style="animation-delay:0s"/>')
    parts.append(f'<circle class="smoke-puff" cx="{smx+4:.1f}" cy="{smy-8:.1f}" r="6.0" fill="#cbd5e1" opacity="0.32" style="animation-delay:1.4s"/>')

    # Levitating Cyan Rua-Bot Crystal
    parts.append('<g class="crystal-float">')
    parts.append(iso_box(2.0, 1.9, 4.45, 0.72, 0.72, 0.72, ox, oy, "#67e8f9", "#06b6d4", "#0e7490"))
    parts.append(iso_box(2.18, 2.08, 5.17, 0.36, 0.36, 0.36, ox, oy, "#cffafe", "#22d3ee", "#0891b2"))
    parts.append("</g>")

    # 2. BACK-RIGHT: Christmas Concert Stage + LED Equalizer + DJ TanPPhat
    parts.append(iso_box(5.2, 0.8, 0.0, 6.2, 4.6, 0.7, ox, oy, "#dc2626", "#991b1b", "#7f1d1d"))
    parts.append(iso_box(5.4, 1.0, 0.7, 5.8, 4.2, 0.15, ox, oy, "#ef4444", "#b91c1c", "#7f1d1d"))
    parts.append(iso_box(5.5, 0.9, 0.85, 5.5, 0.45, 3.85, ox, oy, "#1e293b", "#0f172a", "#020617"))

    eq_colors = ["#ef4444", "#f97316", "#facc15", "#22c55e", "#38bdf8", "#a855f7", "#ec4899", "#facc15"]
    for i, col in enumerate(eq_colors):
        bx = 5.9 + i * 0.62
        h = 1.1 + (i % 3) * 0.55
        delay = (i * 0.19) % 1.2
        parts.append(f'<g class="eq-bar" style="animation-delay:{delay:.2f}s">')
        parts.append(iso_box(bx, 1.32, 1.15, 0.42, 0.14, h, ox, oy, col, col, "#1e1b4b"))
        parts.append("</g>")

    # Twin Studio Speakers
    for sp_x, sp_y in [(4.9, 1.4), (10.3, 3.8)]:
        parts.append(iso_box(sp_x, sp_y, 0.7, 1.05, 1.05, 2.35, ox, oy, "#334155", "#1e293b", "#0f172a"))
        wx, wy = iso_pt(sp_x + 0.52, sp_y + 1.06, 2.25, ox, oy)
        wx2, wy2 = iso_pt(sp_x + 0.52, sp_y + 1.06, 1.35, ox, oy)
        parts.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="4.8" fill="#09090b" stroke="#64748b" stroke-width="1.2"/>')
        parts.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="2.2" fill="#94a3b8"/>')
        parts.append(f'<circle cx="{wx2:.1f}" cy="{wy2:.1f}" r="5.6" fill="#09090b" stroke="#64748b" stroke-width="1.2"/>')
        parts.append(f'<circle cx="{wx2:.1f}" cy="{wy2:.1f}" r="2.6" fill="#ef4444"/>')

    # DJ TanPPhat on Stage
    parts.append(
        draw_voxel_character(
            7.6, 2.1, 0.85, ox, oy,
            coat_top="#ef4444", coat_left="#dc2626", coat_right="#991b1b",
            hat_top="#ef4444", hat_left="#dc2626", hat_right="#991b1b",
            is_cat_santa=True, bounce_cls="dj-bounce", delay=0.0
        )
    )

    # DJ Booth Console
    parts.append(iso_box(6.9, 3.3, 0.85, 2.3, 0.9, 1.05, ox, oy, "#334155", "#1e293b", "#0f172a"))
    parts.append(iso_box(7.1, 3.45, 1.9, 0.75, 0.6, 0.08, ox, oy, "#38bdf8", "#0284c7", "#0369a1"))
    parts.append(iso_box(8.15, 3.45, 1.9, 0.75, 0.6, 0.08, ox, oy, "#facc15", "#eab308", "#a16207"))
    djx, djy = iso_pt(8.05, 4.22, 1.25, ox, oy)
    parts.append(
        f'<g transform="translate({djx:.1f},{djy:.1f}) skewY(28)">'
        f'<text x="0" y="0" fill="#f8fafc" font-family="ui-monospace,Consolas,monospace" '
        f'font-size="8.5" font-weight="900" text-anchor="middle">NOEL</text>'
        f"</g>"
    )

    # Floating Nameplate above DJ TanPPhat
    npx, npy = iso_pt(8.1, 1.4, 4.85, ox, oy)
    parts.append(
        f'<g class="badge-float">'
        f'<rect x="{npx - 50:.1f}" y="{npy - 13:.1f}" width="100" height="22" rx="6" fill="#0f0b10" stroke="#facc15" stroke-width="1.3"/>'
        f'<text x="{npx:.1f}" y="{npy + 1.5:.1f}" fill="#fef08a" font-family="ui-monospace,Consolas,monospace" '
        f'font-size="10.5" font-weight="800" text-anchor="middle">★ @TanPPhat</text>'
        f"</g>"
    )

    # 3. CENTER-LEFT: Giant Voxel Christmas Tree + Twinkling Lights + Gifts
    parts.append(iso_box(1.75, 5.75, 0.0, 0.7, 0.7, 0.85, ox, oy, "#78350f", "#5c280b", "#451a03"))
    parts.append(iso_box(0.8, 4.8, 0.85, 2.6, 2.6, 0.75, ox, oy, "#16a34a", "#15803d", "#14532d"))
    parts.append(iso_box(1.1, 5.1, 1.6, 2.0, 2.0, 0.72, ox, oy, "#22c55e", "#16a34a", "#166534"))
    parts.append(iso_box(1.4, 5.4, 2.32, 1.4, 1.4, 0.65, ox, oy, "#4ade80", "#22c55e", "#15803d"))
    parts.append(iso_box(1.7, 5.7, 2.97, 0.8, 0.8, 0.55, ox, oy, "#86efac", "#4ade80", "#16a34a"))
    parts.append(iso_box(1.88, 5.88, 3.55, 0.44, 0.44, 0.44, ox, oy, "#fef08a", "#facc15", "#ca8a04"))

    lights = [
        (1.0, 7.3, 1.35, "#ef4444", 0.0),
        (2.4, 7.3, 1.25, "#facc15", 0.4),
        (3.3, 6.2, 1.3, "#38bdf8", 0.8),
        (1.3, 7.0, 2.05, "#facc15", 0.6),
        (2.8, 6.8, 2.1, "#f43f5e", 1.1),
        (1.7, 6.7, 2.75, "#38bdf8", 0.2),
        (2.6, 6.1, 2.7, "#fef08a", 0.9),
    ]
    for lx, ly, lz, lc, ld in lights:
        sx, sy = iso_pt(lx, ly, lz, ox, oy)
        parts.append(
            f'<circle class="tree-light" cx="{sx:.1f}" cy="{sy:.1f}" r="2.7" fill="{lc}" style="animation-delay:{ld:.1f}s"/>'
        )

    parts.append(iso_box(0.5, 7.4, 0.0, 0.72, 0.72, 0.62, ox, oy, "#ef4444", "#dc2626", "#991b1b"))
    parts.append(iso_box(1.4, 7.8, 0.0, 0.68, 0.68, 0.52, ox, oy, "#38bdf8", "#0284c7", "#0369a1"))
    parts.append(iso_box(2.9, 7.5, 0.0, 0.65, 0.65, 0.58, ox, oy, "#facc15", "#eab308", "#a16207"))

    # 4. CENTER: Cozy Voxel Bonfire / Lo Suoi + Animated Flames & Embers
    parts.append(iso_box(4.4, 5.5, 0.0, 1.5, 1.5, 0.28, ox, oy, "#64748b", "#475569", "#334155"))
    fx, fy = iso_pt(5.15, 6.25, 0.35, ox, oy)
    parts.append(f'<ellipse cx="{fx:.1f}" cy="{fy+2:.1f}" rx="34" ry="18" fill="url(#fireGlow)"/>')
    parts.append(iso_box(4.65, 5.75, 0.25, 1.0, 1.0, 0.22, ox, oy, "#78350f", "#451a03", "#290e02"))
    parts.append('<g class="flame-flicker">')
    parts.append(iso_box(4.78, 5.88, 0.45, 0.74, 0.74, 0.68, ox, oy, "#fb923c", "#f97316", "#ea580c"))
    parts.append(iso_box(4.92, 6.02, 1.05, 0.46, 0.46, 0.55, ox, oy, "#fef08a", "#facc15", "#eab308"))
    parts.append("</g>")
    for ex_off, edelay in [(-6, 0.0), (5, 0.7), (-2, 1.4), (8, 2.1)]:
        parts.append(
            f'<rect class="ember-rise" x="{fx + ex_off:.1f}" y="{fy - 14:.1f}" width="2.8" height="2.8" rx="0.6" '
            f'fill="#fde047" style="animation-delay:{edelay:.1f}s"/>'
        )

    # 5. DISCORD CROWD (Bouncing Voxel Members)
    crowd = [
        (6.4, 5.7, "#38bdf8", "#0284c7", "#0369a1", "#facc15", "#eab308", "#ca8a04", 0.0),
        (7.9, 5.9, "#a855f7", "#9333ea", "#6b21a8", "#f472b6", "#db2777", "#9d174d", 0.25),
        (9.3, 6.1, "#22c55e", "#16a34a", "#15803d", "#ef4444", "#dc2626", "#991b1b", 0.5),
        (6.9, 7.3, "#fb923c", "#ea580c", "#c2410c", "#38bdf8", "#0284c7", "#0369a1", 0.15),
        (8.4, 7.6, "#ec4899", "#db2777", "#9d174d", "#fef08a", "#eab308", "#a16207", 0.4),
        (9.8, 7.8, "#14b8a6", "#0d9488", "#115e59", "#f8fafc", "#cbd5e1", "#94a3b8", 0.65),
        (3.8, 8.2, "#f43f5e", "#e11d48", "#9f1239", "#475569", "#334155", "#1e293b", 0.3),
        (7.7, 9.2, "#6366f1", "#4f46e5", "#3730a3", "#fb923c", "#ea580c", "#9a3412", 0.55),
    ]
    crowd.sort(key=lambda c: c[0] + c[1])
    for gx, gy, ct, cl, cr, ht, hl, hr, dly in crowd:
        parts.append(draw_voxel_character(gx, gy, 0.0, ox, oy, ct, cl, cr, ht, hl, hr, delay=dly))

    return "\n".join(parts)


def build_bottom_left_card() -> str:
    """Bento Card 1: 'The Discord Village' (Vinyl + Tracklist style)."""
    x, y, w, h = 14, 504, 458, 240
    parts = [
        f'<g transform="translate({x},{y})">',
        f'<rect width="{w}" height="{h}" rx="16" fill="#130f15" stroke="#2c2430" stroke-width="1.2"/>',
        '<circle cx="152" cy="122" r="56" fill="#18181b" stroke="#27272a" stroke-width="2"/>',
        '<circle cx="152" cy="122" r="46" fill="none" stroke="#3f3f46" stroke-width="0.8" opacity="0.6"/>',
        '<circle cx="152" cy="122" r="36" fill="none" stroke="#3f3f46" stroke-width="0.8" opacity="0.5"/>',
        '<circle cx="152" cy="122" r="20" fill="#dc2626"/>',
        '<circle cx="152" cy="122" r="5" fill="#09090b"/>',
        '<rect x="20" y="52" width="128" height="140" rx="10" fill="url(#albumBg)" stroke="#4c1d28" stroke-width="1.4"/>',
        '<text x="30" y="70" fill="#fef2f2" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="900">TANPPHAT</text>',
        '<rect x="108" y="59" width="31" height="14" rx="4" fill="#ef4444"/>',
        '<text x="123.5" y="69" fill="#ffffff" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="800" text-anchor="middle">LIVE</text>',
        '<g transform="translate(84, 152) scale(1.15)">',
        draw_voxel_character(
            -0.5, -0.5, 0.0, 0, 0,
            coat_top="#ef4444", coat_left="#dc2626", coat_right="#991b1b",
            hat_top="#ef4444", hat_left="#dc2626", hat_right="#991b1b",
            is_cat_santa=True, bounce_cls="dj-bounce", delay=0.2
        ),
        "</g>",
        '<text x="220" y="36" fill="#f8fafc" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="14.5" font-weight="800">The Discord Village</text>',
        '<text x="440" y="36" fill="#94a3b8" font-family="ui-monospace,Consolas,monospace" font-size="10" text-anchor="end">5 zones</text>',
    ]

    zones = [
        ("▶", "Xưởng Quản Gia Noel", True),
        ("02", "Hiên Nhà Giáng Sinh", False),
        ("03", "Góc Tụ Họp Giáng Sinh", False),
        ("04", "Đêm Hội Bên Lò Sưởi", False),
        ("05", "Dãy Phòng Yên Tĩnh", False),
    ]
    for i, (num, label, active) in enumerate(zones):
        ry = 52 + i * 33
        bg = "#b91c1c" if active else "#1c1720"
        fg = "#ffffff" if active else "#cbd5e1"
        num_fg = "#fef08a" if active else "#64748b"
        parts.append(f'<rect x="220" y="{ry}" width="222" height="27" rx="6" fill="{bg}"/>')
        parts.append(
            f'<text x="232" y="{ry + 17.5}" fill="{num_fg}" font-family="ui-monospace,Consolas,monospace" font-size="10" font-weight="800">{num}</text>'
        )
        parts.append(
            f'<text x="252" y="{ry + 17.5}" fill="{fg}" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="11" font-weight="600">{label}</text>'
        )
        for b in range(6):
            bh = 4 + ((i * 3 + b * 5) % 10)
            bx = 408 + b * 4.5
            bar_col = "#fecaca" if active else "#475569"
            parts.append(
                f'<rect x="{bx:.1f}" y="{ry + 20 - bh:.1f}" width="2.4" height="{bh}" rx="1" fill="{bar_col}" opacity="0.85"/>'
            )

    parts.append("</g>")
    return "\n".join(parts)


def build_bottom_right_card() -> str:
    """Bento Card 2: 'Enter the Live Village' (Isometric stepping stones -> PLAY)."""
    x, y, w, h = 488, 504, 458, 240
    parts = [
        f'<g transform="translate({x},{y})">',
        f'<rect width="{w}" height="{h}" rx="16" fill="#130f15" stroke="#2c2430" stroke-width="1.2"/>',
        '<text x="22" y="36" fill="#f8fafc" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="14.5" font-weight="800">Enter the Live Village</text>',
        '<text x="22" y="54" fill="#94a3b8" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="11">Click anywhere on this profile to open tanpphat.github.io</text>',
    ]

    steps = [
        ("01", "Cổng Thông", "Welcome", "#475569", "#334155", "#1e293b", "#ef4444"),
        ("02", "Rùa-Bot", "Workshop", "#38bdf8", "#0284c7", "#0369a1", "#22d3ee"),
        ("03", "Sảnh Cacao", "Hangout", "#22c55e", "#16a34a", "#15803d", "#4ade80"),
        ("04", "Radio Mixi", "Voice Stage", "#a855f7", "#9333ea", "#6b21a8", "#f472b6"),
        ("PLAY", "Vào Làng!", "60 FPS Map", "#facc15", "#eab308", "#ca8a04", "#ef4444"),
    ]
    for i, (code, title, sub, ct, cl, cr, flag_col) in enumerate(steps):
        sx = 56 + i * 86
        sy = 148 - i * 10
        if i < len(steps) - 1:
            parts.append(
                f'<line x1="{sx + 24}" y1="{sy - 2}" x2="{sx + 62}" y2="{sy - 12}" stroke="#475569" stroke-width="1.6" stroke-dasharray="4 4"/>'
            )
        parts.append(f'<g transform="translate({sx},{sy}) scale(0.85)">')
        parts.append(iso_box(-1.0, -1.0, 0.0, 2.0, 2.0, 0.55, 0, 0, ct, cl, cr, stud=True))
        if i == 4:
            parts.append(
                draw_voxel_character(
                    -0.45, -0.45, 0.55, 0, 0,
                    coat_top="#ef4444", coat_left="#dc2626", coat_right="#991b1b",
                    hat_top="#ef4444", hat_left="#dc2626", hat_right="#991b1b",
                    is_cat_santa=True, bounce_cls="dj-bounce", delay=0.1
                )
            )
        else:
            fx, fy = iso_pt(0.4, -0.4, 0.55, 0, 0)
            parts.append(f'<line x1="{fx:.1f}" y1="{fy:.1f}" x2="{fx:.1f}" y2="{fy-24:.1f}" stroke="#cbd5e1" stroke-width="2"/>')
            parts.append(f'<polygon points="{fx:.1f},{fy-24:.1f} {fx+14:.1f},{fy-19:.1f} {fx:.1f},{fy-14:.1f}" fill="{flag_col}"/>')
        parts.append("</g>")

        badge_bg = "#ef4444" if i == 4 else "#1e1b24"
        badge_fg = "#ffffff" if i == 4 else "#e2e8f0"
        parts.append(f'<rect x="{sx - 20}" y="{sy + 26}" width="40" height="16" rx="4" fill="{badge_bg}"/>')
        parts.append(
            f'<text x="{sx}" y="{sy + 37.5}" fill="{badge_fg}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="800" text-anchor="middle">{code}</text>'
        )
        parts.append(
            f'<text x="{sx}" y="{sy + 54}" fill="#f8fafc" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="10.5" font-weight="700" text-anchor="middle">{title}</text>'
        )
        parts.append(
            f'<text x="{sx}" y="{sy + 67}" fill="#94a3b8" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="9" text-anchor="middle">{sub}</text>'
        )

    # Festive red studded Lego bottom bar
    parts.append('<rect x="16" y="226" width="426" height="10" rx="4" fill="#dc2626"/>')
    for sx in range(28, 434, 18):
        parts.append(f'<rect x="{sx}" y="223" width="10" height="4" rx="1.5" fill="#ef4444"/>')

    parts.append("</g>")
    return "\n".join(parts)


def build_snowfall() -> str:
    """28 animated CSS snowflakes drifting across the Hero scene."""
    rng = random.Random(20261222)
    flakes = []
    for _ in range(28):
        cx = rng.randint(24, 936)
        r = rng.uniform(1.4, 3.0)
        dur = rng.uniform(6.0, 12.5)
        delay = rng.uniform(-12.0, 0.0)
        op = rng.uniform(0.35, 0.85)
        flakes.append(
            f'<circle class="snow-flake" cx="{cx}" cy="12" r="{r:.1f}" fill="#f8fafc" opacity="{op:.2f}" '
            f'style="animation-duration:{dur:.2f}s; animation-delay:{delay:.2f}s"/>'
        )
    return "\n".join(flakes)


def generate_svg() -> str:
    now = get_vietnam_now()
    stats = fetch_github_stats(GITHUB_USER)
    time_str = now.strftime("%H:%M")
    date_str = now.strftime("%d/%m")

    title_line1 = draw_voxel_word("TAN", 42, 74, cell=14.5, depth=6.0)
    title_line2 = draw_voxel_word("PPHAT.", 42, 166, cell=12.0, depth=5.2)
    village_svg = build_isometric_village(ox=698, oy=238)
    snow_svg = build_snowfall()
    card_left = build_bottom_left_card()
    card_right = build_bottom_right_card()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="100%" role="img" aria-label="TanPPhat Isometric 3D Christmas Discord Village">
  <defs>
    <linearGradient id="heroBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#140f15"/>
      <stop offset="55%" stop-color="#0f0b11"/>
      <stop offset="100%" stop-color="#191016"/>
    </linearGradient>
    <linearGradient id="albumBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7f1d1d"/>
      <stop offset="100%" stop-color="#1e1018"/>
    </linearGradient>
    <radialGradient id="stageAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ef4444" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="#f59e0b" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#0f0b11" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="fireGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fb923c" stop-opacity="0.72"/>
      <stop offset="60%" stop-color="#ef4444" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#ef4444" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="heroClip">
      <rect x="14" y="14" width="932" height="476" rx="18"/>
    </clipPath>
  </defs>

  <style>
    @keyframes snowFall {{
      0% {{ transform: translate(0px, 0px); opacity: 0; }}
      10% {{ opacity: 0.85; }}
      90% {{ opacity: 0.75; }}
      100% {{ transform: translate(-26px, 475px); opacity: 0; }}
    }}
    @keyframes djBounce {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4.5px); }}
    }}
    @keyframes crowdBob {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-2.8px); }}
    }}
    @keyframes eqPulse {{
      0%, 100% {{ transform: scaleY(1); }}
      50% {{ transform: scaleY(0.55); }}
    }}
    @keyframes treeBlink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.25; }}
    }}
    @keyframes flameFlicker {{
      0%, 100% {{ transform: translateY(0px) scale(1); }}
      50% {{ transform: translateY(-1.8px) scale(1.04); }}
    }}
    @keyframes emberRise {{
      0% {{ transform: translate(0px, 0px); opacity: 0.95; }}
      100% {{ transform: translate(6px, -42px); opacity: 0; }}
    }}
    @keyframes crystalFloat {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-6px); }}
    }}
    @keyframes smokePuff {{
      0% {{ transform: translate(0px, 0px) scale(0.8); opacity: 0.5; }}
      100% {{ transform: translate(12px, -36px) scale(1.6); opacity: 0; }}
    }}
    @keyframes badgeFloat {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-3px); }}
    }}
    @keyframes livePulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .snow-flake {{ animation: snowFall linear infinite; }}
    .dj-bounce {{ animation: djBounce 0.75s ease-in-out infinite; }}
    .crowd-bob {{ animation: crowdBob 0.95s ease-in-out infinite; }}
    .eq-bar {{ animation: eqPulse 0.85s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom; }}
    .tree-light {{ animation: treeBlink 1.6s ease-in-out infinite; }}
    .flame-flicker {{ animation: flameFlicker 0.45s ease-in-out infinite; transform-box: fill-box; transform-origin: center bottom; }}
    .ember-rise {{ animation: emberRise 2.4s ease-out infinite; }}
    .crystal-float {{ animation: crystalFloat 2.8s ease-in-out infinite; }}
    .smoke-puff {{ animation: smokePuff 3.2s ease-out infinite; }}
    .badge-float {{ animation: badgeFloat 2.4s ease-in-out infinite; }}
    .live-dot {{ animation: livePulse 1.5s ease-in-out infinite; }}
  </style>

  <!-- Outer clean dark-friendly backdrop -->
  <rect width="{WIDTH}" height="{HEIGHT}" rx="20" fill="#09080c"/>

  <!-- ================= HERO CARD ================= -->
  <rect x="14" y="14" width="932" height="476" rx="18" fill="url(#heroBg)" stroke="#2c2430" stroke-width="1.4"/>

  <g clip-path="url(#heroClip)">
    <!-- Dramatic concert spotlight rays behind isometric village -->
    <polygon points="690,260 510,14 615,14" fill="#ef4444" opacity="0.09"/>
    <polygon points="690,260 660,14 770,14" fill="#f59e0b" opacity="0.08"/>
    <polygon points="690,260 820,14 946,14" fill="#ef4444" opacity="0.07"/>
    <ellipse cx="700" cy="310" rx="260" ry="180" fill="url(#stageAura)"/>

    <!-- Top-Left Profile Tag -->
    <g transform="translate(42, 34)">
      <polygon points="7,0 14,4 7,8 0,4" fill="#f87171"/>
      <polygon points="0,4 7,8 7,15 0,11" fill="#dc2626"/>
      <polygon points="14,4 7,8 7,15 14,11" fill="#991b1b"/>
      <text x="22" y="11" fill="#cbd5e1" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="600">TanPPhat / Christmas Village</text>
    </g>

    <!-- 3D Voxel Stacked Letters: TAN / PPHAT. -->
    <g>
      {title_line1}
      {title_line2}
    </g>

    <!-- Tagline & Interactive CTA under 3D Title -->
    <text x="42" y="270" fill="#e2e8f0" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="15" font-weight="600">Interactive Christmas Discord Village &amp; Dev World.</text>
    <text x="42" y="293" fill="#94a3b8" font-family="ui-monospace,Consolas,monospace" font-size="12">Python · JavaScript · Rùa-Bot · CRM · Ho Chi Minh (UTC+7)</text>

    <!-- Clickable CTA Pill -->
    <g transform="translate(42, 322)">
      <rect width="292" height="40" rx="10" fill="#dc2626" stroke="#f87171" stroke-width="1"/>
      <circle class="live-dot" cx="20" cy="20" r="4.5" fill="#fef08a"/>
      <text x="34" y="24.5" fill="#ffffff" font-family="ui-monospace,Consolas,monospace" font-size="12.5" font-weight="800">PLAY LIVE → tanpphat.github.io</text>
    </g>

    <!-- Mini Feature Pills -->
    <g transform="translate(42, 382)" font-family="ui-monospace,Consolas,monospace" font-size="10.5" font-weight="700">
      <rect x="0" y="0" width="96" height="26" rx="6" fill="#1c1620" stroke="#352a3a"/>
      <text x="48" y="16.5" fill="#fde047" text-anchor="middle">★ 60 FPS MAP</text>

      <rect x="106" y="0" width="108" height="26" rx="6" fill="#1c1620" stroke="#352a3a"/>
      <text x="160" y="16.5" fill="#67e8f9" text-anchor="middle">⚡ RÙA-BOT</text>

      <rect x="224" y="0" width="114" height="26" rx="6" fill="#1c1620" stroke="#352a3a"/>
      <text x="281" y="16.5" fill="#fca5a5" text-anchor="middle">🎄 5 DISCORD ZONES</text>
    </g>

    <!-- Top-Right LEADERBOARD Card (Live GitHub Stats) -->
    <g transform="translate(768, 28)">
      <rect width="160" height="106" rx="10" fill="#161118" fill-opacity="0.92" stroke="#382d3d" stroke-width="1.2"/>
      <circle class="live-dot" cx="15" cy="18" r="3.5" fill="#22c55e"/>
      <text x="25" y="21.5" fill="#facc15" font-family="ui-monospace,Consolas,monospace" font-size="10.5" font-weight="800" letter-spacing="0.8">LEADERBOARD</text>
      <line x1="12" y1="30" x2="148" y2="30" stroke="#2d2433" stroke-width="1"/>

      <text x="14" y="47" fill="#94a3b8" font-family="ui-monospace,Consolas,monospace" font-size="10.5">Commits (1Y)</text>
      <text x="146" y="47" fill="#f8fafc" font-family="ui-monospace,Consolas,monospace" font-size="11" font-weight="800" text-anchor="end">{stats["commits"]:,}</text>

      <text x="14" y="65" fill="#94a3b8" font-family="ui-monospace,Consolas,monospace" font-size="10.5">Public Repos</text>
      <text x="146" y="65" fill="#f8fafc" font-family="ui-monospace,Consolas,monospace" font-size="11" font-weight="800" text-anchor="end">{stats["repos"]}</text>

      <text x="14" y="83" fill="#94a3b8" font-family="ui-monospace,Consolas,monospace" font-size="10.5">Stars</text>
      <text x="146" y="83" fill="#fde047" font-family="ui-monospace,Consolas,monospace" font-size="11" font-weight="800" text-anchor="end">{stats["stars"]}</text>

      <text x="14" y="99" fill="#94a3b8" font-family="ui-monospace,Consolas,monospace" font-size="10">VN Clock</text>
      <text x="146" y="99" fill="#67e8f9" font-family="ui-monospace,Consolas,monospace" font-size="10" font-weight="700" text-anchor="end">{time_str} · {date_str}</text>
    </g>

    <!-- Isometric 3D Christmas Discord Stage & Village -->
    {village_svg}

    <!-- Animated Snowfall Overlay -->
    {snow_svg}
  </g>

  <!-- ================= BOTTOM BENTO CARDS ================= -->
  {card_left}
  {card_right}
</svg>
'''


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(script_dir)
    out_dir = os.path.join(root_dir, "assets")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "world.svg")

    svg_content = generate_svg()
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"Generated Isometric 3D Animated SVG: {out_path} ({len(svg_content):,} bytes)")


if __name__ == "__main__":
    main()
