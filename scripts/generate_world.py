#!/usr/bin/env python3
"""
Vẽ "rừng thông" cho profile TanPPhat: mỗi cây là một ngày trong 60 ngày gần nhất (điện thoại: 30 ngày),
cây càng cao thì ngày đó càng nhiều đóng góp trên GitHub. Kèm biển gỗ đếm ngược tới Giáng Sinh.

Kết quả: assets/world.svg (đêm, cho giao diện tối), assets/world-day.svg (ngày, cho giao diện sáng)
và assets/world-phone.svg (bản hẹp, chữ to cho điện thoại).
Đọc lịch đóng góp công khai trước (khớp với biểu đồ trên profile), hỏng thì hỏi GraphQL bằng GITHUB_TOKEN.
Không lấy được số liệu thì giữ nguyên ảnh cũ, không vẽ số bịa.
"""

import datetime
import json
import os
import re
import sys
import urllib.request

USER = os.environ.get("GITHUB_USER", "TanPPhat")
GROUND = 382  # chân hàng cây
TALLEST = 176
FONT = "Inter,'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"

NIGHT = dict(
    sky=("#0b1238", "#2b3f86"), far=("#33468c", "#2a3a7a"), far_cap="#7288cc", near=("#24336f", "#1c2a5e"), near_cap="#5d74bd",
    snow=("#9fb2ea", "#5e76c4"), pine=("#1f5c50", "#143f40"), tip="#c3d0f7", trunk="#4a2c1c", ink="#ffffff", soft="#c6d2f5", label="#0e1742",
    flake="#ffffff", orb="#fdf3cf", halo="#fde68a", star="#fde68a",
)
DAY = dict(
    sky=("#6fb1ee", "#dcedfb"), far=("#c3d8ee", "#aec7e2"), far_cap="#f7fbff", near=("#a9c3df", "#93b1d2"), near_cap="#ffffff",
    snow=("#ffffff", "#d3e1f0"), pine=("#2f8a52", "#1f6a3f"), tip="#ffffff", trunk="#7a4a2a", ink="#0f2447", soft="#28466f", label="#28466f",
    flake="#ffffff", orb="#fff7d6", halo="#fff3b0", star="#e0a100",
)


def vn_today():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).date()


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "profile-generator", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as res:
        return res.read().decode("utf-8")


def days_from_api(token):
    query = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    body = json.dumps({"query": query, "variables": {"u": USER}}).encode()
    raw = json.loads(get("https://api.github.com/graphql", body, {"Authorization": "Bearer " + token, "Content-Type": "application/json"}))
    weeks = raw["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def days_from_page():
    html = get(f"https://github.com/users/{USER}/contributions")
    cells = {cid: date for date, cid in re.findall(r'data-date="([\d-]+)"[^>]*?id="([^"]+)"', html)}
    out = {}
    for cid, tip in re.findall(r'<tool-tip[^>]*?for="([^"]+)"[^>]*>([^<]*)<', html):
        if cid in cells:
            m = re.match(r"\s*([\d,]+) contribution", tip)
            out[cells[cid]] = int(m.group(1).replace(",", "")) if m else 0
    return out


def load_days():
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    for source in [days_from_page] + ([lambda: days_from_api(token)] if token else []):
        try:
            days = source()
            if len(days) > 300 and sum(days.values()):
                return days
            print("So lieu rong, bo qua nguon nay.", file=sys.stderr)
        except Exception as err:  # mạng lỗi, GitHub đổi trang...
            print(f"Khong lay duoc so lieu: {type(err).__name__}", file=sys.stderr)
    return None


def vn_num(n):
    return f"{n:,}".replace(",", ".")


def text(x, y, s, size, fill, weight=700, anchor="start"):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


def pine(c):
    """Cây thông cao 100, gốc ở (0,0): bốn tầng lá, sườn trái sáng, sườn phải tối, mép phủ tuyết."""
    out = [f'<path d="M-4 0h8v-14h-8z" fill="{c["trunk"]}"/>']
    for top, base, half in ((-46, -10, 27), (-66, -32, 22), (-84, -54, 17), (-100, -75, 11)):
        out.append(f'<path d="M0 {top}L{-half} {base}L{-half * .5:.1f} {base + 4}L0 {base - 1}z" fill="{c["pine"][0]}"/>')
        out.append(f'<path d="M0 {top}L{half} {base}L{half * .5:.1f} {base + 4}L0 {base - 1}z" fill="{c["pine"][1]}"/>')
        out.append(f'<path d="M{-half} {base}L{-half * .5:.1f} {base + 4}L0 {base - 1}L{half * .5:.1f} {base + 4}L{half} {base}L{half * .62:.1f} {base - 6}L{half * .3:.1f} {base - 1}L0 {base - 7}L{-half * .3:.1f} {base - 1}L{-half * .62:.1f} {base - 6}z" fill="{c["tip"]}"/>')
    out.append(f'<path d="M0 -100L-4.8 -89L0 -91.500L4.800 -89z" fill="{c["tip"]}"/>')
    return "".join(out)


def range_of(peaks, base, tone, cap):
    out = []
    for x, y, half in peaks:
        h = base - y
        out.append(f'<path d="M{x} {y}L{x - half} {base}H{x + half * .18:.0f}z" fill="{tone[0]}"/><path d="M{x} {y}L{x + half} {base}H{x + half * .18:.0f}z" fill="{tone[1]}"/>')
        k = 0.3
        out.append(f'<path d="M{x} {y}L{x - half * k:.0f} {y + h * k:.0f}L{x - half * .12:.0f} {y + h * .23:.0f}L{x + half * .03:.0f} {y + h * .34:.0f}L{x + half * .14:.0f} {y + h * .24:.0f}L{x + half * k:.0f} {y + h * k:.0f}z" fill="{cap}"/>')
    return "".join(out)


def draw(c, days, today, night, phone):
    W, H, DAYS = (640, 520, 30) if phone else (1280, 460, 60)
    low = H - 460  # bản điện thoại cao hơn: cảnh lùi xuống, chừa chỗ cho chữ
    total = sum(n for d, n in days.items() if d <= today.isoformat())
    span = [today - datetime.timedelta(days=DAYS - 1 - i) for i in range(DAYS)]
    counts = [days.get(d.isoformat(), 0) for d in span]
    top = max(counts)
    best = counts.index(top)
    noel = datetime.date(today.year if today <= datetime.date(today.year, 12, 25) else today.year + 1, 12, 25)
    left = (noel - today).days
    x0, step = 46, (W - 92) / (DAYS - 1)
    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" role="img" aria-label="{vn_num(total)} đóng góp trong một năm qua. Còn {left} ngày tới Giáng Sinh.">',
        f'<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="{c["sky"][0]}"/><stop offset="1" stop-color="{c["sky"][1]}"/></linearGradient>'
        f'<linearGradient id="g" x2="0" y2="1"><stop stop-color="{c["snow"][0]}"/><stop offset="1" stop-color="{c["snow"][1]}"/></linearGradient>'
        f'<radialGradient id="h"><stop stop-color="{c["halo"]}" stop-opacity=".55"/><stop offset="1" stop-color="{c["halo"]}" stop-opacity="0"/></radialGradient>'
        f'<g id="p">{pine(c)}</g></defs>',
        "<style>@keyframes f{to{transform:translate(-40px,480px)}}@keyframes b{50%{opacity:.25}}.f{animation:f 11s linear infinite}.b{animation:b 1.8s ease-in-out infinite}@media(prefers-reduced-motion:reduce){.f,.b{animation:none}}</style>",
        f'<rect width="{W}" height="{H}" fill="url(#s)"/>',
    ]
    if night:
        o += [f'<circle cx="{(i * 197 + 60) % W}" cy="{(i * 83 + 17) % 210}" r="{1 + i % 3 * .5}" fill="#fff" opacity="{.35 + i % 4 * .15:.2f}"/>' for i in range(46)]
    if not phone:
        o.append('<circle cx="760" cy="84" r="86" fill="url(#h)"/>' + f'<circle cx="760" cy="84" r="{30 if night else 34}" fill="{c["orb"]}"/>')
    o.append(f'<g transform="translate(0 {low})">')
    o.append(range_of([(70, 214, 150), (300, 236, 130), (520, 196, 170), (760, 232, 140), (960, 190, 170), (1210, 216, 150)], 366, c["far"], c["far_cap"]))
    o.append(range_of([(180, 262, 130), (420, 272, 120), (650, 256, 140), (870, 268, 120), (1090, 250, 140), (1290, 276, 110)], 372, c["near"], c["near_cap"]))
    o.append(f'<path d="M0 352Q160 334 330 350T660 348T980 352T{W} 342V{H}H0z" fill="url(#g)"/>')
    # hàng cây: ngày không có đóng góp là một ụ tuyết nhỏ
    lights = ("#ff6b5e", "#ffd05c", "#6fd0ff", "#8cf0a0", "#ff9ad5")
    ranked = sorted(range(DAYS), key=lambda i: -counts[i])[:9]
    for i, n in enumerate(counts):
        x, y = x0 + i * step, GROUND - (7 if i % 2 else 0)
        if not n:
            o.append(f'<ellipse cx="{x:.1f}" cy="{y}" rx="7" ry="3.500" fill="{c["tip"]}" opacity=".9"/>')
            continue
        h = max(16, TALLEST * n / top)
        sy = h / 100
        sx = max(0.26, min(0.86, 0.22 + sy * 0.42))
        o.append(f'<ellipse cx="{x + 5:.1f}" cy="{y + 1}" rx="{24 * sx:.1f}" ry="4" fill="#0a1440" opacity="{.28 if night else .14}"/><use href="#p" transform="translate({x:.1f} {y}) scale({sx:.2f} {sy:.2f})"/>')
        if i in ranked:
            for k, (px, py) in enumerate(((-13, -22), (9, -28), (-7, -45), (8, -50), (-2, -66), (3, -80))):
                o.append(f'<circle class="b" style="animation-delay:{(i * 3 + k * 5) % 18 / 10:.1f}s" cx="{x + px * sx:.1f}" cy="{y + py * sy:.1f}" r="2.800" fill="{lights[(i + k) % 5]}"/>')
    bx, by = x0 + best * step, GROUND - (7 if best % 2 else 0) - TALLEST
    if top:
        o.append(f'<path transform="translate({bx:.1f} {by - 6:.1f})" d="M0 -13L3.700 -4.500L12.500 -4L5.700 1.800L8 10.500L0 5.500L-8 10.500L-5.700 1.800L-12.500 -4L-3.700 -4.500z" fill="{c["star"]}"/>')
        side = "end" if best > DAYS * 0.5 else "start"
        o.append(text(bx + (-20 if side == "end" else 20), by + 2, f"Cao nhất: {vn_num(top)} ({span[best].day}/{span[best].month})", 22, c["ink"], 700, side))
    # mốc ngày dưới chân hàng cây
    o.append(text(x0 - 8, 430, f"{span[0].day}/{span[0].month}", 22, c["label"], 600))
    for i, d in enumerate(span):
        if d.day == 1 and 5 < i < DAYS - 7:
            o.append(text(x0 + i * step, 430, f"1/{d.month}", 22, c["label"], 600, "middle"))
    o.append(text(W - x0 + 8, 430, "hôm nay", 22, c["label"], 600, "end") + "</g>")
    # chữ và biển gỗ đếm ngược
    o.append(text(44, 84, vn_num(total), 66, c["ink"], 800))
    if phone:
        o.append(text(46, 122, "đóng góp", 28, c["ink"], 600) + text(46, 156, "trong một năm qua", 28, c["ink"], 600) + text(46, 196, "Mỗi cây thông là một ngày", 24, c["soft"], 500))
    else:
        o.append(text(46, 122, "đóng góp trong một năm qua", 28, c["ink"], 600) + text(46, 156, "Mỗi cây thông là một ngày, cây cao là ngày làm nhiều", 22, c["soft"], 500))
    big, small = ("Hôm nay", "là Giáng Sinh!") if left == 0 else (f"{left} ngày", "nữa tới Giáng Sinh")
    o.append(f'<g transform="translate({W - 1280} 0)">')
    o.append('<path d="M1010 0V34M1206 0V34" stroke="#3b2414" stroke-width="5"/><rect x="972" y="30" width="272" height="112" rx="8" fill="#5a3218"/><rect x="972" y="30" width="272" height="106" rx="8" fill="#8a5426"/><path d="M972 66H1244M972 101H1244" stroke="#6e3d1b" stroke-width="3"/><path d="M970 34Q990 18 1020 27T1090 24T1160 27T1246 32Q1244 42 1226 38T1150 40T1060 38T990 42Q972 44 970 34z" fill="#f4f8ff"/>')
    o.append(text(1108, 90, big, 44, "#fff3c4", 800, "middle") + text(1108, 124, small, 24, "#ffffff", 600, "middle") + "</g>")
    o += [f'<circle class="f" style="animation-delay:-{(i * 1.7) % 11:.1f}s;animation-duration:{9 + i % 5 * 1.6:.1f}s" cx="{(i * 149 + 40) % (W + 40)}" cy="-12" r="{2 + i % 3 * .8:.1f}" fill="{c["flake"]}" opacity="{.6 + i % 3 * .15:.2f}"/>' for i in range(34)]
    o.append("</svg>\n")
    return "\n".join(o)


def main():
    days = load_days()
    if not days:
        print("Giu nguyen anh cu.")
        return
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
    os.makedirs(out, exist_ok=True)
    for name, palette, night, phone in (("world.svg", NIGHT, True, False), ("world-day.svg", DAY, False, False), ("world-phone.svg", NIGHT, True, True)):
        svg = draw(palette, days, vn_today(), night, phone)
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print(f"{name}: {len(svg.encode('utf-8')) // 1024} KB")


if __name__ == "__main__":
    main()
