#!/usr/bin/env python3
"""
Vẽ bức tranh trang trí toàn trang (full-page poster) SVG phong cách
"Sơn Mài Việt Nam & Lịch Bloc Xuân Đinh Mùi 2027" cho trang hồ sơ GitHub TanPPhat:

- assets/world-profile-dark.svg        (desktop sơn mài đen – đỏ son – vàng ánh kim)
- assets/world-profile-light.svg       (desktop giấy dó kem ấm – mực son đỏ – đồng cổ)
- assets/world-profile-phone-dark.svg  (mobile 540x1120 dark)
- assets/world-profile-phone-light.svg (mobile 540x1120 light)
"""

import datetime
import html
import json
import math
import os
import re
import sys
import urllib.request
from pathlib import Path

GOAT_PATH_D = (Path(__file__).resolve().parent / "goat_path.txt").read_text(encoding="utf-8").strip()

USER = os.environ.get("GITHUB_USER", "TanPPhat")
FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Roboto', 'Noto Sans', Arial, sans-serif"
FONT_SERIF = "'Times New Roman', 'Noto Serif', serif"

TET_DATES = [
    (datetime.date(2027, 2, 6), "Đinh Mùi 2027"),
    (datetime.date(2028, 1, 26), "Mậu Thân 2028"),
    (datetime.date(2029, 2, 13), "Kỷ Dậu 2029"),
    (datetime.date(2030, 2, 2), "Canh Tuất 2030"),
    (datetime.date(2031, 1, 23), "Tân Hợi 2031"),
]

TET_2027_MILESTONES = [
    (datetime.date(2027, 1, 30), "Ông Công Ông Táo (23 Chạp)"),
    (datetime.date(2027, 2, 5), "Đêm Giao Thừa (29 Tết)"),
    (datetime.date(2027, 2, 6), "Mùng 1 Tết Đinh Mùi"),
    (datetime.date(2027, 2, 7), "Mùng 2 Tết"),
    (datetime.date(2027, 2, 8), "Mùng 3 Tết"),
]

WEEKDAYS_VI = [
    "Thứ Hai",
    "Thứ Ba",
    "Thứ Tư",
    "Thứ Năm",
    "Thứ Sáu",
    "Thứ Bảy",
    "Chủ Nhật",
]

DARK = dict(
    bg0="#0d0a09",
    bg1="#1a0d0b",
    frame="#b4892c",
    frame_soft="rgba(234,179,8,0.28)",
    corner="#e5b84b",
    card0="#181210",
    card1="#110c0a",
    card_border="#b4892c",
    header0="#9f1d1d",
    header1="#6b1010",
    paper0="#1f1713",
    paper1="#16100d",
    ink="#fef3c7",
    ink_muted="#d6c096",
    accent="#e5b84b",
    accent_bright="#fde047",
    red="#c82828",
    red_deep="#7f1d1d",
    seal="#b91c1c",
    drum="#d4a017",
    drum_op="0.11",
    cloud="#eab308",
    cloud_op="0.08",
    branch="#8c6239",
    blossom_mai="#fde047",
    blossom_dao="#fda4af",
    blossom_center="#c2410c",
    tiles=["#231b17", "#4c1d1d", "#7f1d1d", "#b91c1c", "#eab308"],
    tile_border="#3a2c24",
    shadow="rgba(0,0,0,0.50)",
    goat_body="#fff7df",
    goat_shade="#f0d9a3",
    goat_stroke="#d9a441",
    goat_hoof="#3b1d10",
    goat_ear_in="#fda4af",
    halo_op="0.42",
    strip_bg="#1b1410",
)

LIGHT = dict(
    bg0="#faf4e6",
    bg1="#efe4cc",
    frame="#a16207",
    frame_soft="rgba(161,98,7,0.24)",
    corner="#b45309",
    card0="#fffdf7",
    card1="#f5ecda",
    card_border="#b8862b",
    header0="#b91c1c",
    header1="#8f1616",
    paper0="#fffcf4",
    paper1="#f4ead6",
    ink="#2b1b12",
    ink_muted="#6b513e",
    accent="#9a3412",
    accent_bright="#991b1b",
    red="#b91c1c",
    red_deep="#7f1d1d",
    seal="#b91c1c",
    drum="#9a6b24",
    drum_op="0.11",
    cloud="#b91c1c",
    cloud_op="0.06",
    branch="#5c3d2e",
    blossom_mai="#f59e0b",
    blossom_dao="#f472b6",
    blossom_center="#b91c1c",
    tiles=["#ebe0c9", "#f4c9a8", "#e28b79", "#b91c1c", "#ca8a04"],
    tile_border="#d8c7a9",
    shadow="rgba(72,42,20,0.16)",
    goat_body="#fffbf0",
    goat_shade="#f3e2be",
    goat_stroke="#9a3412",
    goat_hoof="#3a2013",
    goat_ear_in="#e87979",
    halo_op="0.34",
    strip_bg="#f2e7d0",
)


def esc(text):
    return html.escape(str(text), quote=True)


def vn_now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))


def vn_today():
    return vn_now().date()


CAN_NAMES = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI_NAMES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def _jd_from_date(dd, mm, yy):
    a = (14 - mm) // 12
    y = yy + 4800 - a
    m = mm + 12 * a - 3
    jd = dd + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045
    if jd < 2299161:
        jd = dd + (153 * m + 2) // 5 + 365 * y + y // 4 - 32083
    return jd


def _new_moon(k):
    T = k / 1236.85
    T2 = T * T
    T3 = T2 * T
    dr = math.pi / 180.0
    Jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * T2 - 0.000000155 * T3
    Jd1 += 0.00033 * math.sin((166.56 + 132.87 * T - 0.009173 * T2) * dr)
    M = 359.2242 + 29.10535608 * k - 0.0000333 * T2 - 0.00000347 * T3
    Mpr = 306.0253 + 385.81691806 * k + 0.0107306 * T2 + 0.00001236 * T3
    F = 21.2964 + 390.67050646 * k - 0.0016528 * T2 - 0.00000239 * T3
    C1 = (0.1734 - 0.000393 * T) * math.sin(M * dr) + 0.0021 * math.sin(2 * dr * M)
    C1 -= 0.4068 * math.sin(Mpr * dr) + 0.0161 * math.sin(dr * 2 * Mpr)
    C1 -= 0.0004 * math.sin(dr * 3 * Mpr)
    C1 += 0.0104 * math.sin(dr * 2 * F) - 0.0051 * math.sin(dr * (M + Mpr))
    C1 -= 0.0074 * math.sin(dr * (M - Mpr)) + 0.0004 * math.sin(dr * (2 * F + M))
    C1 -= 0.0004 * math.sin(dr * (2 * F - M)) - 0.0006 * math.sin(dr * (2 * F + Mpr))
    C1 += 0.0010 * math.sin(dr * (2 * F - Mpr)) + 0.0005 * math.sin(dr * (2 * Mpr + M))
    if T < -11:
        deltat = 0.001 + 0.000839 * T + 0.0002261 * T2 - 0.00000845 * T3 - 0.000000081 * T * T3
    else:
        deltat = -0.000278 + 0.000265 * T + 0.000262 * T2
    return Jd1 + C1 - deltat


def _get_new_moon_day(k, tz=7.0):
    return int(_new_moon(k) + 0.5 + tz / 24.0)


def _sun_longitude(jdn):
    T = (jdn - 2451545.0) / 36525.0
    T2 = T * T
    dr = math.pi / 180.0
    M = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T * T2
    L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2
    DL = (1.914600 - 0.004817 * T - 0.000014 * T2) * math.sin(dr * M)
    DL += (0.019993 - 0.000101 * T) * math.sin(dr * 2 * M) + 0.000290 * math.sin(dr * 3 * M)
    L = (L0 + DL) * dr
    L -= math.pi * 2 * int(L / (math.pi * 2))
    return L


def _get_sun_longitude(day_number, tz=7.0):
    return int(_sun_longitude(day_number - 0.5 - tz / 24.0) / math.pi * 6)


SOLAR_TERMS_VN = [
    "Xuân Phân", "Thanh Minh", "Cốc Vũ", "Lập Hạ", "Tiểu Mãn", "Mang Chủng",
    "Hạ Chí", "Tiểu Thử", "Đại Thử", "Lập Thu", "Xử Thử", "Bạch Lộ",
    "Thu Phân", "Hàn Lộ", "Sương Giáng", "Lập Đông", "Tiểu Tuyết", "Đại Tuyết",
    "Đông Chí", "Tiểu Hàn", "Đại Hàn", "Lập Xuân", "Vũ Thủy", "Kinh Trập",
]


def get_solar_term_vn(dd, mm, yy, tz=7.0):
    jdn = _jd_from_date(dd, mm, yy) + 0.5 - tz / 24.0
    sun_deg = _sun_longitude(jdn) * 180.0 / math.pi
    idx = int((sun_deg % 360) // 15) % 24
    return SOLAR_TERMS_VN[idx]


def _get_lunar_month_11(yy, tz=7.0):
    off = _jd_from_date(31, 12, yy) - 2415021
    k = int(off / 29.530588853)
    nm = _get_new_moon_day(k, tz)
    sun_long = _get_sun_longitude(nm, tz)
    if sun_long >= 9:
        nm = _get_new_moon_day(k - 1, tz)
    return nm


def _get_leap_month_offset(a11, tz=7.0):
    k = int((a11 - 2415021.076998695) / 29.530588853 + 0.5)
    last = 0
    i = 1
    arc = _get_sun_longitude(_get_new_moon_day(k + i, tz), tz)
    while arc != last and i < 14:
        last = arc
        i += 1
        arc = _get_sun_longitude(_get_new_moon_day(k + i, tz), tz)
    return i - 1


def solar_to_lunar(date_obj, tz=7.0):
    dd, mm, yy = date_obj.day, date_obj.month, date_obj.year
    day_number = _jd_from_date(dd, mm, yy)
    k = int((day_number - 2415021.076998695) / 29.530588853)
    month_start = _get_new_moon_day(k + 1, tz)
    if month_start > day_number:
        month_start = _get_new_moon_day(k, tz)
    a11 = _get_lunar_month_11(yy, tz)
    b11 = a11
    if a11 >= month_start:
        lunar_year = yy
        a11 = _get_lunar_month_11(yy - 1, tz)
    else:
        lunar_year = yy + 1
        b11 = _get_lunar_month_11(yy + 1, tz)
    lunar_day = day_number - month_start + 1
    diff = int((month_start - a11) / 29)
    lunar_leap = 0
    lunar_month = diff + 11
    if b11 - a11 > 365:
        leap_month_diff = _get_leap_month_offset(a11, tz)
        if diff >= leap_month_diff:
            lunar_month = diff + 10
            if diff == leap_month_diff:
                lunar_leap = 1
    if lunar_month > 12:
        lunar_month -= 12
    if lunar_month >= 11 and diff < 4:
        lunar_year -= 1
    return lunar_day, lunar_month, lunar_year, lunar_leap


def lunar_label(date_obj, tz=7.0):
    l_day, l_month, l_year, l_leap = solar_to_lunar(date_obj, tz)
    day_str = f"Mùng {l_day}" if l_day <= 10 else str(l_day)
    if l_month == 1:
        month_str = "tháng Giêng"
    elif l_month == 12:
        month_str = "tháng Chạp"
    else:
        month_str = f"tháng {l_month}"
    if l_leap:
        month_str += " nhuận"
    can_chi = f"{CAN_NAMES[(l_year + 6) % 10]} {CHI_NAMES[(l_year + 8) % 12]}"
    return l_day, f"{day_str} {month_str} · {can_chi}"


def draw_moon_phase(cx, cy, r, lunar_day, lit_color="#fde047", dark_color="#450a0a", stroke_color="#fde047"):
    d = max(1, min(30, int(lunar_day)))
    base = (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" '
        f'fill="{dark_color}" stroke="{stroke_color}" stroke-width="0.95" opacity="0.95"/>'
    )
    if d == 1:
        return base
    if d == 15:
        return (
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" '
            f'fill="{lit_color}" stroke="{stroke_color}" stroke-width="0.9"/>'
        )
    theta = 2.0 * math.pi * (d - 1) / 29.530588853
    cos_t = math.cos(theta)
    rx = max(0.05, abs(cos_t) * r)
    y_top = cy - r
    y_bot = cy + r
    if d < 15:
        sweep_inner = 0 if cos_t > 0 else 1
        lit_path = (
            f"M{cx:.2f},{y_top:.2f} "
            f"A{r:.2f},{r:.2f} 0 0,1 {cx:.2f},{y_bot:.2f} "
            f"A{rx:.2f},{r:.2f} 0 0,{sweep_inner} {cx:.2f},{y_top:.2f} Z"
        )
    else:
        sweep_inner = 1 if cos_t > 0 else 0
        lit_path = (
            f"M{cx:.2f},{y_top:.2f} "
            f"A{r:.2f},{r:.2f} 0 0,0 {cx:.2f},{y_bot:.2f} "
            f"A{rx:.2f},{r:.2f} 0 0,{sweep_inner} {cx:.2f},{y_top:.2f} Z"
        )
    return base + f'<path d="{lit_path}" fill="{lit_color}"/>'


def next_tet(today):
    for d, name in TET_DATES:
        if today <= d:
            return (d - today).days, d, name
    d, name = TET_DATES[-1]
    return 0, d, name


def get_tet_mode(today, days_left, tet_name):
    """Auto Tết Mode theo UTC+7: Trước Tết / Đêm Giao Thừa / Mùng 1-3 / Sau Mùng 3."""
    eve_date = datetime.date(2027, 2, 5)
    mung1 = datetime.date(2027, 2, 6)
    mung3 = datetime.date(2027, 2, 8)

    if today == eve_date:
        return dict(
            mode="eve",
            bloc_label="ĐÊM GIAO THỪA (UTC+7)",
            countdown_num="GIAO THỪA",
            countdown_font=FONT_SANS,
            countdown_size=62,
            countdown_sub="ĐÓN XUÂN ĐINH MÙI 2027 · CHÚC MỪNG NĂM MỚI",
            double_fireworks=True,
            bloom_factor=0.80,
        )
    if mung1 <= today <= mung3:
        day_idx = (today - mung1).days + 1
        return dict(
            mode=f"mung{day_idx}",
            bloc_label=f"MÙNG {day_idx} TẾT ĐINH MÙI 2027",
            countdown_num=f"MÙNG {day_idx}",
            countdown_font=FONT_SANS,
            countdown_size=76,
            countdown_sub=f"CHÚC MỪNG NĂM MỚI · MÙNG {day_idx} TẾT ĐINH MÙI 2027",
            double_fireworks=False,
            bloom_factor=0.62,
        )
    # Trước Tết hoặc sau Mùng 3 (tự đếm ngược sang Tết năm tiếp theo)
    return dict(
        mode="countdown",
        bloc_label="CÒN LẠI (UTC+7)",
        countdown_num=str(days_left) if days_left > 0 else "TẾT!",
        countdown_font=FONT_SERIF if days_left > 0 else FONT_SANS,
        countdown_size=138 if days_left > 0 else 92,
        countdown_sub="NGÀY NỮA ĐẾN MÙNG 1" if days_left > 0 else "CHÚC MỪNG NĂM MỚI",
        double_fireworks=False,
        bloom_factor=1.0,
    )


def fetch_url(url, data=None, headers=None):
    req = urllib.request.Request(
        url, data=data, headers={"User-Agent": "tanpphat-world-svg", **(headers or {})}
    )
    with urllib.request.urlopen(req, timeout=20) as res:
        return res.read().decode("utf-8")


def fetch_from_page():
    page = fetch_url(f"https://github.com/users/{USER}/contributions")
    cells = {
        cid: date for date, cid in re.findall(r'data-date="([\d-]+)"[^>]*?id="([^"]+)"', page)
    }
    out = {}
    for cid, tip in re.findall(r'<tool-tip[^>]*?for="([^"]+)"[^>]*>([^<]*)<', page):
        if cid in cells:
            m = re.match(r"\s*([\d,]+) contribution", tip)
            out[cells[cid]] = int(m.group(1).replace(",", "")) if m else 0
    return out


def fetch_from_api(token):
    query = (
        "query($u:String!){user(login:$u){contributionsCollection{"
        "contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    )
    body = json.dumps({"query": query, "variables": {"u": USER}}).encode("utf-8")
    raw = json.loads(
        fetch_url(
            "https://api.github.com/graphql",
            body,
            {"Authorization": "Bearer " + token, "Content-Type": "application/json"},
        )
    )
    weeks = raw["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def fetch_lantern_stats(user, token):
    try:
        url = f"https://api.github.com/repos/{user}/{user}/issues?state=all&per_page=100"
        headers = {"Accept": "application/vnd.github+json"}
        if token:
            headers["Authorization"] = "Bearer " + token
        issues = json.loads(fetch_url(url, headers=headers))
        if not isinstance(issues, list):
            return (0, "")
        matches = []
        for item in issues:
            if "pull_request" in item:
                continue
            title = (item.get("title") or "").lower()
            if "🏮" in title or "hoa đăng" in title or "thắp đèn" in title:
                matches.append(item)
        if not matches:
            return (0, "")
        last_user = (matches[0].get("user") or {}).get("login", "")
        return (len(matches), last_user)
    except Exception as exc:
        print(f"[warn] lantern stats fetch failed: {exc}", file=sys.stderr)
        return (0, "")


def load_contributions():
    try:
        data = fetch_from_page()
        if data:
            return data
    except Exception as exc:
        print(f"[warn] public page fetch failed: {exc}", file=sys.stderr)
    token = os.environ.get("GITHUB_TOKEN", "")
    if token:
        try:
            data = fetch_from_api(token)
            if data:
                return data
        except Exception as exc:
            print(f"[warn] graphql fetch failed: {exc}", file=sys.stderr)
    return {}


def compute_stats(contrib, today, num_days=84):
    series = []
    for i in range(num_days - 1, -1, -1):
        d = today - datetime.timedelta(days=i)
        series.append((d, int(contrib.get(d.isoformat(), 0))))
    total_recent = sum(v for _, v in series)
    streak = 0
    for d, v in reversed(series):
        if v > 0:
            streak += 1
        elif d == today:
            continue
        else:
            break
    year_prefix = f"{today.year}-"
    year_total = sum(int(v) for k, v in contrib.items() if k.startswith(year_prefix))
    return series, total_recent, streak, year_total


def level_for_count(count, max_count):
    if count <= 0:
        return 0
    if max_count <= 4:
        return min(4, count)
    ratio = count / max_count
    if ratio < 0.25:
        return 1
    if ratio < 0.5:
        return 2
    if ratio < 0.78:
        return 3
    return 4


def draw_dong_son_bg(cx, cy, max_r, p):
    parts = [f'<g opacity="{p["drum_op"]}" fill="none" stroke="{p["drum"]}">']
    for frac, sw, dash in [
        (0.24, 1.4, ""),
        (0.38, 1.0, "4 6"),
        (0.52, 1.5, ""),
        (0.68, 1.1, "2 7"),
        (0.84, 1.2, ""),
        (1.00, 0.9, "6 8"),
    ]:
        r = max_r * frac
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" stroke-width="{sw}"{da}/>')
    r_inner = max_r * 0.10
    r_outer = max_r * 0.22
    for i in range(12):
        ang = i * math.pi / 6.0
        x1 = cx + math.cos(ang) * r_inner
        y1 = cy + math.sin(ang) * r_inner
        x2 = cx + math.cos(ang) * r_outer
        y2 = cy + math.sin(ang) * r_outer
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke-width="1.3"/>')
    parts.append("</g>")
    return "".join(parts)


def draw_cloud(x, y, scale, p):
    return (
        f'<g transform="translate({x},{y}) scale({scale})" opacity="{p["cloud_op"]}" fill="{p["cloud"]}">'
        '<path d="M0,18 C0,8 10,4 18,9 C22,-2 40,-4 46,6 C56,4 66,10 66,18 Z"/>'
        "</g>"
    )


def draw_blossom(x, y, r, color, center_color, rot=0.0):
    """Vẽ hoa mai/đào 5 cánh hình giọt nước/tim mềm xoay tự nhiên kèm nhụy tia mảnh."""
    parts = [f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})">']
    pw = r * 0.44
    pm = r * 0.30
    ph = r * 1.06
    pn = r * 0.96
    px1 = r * 0.16
    px2 = r * 0.05
    petal_d = (
        f"M0,{-r*0.06:.2f} "
        f"C{-pm:.2f},{-r*0.36:.2f} {-pw:.2f},{-r*0.84:.2f} {-px1:.2f},{-ph:.2f} "
        f"C{-px2:.2f},{-ph*1.06:.2f} {-r*0.01:.2f},{-pn*1.04:.2f} 0,{-pn:.2f} "
        f"C{r*0.01:.2f},{-pn*1.04:.2f} {px2:.2f},{-ph*1.06:.2f} {px1:.2f},{-ph:.2f} "
        f"C{pw:.2f},{-r*0.84:.2f} {pm:.2f},{-r*0.36:.2f} 0,{-r*0.06:.2f} Z"
    )
    for i in range(5):
        ang = i * 72
        op = 0.96 if i % 2 == 0 else 0.90
        parts.append(
            f'<path d="{petal_d}" transform="rotate({ang})" '
            f'fill="{color}" fill-opacity="{op}" stroke="{center_color}" '
            f'stroke-width="{max(0.28, r*0.032):.2f}" stroke-opacity="0.22"/>'
        )
    parts.append(f'<circle cx="0" cy="0" r="{r*0.26:.2f}" fill="{center_color}" opacity="0.24"/>')
    for j in range(7):
        ang = j * (360.0 / 7.0) + 12.0
        rad = math.radians(ang)
        sl = r * (0.46 if j % 2 == 0 else 0.36)
        sx, sy = math.cos(rad) * sl, math.sin(rad) * sl
        parts.append(
            f'<line x1="0" y1="0" x2="{sx:.2f}" y2="{sy:.2f}" '
            f'stroke="{center_color}" stroke-width="{max(0.35, r*0.04):.2f}" stroke-linecap="round" opacity="0.72"/>'
        )
        parts.append(
            f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{max(0.65, r*0.078):.2f}" '
            f'fill="#fef08a" stroke="{center_color}" stroke-width="0.28" opacity="0.95"/>'
        )
    parts.append(f'<circle cx="0" cy="0" r="{max(0.95, r*0.13):.2f}" fill="{center_color}" opacity="0.90"/>')
    parts.append("</g>")
    return "".join(parts)


def draw_bud(x, y, r, color, calyx_color, angle=0.0):
    """Vẽ nụ hoa nhỏ tròn bám dọc cành."""
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle:.1f})">'
        f'<ellipse cx="0" cy="{-r*0.42:.2f}" rx="{r*0.76:.2f}" ry="{r*0.92:.2f}" fill="{color}" opacity="0.95"/>'
        f'<path d="M{-r*0.72:.2f},{-r*0.05:.2f} Q0,{r*0.62:.2f} {r*0.72:.2f},{-r*0.05:.2f} Q0,{r*0.26:.2f} {-r*0.72:.2f},{-r*0.05:.2f} Z" fill="{calyx_color}" opacity="0.92"/>'
        "</g>"
    )


def draw_leaf(x, y, length, angle, color, vein_color="#3f6212"):
    """Vẽ lá lộc non nhọn mềm kèm gân lá mảnh."""
    w = length * 0.34
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle:.1f})">'
        f'<path d="M0,0 C{-w:.2f},{-length*0.32:.2f} {-w*0.86:.2f},{-length*0.72:.2f} 0,{-length:.2f} '
        f'C{w*0.86:.2f},{-length*0.72:.2f} {w:.2f},{-length*0.32:.2f} 0,0 Z" fill="{color}" opacity="0.88"/>'
        f'<path d="M0,{-length*0.06:.2f} Q{-w*0.08:.2f},{-length*0.50:.2f} 0,{-length*0.88:.2f}" '
        f'fill="none" stroke="{vein_color}" stroke-width="0.65" stroke-linecap="round" opacity="0.45"/>'
        "</g>"
    )


def draw_ornate_corners(w, h, p, scale=1.0):
    """Vẽ 4 góc khung đối xứng Hoa Văn Trống Đồng / Mây Cổ Đa Tầng siêu mảnh."""
    is_dark = (p is DARK)
    c_gold = "#e5b84b" if is_dark else "#9a6b24"
    c_bright = "#fde047" if is_dark else "#b45309"
    c_accent = "#d4a017" if is_dark else "#a63a2b"
    op_main = 0.76 if is_dark else 0.56
    op_mid = 0.62 if is_dark else 0.44
    op_soft = 0.46 if is_dark else 0.34
    pad = 26 if scale >= 0.9 else 20
    rays = [f'<line x1="{17.5*math.cos(math.radians(d)):.1f}" y1="{17.5*math.sin(math.radians(d)):.1f}" x2="{25.0*math.cos(math.radians(d)):.1f}" y2="{25.0*math.sin(math.radians(d)):.1f}"/>' for d in (12, 24, 36, 48, 60, 72, 78)]
    dots = [f'<circle cx="{21.3*math.cos(math.radians(d)):.1f}" cy="{21.3*math.sin(math.radians(d)):.1f}" r="1.45" fill="none" stroke="{c_gold}" stroke-width="0.6"/><circle cx="{21.3*math.cos(math.radians(d)):.1f}" cy="{21.3*math.sin(math.radians(d)):.1f}" r="0.5" fill="{c_bright}" stroke="none"/>' for d in (18, 30, 42, 54, 66)]
    outer_dots = [f'<circle cx="{30.8*math.cos(math.radians(d)):.1f}" cy="{30.8*math.sin(math.radians(d)):.1f}" r="0.7" fill="{c_accent}" stroke="none"/>' for d in (10, 22, 34, 46, 58, 70, 80)]
    teeth = [f"M{35.0*math.cos(math.radians(d-3)):.1f},{35.0*math.sin(math.radians(d-3)):.1f} L{38.2*math.cos(math.radians(d)):.1f},{38.2*math.sin(math.radians(d)):.1f} L{35.0*math.cos(math.radians(d+3)):.1f},{35.0*math.sin(math.radians(d+3)):.1f}" for d in range(8, 84, 8)]
    corner_svg = (
        f'<g fill="none" stroke="{c_gold}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M0,58 L0,9 A9,9 0 0,1 9,0 L58,0" stroke-width="1.05" opacity="{op_main}"/>'
        f'<path d="M4,54 L4,12 L10,12 L10,6 L16,6 L16,12 L12,12 L12,9.5" stroke-width="0.7" opacity="{op_mid}"/>'
        f'<path d="M54,4 L12,4 L12,10 L6,10 L6,16 L12,16 L12,12 L9.5,12" stroke-width="0.7" opacity="{op_mid}"/>'
        f'<path d="M0,58 L4,54 L4,45 L7.5,45 L7.5,50 L10.5,50" stroke-width="0.6" opacity="{op_soft}"/>'
        f'<path d="M58,0 L54,4 L45,4 L45,7.5 L50,7.5 L50,10.5" stroke-width="0.6" opacity="{op_soft}"/>'
        f'<g stroke="{c_gold}" stroke-width="0.75" opacity="{op_main}"><path d="M0,17 A17,17 0 0,0 17,0"/><path d="M0,26 A26,26 0 0,0 26,0" stroke-width="0.85"/><path d="M0,35 A35,35 0 0,0 35,0" stroke-width="0.7"/></g>'
        f'<g stroke="{c_bright}" stroke-width="0.65" opacity="{op_mid}">{"".join(rays)}</g>'
        f'<g opacity="{op_main}">{"".join(dots)}</g>'
        f'<g opacity="{op_mid}">{"".join(outer_dots)}</g>'
        f'<path d="{" ".join(teeth)}" stroke="{c_gold}" stroke-width="0.6" opacity="{op_soft}"/>'
        f'<g stroke="{c_accent}" stroke-width="0.75" opacity="{op_mid}"><path d="M40.5,12 C45,11 49.5,15 47.5,19.5 C46,22.5 42,22 41,19"/><path d="M12,40.5 C11,45 15,49.5 19.5,47.5 C22.5,46 22,42 19,41"/><path d="M36,24 C40.5,27 42.5,33 38.5,38.5 C33,42.5 27,40.5 24,36"/></g>'
        f'<g transform="translate(8.5,8.5) rotate(45)" stroke="{c_bright}" stroke-width="0.65" opacity="{op_main}"><ellipse cx="0" cy="-3.2" rx="1.3" ry="2.6" fill="{c_accent}" opacity="{op_mid}"/><ellipse cx="0" cy="3.2" rx="1.3" ry="2.6" fill="{c_accent}" opacity="{op_mid}"/><ellipse cx="-3.2" cy="0" rx="2.6" ry="1.3" fill="{c_accent}" opacity="{op_mid}"/><ellipse cx="3.2" cy="0" rx="2.6" ry="1.3" fill="{c_accent}" opacity="{op_mid}"/><circle cx="0" cy="0" r="1.2" fill="{c_bright}" stroke="none"/></g>'
        f'<circle cx="58" cy="0" r="1.15" fill="{c_bright}" stroke="none" opacity="{op_main}"/>'
        f'<circle cx="0" cy="58" r="1.15" fill="{c_bright}" stroke="none" opacity="{op_main}"/>'
        '</g>'
    )
    corners = [(pad, pad, scale, scale), (w - pad, pad, -scale, scale), (pad, h - pad, scale, -scale), (w - pad, h - pad, -scale, -scale)]
    return "".join(f'<g transform="translate({x},{y}) scale({sx},{sy})">{corner_svg}</g>' for x, y, sx, sy in corners)


def draw_branch(p, x=710, y=6, scale=0.88, flip=False):
    """Vẽ cành hoa mai/đào thủy mặc uốn lượn mềm mại, gốc dày vuốt thon ra ngọn kèm nụ và lá lộc non."""
    sx = -scale if flip else scale
    leaf_c = "#84cc16" if p is DARK else "#65a30d"
    vein_c = "#365314"
    br = p["branch"]
    mai = p["blossom_mai"]
    dao = p["blossom_dao"]
    ctr = p["blossom_center"]
    return (
        f'<g transform="translate({x},{y}) scale({sx},{scale})">'
        # Cành chính uốn lượn vuốt thon (nét bút thủy mặc gốc dày ngọn mảnh)
        f'<path d="M336,-18 C286,10 242,24 198,48 C162,68 134,82 96,106 C58,130 24,146 -14,168 '
        f'C-18,170 -16,174 -11,171 C28,150 62,136 102,113 C140,91 168,78 206,58 '
        f'C249,35 294,22 342,-4 Z" fill="{br}" opacity="0.96"/>'
        # Nhánh phụ trên vươn cong tự nhiên
        f'<path d="M204,48 C184,22 154,10 118,6 C100,4 88,2 78,-2 '
        f'C76,0 78,3 82,4 C98,8 114,11 132,16 C158,24 180,38 194,57 Z" fill="{br}" opacity="0.94"/>'
        # Nhánh phụ dưới buông rủ mềm mại
        f'<path d="M134,87 C118,118 102,140 80,158 C66,169 54,175 44,180 '
        f'C44,182 47,183 50,181 C66,173 82,165 98,150 C118,131 132,112 144,88 Z" fill="{br}" opacity="0.92"/>'
        # Nhánh con ngắn rủ sang phải
        f'<path d="M254,28 C246,48 238,62 222,74 C221,76 223,77 226,76 C244,64 254,48 262,28 Z" fill="{br}" opacity="0.90"/>'
        # Nét ánh sáng nhẹ dọc thân cành tạo chiều sâu sơn mài
        f'<path d="M326,-10 C278,16 238,30 198,52 C164,70 132,88 94,110" '
        f'fill="none" stroke="#fef3c7" stroke-width="1.2" stroke-linecap="round" opacity="0.18"/>'
        # Lá lộc non nhọn mềm
        + draw_leaf(194, 42, 16, -42, leaf_c, vein_c)
        + draw_leaf(150, 18, 13, -72, leaf_c, vein_c)
        + draw_leaf(118, 102, 15, 132, leaf_c, vein_c)
        + draw_leaf(74, 158, 12, 158, leaf_c, vein_c)
        + draw_leaf(256, 48, 13, 146, leaf_c, vein_c)
        + draw_leaf(28, 146, 13, -124, leaf_c, vein_c)
        + draw_leaf(240, 22, 14, -18, leaf_c, vein_c)
        # Nụ hoa nhỏ tròn bám dọc cành
        + draw_bud(82, 2, 4.2, dao, ctr, -66)
        + draw_bud(168, 22, 3.8, mai, ctr, -24)
        + draw_bud(218, 72, 4.0, mai, ctr, 132)
        + draw_bud(48, 178, 3.8, dao, ctr, 156)
        + draw_bud(12, 158, 3.6, mai, ctr, -138)
        + draw_bud(284, 16, 4.0, dao, ctr, -36)
        # Hoa mai & hoa đào nhiều cỡ xoay tự nhiên
        + draw_blossom(138, 86, 13.0, mai, ctr, rot=18)
        + draw_blossom(112, 10, 9.8, dao, ctr, rot=-26)
        + draw_blossom(166, 36, 8.6, mai, ctr, rot=42)
        + draw_blossom(88, 142, 10.6, dao, ctr, rot=11)
        + draw_blossom(42, 132, 9.2, mai, ctr, rot=-32)
        + draw_blossom(242, 40, 11.2, dao, ctr, rot=29)
        + draw_blossom(188, 66, 7.6, dao, ctr, rot=-14)
        + "</g>"
    )


def draw_seal(x, y, line1, line2, p, size=68, prefix="pf"):
    half = size / 2.0
    return (
        f'<g transform="translate({x},{y}) rotate(-4)">'
        f'<g transform="translate({half:.1f},{half:.1f})">'
        f'<rect class="stamp-ripple" x="{-half:.1f}" y="{-half:.1f}" width="{size}" height="{size}" rx="6" fill="none" stroke="{p["seal"]}" stroke-width="3.2"/>'
        f'<g class="stamp-drop">'
        f'<rect x="{-half:.1f}" y="{-half:.1f}" width="{size}" height="{size}" rx="5" fill="{p["seal"]}" opacity="0.95"/>'
        f'<rect x="{-half:.1f}" y="{-half:.1f}" width="{size}" height="{size}" rx="5" fill="url(#{prefix}_shine_overlay)" opacity="0.50"/>'
        f'<rect x="{4-half:.1f}" y="{4-half:.1f}" width="{size-8}" height="{size-8}" rx="3" fill="none" stroke="#fef3c7" stroke-width="1.2" opacity="0.78"/>'
        f'<text x="0" y="{size*0.43-half:.1f}" text-anchor="middle" font-family="{FONT_SANS}" font-size="{size*0.23:.1f}" font-weight="700" fill="#fef3c7">{esc(line1)}</text>'
        f'<text x="0" y="{size*0.77-half:.1f}" text-anchor="middle" font-family="{FONT_SANS}" font-size="{size*0.23:.1f}" font-weight="700" fill="#fef3c7">{esc(line2)}</text>'
        "</g></g></g>"
    )


def draw_global_fx_styles(is_night=False):
    return """<style><![CDATA[
    .reveal-1 { animation: softReveal 0.65s ease-out 0.00s both; }
    .reveal-2 { animation: softReveal 0.65s ease-out 0.14s both; }
    .reveal-3 { animation: softReveal 0.65s ease-out 0.28s both; }
    .reveal-4 { animation: softReveal 0.65s ease-out 0.42s both; }
    @keyframes softReveal {
      from { opacity: 0;  }
      to   { opacity: 1;  }
    }
    .halo-spin {
      transform-origin: 0px 0px;
      animation: haloSpin 60s linear infinite;
    }
    @keyframes haloSpin {
      from { transform: rotate(0deg); }
      to   { transform: rotate(360deg); }
    }
    .goat-float { animation: goatFloat 4.2s ease-in-out infinite; }
    @keyframes goatFloat {
      0%, 100% {  }
      50%      { transform: translateY(-4px); }
    }
    .bell-sway {
      transform-origin: 0px 0px;
      animation: bellSway 3.2s ease-in-out infinite;
    }
    @keyframes bellSway {
      0%, 100% { transform: rotate(-9deg); }
      50%      { transform: rotate(9deg); }
    }
    .lantern-sway-a {
      transform-origin: 0px 0px;
      animation: lanternSway 5.4s ease-in-out infinite;
    }
    .lantern-sway-b {
      transform-origin: 0px 0px;
      animation: lanternSway 6.0s ease-in-out -2.6s infinite;
    }
    @keyframes lanternSway {
      0%, 100% { transform: rotate(-3deg); }
      50%      { transform: rotate(3deg); }
    }
    .lantern-glow {
      animation: lanternPulse 3.6s ease-in-out infinite;
    }
    @keyframes lanternPulse {
      0%, 100% { opacity: 0.34; }
      50%      { opacity: 0.72; }
    }
    .fw-burst {
      pointer-events: none;
      transform-origin: 0px 0px;
      opacity: 0;
      animation-name: fwBurst;
      animation-timing-function: ease-out;
      animation-iteration-count: infinite;
    }
    @keyframes fwBurst {
      0%   { opacity: 0; transform: scale(0.18) rotate(0deg); }
      14%  { opacity: 0.56; transform: scale(0.72) rotate(6deg); }
      30%  { opacity: 0.36; transform: scale(1.06) rotate(12deg); }
      44%, 100% { opacity: 0; transform: scale(1.18) rotate(16deg); }
    }
    .petal-drift {
      pointer-events: none;
      opacity: 0;
      animation-timing-function: linear;
      animation-iteration-count: infinite;
    }
    @keyframes petalDriftA {
      0%   { opacity: 0; transform: translate(0px, 0px) rotate(0deg); }
      10%  { opacity: 0.62; }
      50%  { opacity: 0.55; transform: translate(-86px, 145px) rotate(140deg); }
      88%  { opacity: 0.42; }
      100% { opacity: 0; transform: translate(-172px, 290px) rotate(290deg); }
    }
    @keyframes petalDriftB {
      0%   { opacity: 0; transform: translate(0px, 0px) rotate(18deg); }
      12%  { opacity: 0.58; }
      55%  { opacity: 0.48; transform: translate(78px, 160px) rotate(-130deg); }
      88%  { opacity: 0.38; }
      100% { opacity: 0; transform: translate(152px, 310px) rotate(-260deg); }
    }
    .sparkle-twinkle {
      pointer-events: none;
      transform-origin: 0px 0px;
      animation-name: sparkleTwinkle;
      animation-timing-function: ease-in-out;
      animation-iteration-count: infinite;
    }
    @keyframes sparkleTwinkle {
      0%, 100% { opacity: 0.14; transform: scale(0.55) rotate(0deg); }
      50%      { opacity: 0.92; transform: scale(1.08) rotate(22deg); }
    }
    .stamp-drop {
      transform-origin: 0px 0px;
      animation: stampDrop 0.48s cubic-bezier(0.22, 1.35, 0.36, 1) 0.45s both;
    }
    @keyframes stampDrop {
      0%   { opacity: 0; transform: scale(1.85); }
      58%  { opacity: 1; transform: scale(0.93); }
      100% { opacity: 1; transform: scale(1); }
    }
    .stamp-ripple {
      pointer-events: none;
      transform-origin: 0px 0px;
      opacity: 0;
      animation: stampRipple 0.6s ease-out 0.68s both;
    }
    @keyframes stampRipple {
      0%   { opacity: 0.65; transform: scale(1); }
      100% { opacity: 0; transform: scale(1.58); }
    }
    .hoa-dang-flame {
      transform-origin: 0px -3px;
      animation-name: flameFlicker;
      animation-timing-function: ease-in-out;
      animation-iteration-count: infinite;
    }
    @keyframes flameFlicker {
      0%, 100% { transform: scale(1, 1) rotate(-2deg); opacity: 0.94; }
      25%      { transform: scale(0.95, 1.09) rotate(2.5deg); opacity: 1; }
      50%      { transform: scale(1.04, 0.94) rotate(-1.5deg); opacity: 0.88; }
      75%      { transform: scale(0.97, 1.06) rotate(2deg); opacity: 0.98; }
    }
    .hoa-dang-glow {
      pointer-events: none;
      transform-origin: 0px -7px;
      animation-name: flameGlow;
      animation-timing-function: ease-in-out;
      animation-iteration-count: infinite;
    }
    @keyframes flameGlow {
      0%, 100% { opacity: 0.42; transform: scale(0.94); }
      50%      { opacity: 0.78; transform: scale(1.10); }
    }
    @media (prefers-reduced-motion: reduce) {
      .reveal-1, .reveal-2, .reveal-3, .reveal-4,
      .halo-spin, .goat-float, .bell-sway,
      .lantern-sway-a, .lantern-sway-b, .lantern-glow,
      .fw-burst, .petal-drift, .sparkle-twinkle,
      .mai-glow, .mai-bloom, .stamp-drop, .stamp-ripple, .hoa-dang-flame, .hoa-dang-glow {
        animation: none !important;
        transition: none !important;
      }
      .reveal-1, .reveal-2, .reveal-3, .reveal-4 {
        opacity: 1 !important;
        
      }
      .count-step {
        display: none !important;
      }
      .count-final {
        visibility: visible !important;
        opacity: 1 !important;
      }
      .stamp-drop {
        opacity: 1 !important;
        transform: none !important;
      }
      .stamp-ripple {
        opacity: 0 !important;
      }
    }
  ]]></style>""".replace("opacity: 0.34;", "opacity: 0.56;" if is_night else "opacity: 0.34;").replace("opacity: 0.72;", "opacity: 0.96;" if is_night else "opacity: 0.72;").replace("14%  { opacity: 0.56;", "14%  { opacity: 0.88;" if is_night else "14%  { opacity: 0.48;").replace("30%  { opacity: 0.36;", "30%  { opacity: 0.58;" if is_night else "30%  { opacity: 0.30;").replace("opacity: 0.14;", "opacity: 0.28;" if is_night else "opacity: 0.14;").replace("opacity: 0.92;", "opacity: 1.00;" if is_night else "opacity: 0.88;")


def draw_count_up(x, y, value, font_family, font_size, fill, delay_start=0.35, use_comma=True, suffix_tspan=""):
    """Dùng SMIL <set> để số thống kê chạy đếm lên giá trị thật khi mở trang."""
    def fmt(n):
        return f"{int(n):,}" if use_comma else str(int(n))

    if value <= 0:
        return (
            f'<text class="count-final" x="{x}" y="{y}" font-family="{font_family}" '
            f'font-size="{font_size}" font-weight="700" fill="{fill}">{fmt(0)}{suffix_tspan}</text>'
        )

    fracs = [0.0, 0.24, 0.51, 0.77, 0.93]
    step_dur = 0.095
    parts = []
    for idx, frac in enumerate(fracs):
        v = int(round(value * frac))
        t0 = delay_start + idx * step_dur
        t1 = t0 + step_dur
        parts.append(
            f'<text class="count-step" x="{x}" y="{y}" font-family="{font_family}" '
            f'font-size="{font_size}" font-weight="700" fill="{fill}" visibility="hidden">'
            f'<set attributeName="visibility" to="visible" begin="{t0:.3f}s" end="{t1:.3f}s"/>'
            f'{fmt(v)}{suffix_tspan}</text>'
        )
    t_final = delay_start + len(fracs) * step_dur
    parts.append(
        f'<text class="count-final" x="{x}" y="{y}" font-family="{font_family}" '
        f'font-size="{font_size}" font-weight="700" fill="{fill}" visibility="hidden">'
        f'<set attributeName="visibility" to="visible" begin="{t_final:.3f}s"/>'
        f'{fmt(value)}{suffix_tspan}</text>'
    )
    return "".join(parts)


def draw_lanterns(p, left_x=42, right_x=958, cy=26, sc=0.86, is_night=False):
    gold = "#e5b84b" if p is DARK else "#b45309"
    gold_hi = "#fde047" if p is DARK else "#f59e0b"
    red_body = "#b91c1c"
    red_deep = "#7f1d1d"
    parts = []
    night_halo = f'<circle cx="0" cy="34" r="40" fill="{gold_hi}" opacity="0.26" class="lantern-glow"/>' if is_night else ""
    halo_r = 29 if is_night else 24
    for cx, y0, cls in [(left_x, cy, "lantern-sway-a"), (right_x, cy, "lantern-sway-b")]:
        parts.append(
            f'<g transform="translate({cx},{y0}) scale({sc})">'
            f'<g class="{cls}">'
            f'<line x1="0" y1="0" x2="0" y2="14" stroke="{gold}" stroke-width="1.6"/>'
            f'{night_halo}<circle cx="0" cy="34" r="{halo_r}" fill="{gold_hi}" class="lantern-glow"/>'
            f'<rect x="-7" y="13" width="14" height="5" rx="2" fill="{gold}"/>'
            f'<ellipse cx="0" cy="34" rx="16" ry="18" fill="{red_body}" stroke="{gold}" stroke-width="1.2"/>'
            f'<ellipse cx="0" cy="34" rx="9" ry="17.5" fill="none" stroke="{gold}" stroke-width="0.9" opacity="0.72"/>'
            f'<line x1="0" y1="16.5" x2="0" y2="51.5" stroke="{gold}" stroke-width="0.8" opacity="0.68"/>'
            f'<ellipse cx="0" cy="34" rx="6.5" ry="10.5" fill="{gold_hi}" class="lantern-glow"/>'
            f'<rect x="-7" y="50" width="14" height="5" rx="2" fill="{gold}"/>'
            f'<circle cx="0" cy="59" r="2.6" fill="{gold}"/>'
            f'<line x1="-2.2" y1="61" x2="-3.4" y2="75" stroke="{red_deep}" stroke-width="1.5" stroke-linecap="round"/>'
            f'<line x1="0" y1="61" x2="0" y2="77" stroke="{gold}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<line x1="2.2" y1="61" x2="3.4" y2="75" stroke="{red_deep}" stroke-width="1.5" stroke-linecap="round"/>'
            '</g></g>'
        )
    return "".join(parts)


def draw_night_hoa_dang(w, h, p, is_night, is_mobile=False):
    if not is_night:
        return ""
    is_dark = (p is DARK)
    gid = "hd_m" if is_mobile else "hd_d"
    grad_id = f"{gid}_band"
    halo_id = f"{gid}_halo"
    gold = "#e5b84b" if is_dark else "#b45309"
    gold_hi = "#fde047" if is_dark else "#f59e0b"
    red_petal = "#c82828" if is_dark else "#b91c1c"
    red_deep = "#7f1d1d"
    band_op = "0.28" if is_dark else "0.18"
    halo_op = "0.62" if is_dark else "0.40"
    band_h = 72 if is_mobile else 108
    band_rx = 20 if is_mobile else 22

    defs = (
        f'<defs>'
        f'<linearGradient id="{grad_id}" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="#f59e0b" stop-opacity="{band_op}"/>'
        f'<stop offset="48%" stop-color="#fbbf24" stop-opacity="{float(band_op)*0.45:.3f}"/>'
        f'<stop offset="100%" stop-color="#fde047" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<radialGradient id="{halo_id}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fde047" stop-opacity="{halo_op}"/>'
        f'<stop offset="45%" stop-color="#f59e0b" stop-opacity="{float(halo_op)*0.45:.3f}"/>'
        f'<stop offset="100%" stop-color="#f59e0b" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )
    glow_band = f'<rect x="2" y="{h - band_h - 2}" width="{w - 4}" height="{band_h}" rx="{band_rx}" fill="url(#{grad_id})"/>'

    if is_mobile:
        items = [
            (172, 1100, 0.50, 2.7, 3.6, 0.0),
            (270, 1100, 0.56, 3.1, 4.1, -1.1),
            (368, 1100, 0.50, 2.8, 3.8, -2.0),
        ]
    else:
        items = [
            (326, 788, 0.72, 2.6, 3.6, 0.0),
            (378, 788, 0.76, 3.1, 4.2, -0.9),
            (430, 788, 0.70, 2.8, 3.8, -1.7),
            (520, 788, 0.70, 2.9, 3.9, -0.4),
            (572, 788, 0.76, 3.2, 4.1, -1.3),
            (624, 788, 0.72, 2.7, 3.5, -2.1),
        ]

    lanterns = []
    for cx, cy, sc, dur_f, dur_g, delay in items:
        lanterns.append(
            f'<g transform="translate({cx},{cy}) scale({sc})">'
            f'<circle cx="0" cy="-7" r="24" fill="url(#{halo_id})" class="hoa-dang-glow" style="animation-duration:{dur_g}s;animation-delay:{delay}s;"/>'
            f'<path d="M0,-12 Q-5.5,-5 0,2.5 Q5.5,-5 0,-12 Z" fill="{red_deep}" stroke="{gold}" stroke-width="0.6"/>'
            f'<path d="M-2,2 Q-16,-2 -18,-10 Q-10,-8 -1,0 Z" fill="{red_petal}" stroke="{gold}" stroke-width="0.8"/>'
            f'<path d="M2,2 Q16,-2 18,-10 Q10,-8 1,0 Z" fill="{red_petal}" stroke="{gold}" stroke-width="0.8"/>'
            f'<path d="M-1,4 Q-11,2 -11,-8 Q-4,-4 0,3 Z" fill="{red_petal}" stroke="{gold_hi}" stroke-width="0.8"/>'
            f'<path d="M1,4 Q11,2 11,-8 Q4,-4 0,3 Z" fill="{red_petal}" stroke="{gold_hi}" stroke-width="0.8"/>'
            f'<ellipse cx="0" cy="4.2" rx="11.5" ry="3.2" fill="{gold}" opacity="0.90"/>'
            f'<rect x="-2.4" y="-3.5" width="4.8" height="6" rx="1.2" fill="#fef3c7" stroke="{gold}" stroke-width="0.5"/>'
            f'<g class="hoa-dang-flame" style="animation-duration:{dur_f}s;animation-delay:{delay}s;">'
            f'<path d="M0,-17.5 C4.2,-12 4.8,-7 0,-3.5 C-4.8,-7 -4.2,-12 0,-17.5 Z" fill="#f97316"/>'
            f'<path d="M0,-14.5 C2.6,-10.5 2.8,-6.8 0,-4.2 C-2.8,-6.8 -2.6,-10.5 0,-14.5 Z" fill="#fde047"/>'
            f'<ellipse cx="0" cy="-7.2" rx="1.3" ry="2.6" fill="#ffffff" opacity="0.92"/>'
            f'</g>'
            f'</g>'
        )

    return f'<g class="night-hoa-dang">{defs}{glow_band}{"".join(lanterns)}</g>'


def draw_fireworks(p, double_mode=False, mobile=False):
    if mobile:
        specs = [
            (118, 52, 0.44, 8.0, -1.2, p["accent_bright"], p["red"]),
            (420, 58, 0.48, 9.2, -4.4, p["accent"], p["red"]),
        ]
        if double_mode:
            specs.extend([
                (270, 38, 0.50, 7.2, -0.5, p["accent_bright"], p["blossom_dao"]),
                (70, 128, 0.38, 6.8, -2.8, p["accent"], p["accent_bright"]),
            ])
    else:
        specs = [
            (478, 44, 0.56, 8.2, -1.5, p["accent_bright"], p["red"]),
            (786, 40, 0.62, 9.6, -4.8, p["accent"], p["red"]),
            (942, 108, 0.52, 7.6, -2.9, p["accent_bright"], p["accent"]),
        ]
        if double_mode:
            specs.extend([
                (148, 48, 0.60, 7.4, -0.6, p["accent_bright"], p["blossom_dao"]),
                (635, 36, 0.54, 6.8, -3.1, p["accent"], p["accent_bright"]),
                (890, 52, 0.58, 7.9, -5.2, p["blossom_dao"], p["accent_bright"]),
            ])
    out = []
    for cx, cy, sc, dur, delay, c1, c2 in specs:
        rays = []
        for i in range(12):
            ang = i * math.pi / 6.0
            r_in = 10 if i % 2 == 0 else 14
            r_out = 34 if i % 2 == 0 else 26
            col = c1 if i % 2 == 0 else c2
            x1 = math.cos(ang) * r_in
            y1 = math.sin(ang) * r_in
            x2 = math.cos(ang) * r_out
            y2 = math.sin(ang) * r_out
            rays.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{col}" stroke-width="1.35" stroke-linecap="round"/>'
            )
            rays.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="1.5" fill="{col}"/>')
        out.append(
            f'<g transform="translate({cx},{cy}) scale({sc})">'
            f'<g class="fw-burst" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
            f'{"".join(rays)}'
            f'<circle cx="0" cy="0" r="2.2" fill="{c1}"/>'
            '</g></g>'
        )
    return "".join(out)


def draw_falling_petals(p, mobile=False):
    if mobile:
        petals = [
            (90, 55, 0.80, "mai", "petalDriftA", 12.5, -1.2),
            (240, 42, 0.72, "dao", "petalDriftB", 14.8, -5.1),
            (410, 68, 0.78, "mai", "petalDriftA", 13.4, -7.8),
            (160, 420, 0.74, "dao", "petalDriftB", 15.2, -3.5),
            (380, 540, 0.76, "mai", "petalDriftA", 12.9, -6.2),
            (120, 860, 0.70, "dao", "petalDriftB", 16.0, -9.4),
        ]
    else:
        petals = [
            (160, 48, 0.90, "mai", "petalDriftA", 12.5, -1.2),
            (320, 32, 0.78, "dao", "petalDriftA", 15.0, -5.8),
            (490, 56, 0.84, "mai", "petalDriftA", 13.8, -8.4),
            (680, 38, 0.92, "dao", "petalDriftA", 11.4, -3.1),
            (860, 62, 0.82, "mai", "petalDriftA", 14.6, -7.2),
            (955, 130, 0.76, "dao", "petalDriftA", 16.5, -10.5),
            (110, 190, 0.75, "dao", "petalDriftB", 14.2, -4.4),
            (250, 415, 0.80, "mai", "petalDriftB", 17.2, -9.0),
            (560, 390, 0.85, "dao", "petalDriftA", 12.8, -6.3),
            (790, 410, 0.78, "mai", "petalDriftA", 15.8, -2.5),
            (430, 470, 0.72, "mai", "petalDriftB", 16.0, -11.8),
            (910, 490, 0.82, "dao", "petalDriftA", 13.2, -0.7),
        ]
    out = []
    for x, y, sc, kind, anim, dur, delay in petals:
        fill = p["blossom_mai"] if kind == "mai" else p["blossom_dao"]
        stroke = p["blossom_center"]
        out.append(
            f'<g transform="translate({x},{y})">'
            f'<g class="petal-drift" style="animation-name:{anim};animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
            f'<path transform="scale({sc})" d="M0,-6 C4.5,-5.5 6,-1 0,6.5 C-6,-1 -4.5,-5.5 0,-6 Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="0.45" opacity="0.92"/>'
            '</g></g>'
        )
    return "".join(out)


def draw_sparkles(p, mobile=False):
    if mobile:
        spots = [
            (78, 128, 5.2, 3.2, -0.4, p["accent_bright"]),
            (462, 134, 5.4, 3.8, -1.7, p["accent"]),
            (456, 268, 4.8, 4.0, -2.3, p["accent_bright"]),
            (84, 290, 4.6, 3.5, -0.9, p["accent"]),
        ]
    else:
        spots = [
            (824, 156, 6.2, 3.0, -0.4, p["accent_bright"]),
            (948, 178, 5.4, 3.8, -1.7, p["accent"]),
            (946, 266, 5.0, 4.2, -2.6, p["accent_bright"]),
            (846, 304, 5.2, 3.4, -0.9, p["accent_bright"]),
            (932, 352, 5.8, 4.5, -2.1, p["accent"]),
            (118, 44, 5.2, 3.9, -1.2, p["accent_bright"]),
            (728, 42, 5.6, 3.2, -2.8, p["accent"]),
            (908, 72, 6.0, 4.1, -0.6, p["accent_bright"]),
        ]
    out = []
    for x, y, r, dur, delay, color in spots:
        inner = r * 0.28
        d_path = (
            f"M0,{-r:.1f} Q{inner:.1f},{-inner:.1f} {r:.1f},0 "
            f"Q{inner:.1f},{inner:.1f} 0,{r:.1f} "
            f"Q{-inner:.1f},{inner:.1f} {-r:.1f},0 "
            f"Q{-inner:.1f},{-inner:.1f} 0,{-r:.1f} Z"
        )
        out.append(
            f'<g transform="translate({x},{y})">'
            f'<path class="sparkle-twinkle" d="{d_path}" fill="{color}" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
            '</g>'
        )
    return "".join(out)


def draw_goat_mascot(x, y, scale, p, prefix="pf"):
    """Linh vật Con Dê Đinh Mùi 2027 cắt giấy + vệt ánh kim quét chéo."""
    gold = p["accent"]
    gold_hi = "#fde047" if p is DARK else "#d97706"
    red = p["red"]
    red_deep = p["red_deep"]

    halo_rays = []
    for i in range(16):
        ang = i * math.pi / 8.0
        ca, sa = math.cos(ang), math.sin(ang)
        r0 = 46.5
        r1 = 55.5 if i % 2 == 0 else 51.5
        spread = 0.09 if i % 2 == 0 else 0.06
        x1, y1 = math.cos(ang - spread) * r0, math.sin(ang - spread) * r0
        x2, y2 = ca * r1, sa * r1
        x3, y3 = math.cos(ang + spread) * r0, math.sin(ang + spread) * r0
        col = gold_hi if i % 2 == 0 else gold
        halo_rays.append(
            f'<polygon points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f} {x3:.1f},{y3:.1f}" fill="{col}"/>'
        )
        ang_d = ang + math.pi / 16.0
        halo_rays.append(
            f'<circle cx="{math.cos(ang_d)*48.8:.1f}" cy="{math.sin(ang_d)*48.8:.1f}" r="1.15" fill="{red}"/>'
        )

    return (
        f'<g transform="translate({x},{y}) scale({scale})">'
        f'<g transform="translate(120,120) scale(1.65)" opacity="{p["halo_op"]}">'
        f'<circle cx="0" cy="0" r="44" fill="{red_deep}" opacity="0.48"/>'
        f'<g class="halo-spin">'
        f'<circle cx="0" cy="0" r="56.5" fill="none" stroke="{gold}" stroke-width="0.9" stroke-dasharray="3 4"/>'
        f'<circle cx="0" cy="0" r="45.5" fill="none" stroke="{gold}" stroke-width="1.3"/>'
        f'<circle cx="0" cy="0" r="41" fill="none" stroke="{gold_hi}" stroke-width="0.7" stroke-dasharray="2 3"/>'
        f'{"".join(halo_rays)}'
        '</g></g>'
        f'<g class="goat-float">'
        f'<path d="{GOAT_PATH_D}" fill-rule="evenodd" fill="url(#{prefix}_goatGrad)"/>'
        f'<path d="{GOAT_PATH_D}" fill-rule="evenodd" fill="url(#{prefix}_shine_overlay)" opacity="0.62"/>'
        '</g></g>'
    )


def draw_lotus_divider(y, p, cx=500, x_left=62, x_right=938):
    return (
        f'<g opacity="0.9">'
        f'<line x1="{x_left}" y1="{y}" x2="{cx-58}" y2="{y}" stroke="{p["card_border"]}" stroke-width="1.2" opacity="0.55"/>'
        f'<line x1="{cx+58}" y1="{y}" x2="{x_right}" y2="{y}" stroke="{p["card_border"]}" stroke-width="1.2" opacity="0.55"/>'
        f'<circle cx="{cx-58}" cy="{y}" r="2.6" fill="{p["accent"]}"/>'
        f'<circle cx="{cx+58}" cy="{y}" r="2.6" fill="{p["accent"]}"/>'
        f'<g transform="translate({cx},{y})">'
        f'<path d="M-36,0 C-24,-10 -14,-10 -8,0 C-14,10 -24,10 -36,0 Z" fill="{p["blossom_dao"]}" opacity="0.80"/>'
        f'<path d="M36,0 C24,-10 14,-10 8,0 C14,10 24,10 36,0 Z" fill="{p["blossom_dao"]}" opacity="0.80"/>'
        f'<path d="M0,-14 C6,-7 6,7 0,14 C-6,7 -6,-7 0,-14 Z" fill="{p["accent"]}"/>'
        f'<polygon points="0,-6 6,0 0,6 -6,0" fill="{p["red"]}"/>'
        "</g></g>"
    )


USE_3D_GRID = False


def draw_tile_grid(x, y, series, cols, cell, gap, p, bloom_factor=1.0):
    if USE_3D_GRID:
        return draw_tile_grid_3d_archive(x, y, series, cols, cell, gap, p, bloom_factor=bloom_factor)
    style = (
        "<style>"
        ".mai-glow{pointer-events:none;opacity:0;animation-timing-function:ease-in-out;animation-iteration-count:infinite}"
        ".mai-bloom{pointer-events:none;opacity:0;transform-origin:0px 0px;animation-timing-function:ease-in-out;animation-iteration-count:infinite}"
        "@keyframes maiGlowL4{0%,100%{opacity:0}12%{opacity:0.42}26%{opacity:0.28}42%{opacity:0}}"
        "@keyframes maiBloomL4{0%{opacity:0;transform:scale(0) rotate(-14deg)}8%{opacity:1;transform:scale(1.18) rotate(0deg)}24%{opacity:0.96;transform:scale(1.06) rotate(8deg)}38%{opacity:0.78;transform:scale(0.92) rotate(16deg)}48%,100%{opacity:0;transform:scale(0.35) rotate(24deg)}}"
        "@keyframes maiBloomL3{0%{opacity:0;transform:scale(0) rotate(-14deg)}8%{opacity:0.95;transform:scale(1.0) rotate(0deg)}22%{opacity:0.88;transform:scale(0.92) rotate(8deg)}34%{opacity:0.65;transform:scale(0.76) rotate(15deg)}44%,100%{opacity:0;transform:scale(0.3) rotate(22deg)}}"
        "@keyframes maiBloomL2{0%{opacity:0;transform:scale(0) rotate(-12deg)}8%{opacity:0.88;transform:scale(0.82) rotate(0deg)}20%{opacity:0.78;transform:scale(0.74) rotate(7deg)}30%{opacity:0.5;transform:scale(0.58) rotate(14deg)}40%,100%{opacity:0;transform:scale(0.25) rotate(20deg)}}"
        "@keyframes maiBloomL1{0%{opacity:0;transform:scale(0) rotate(-10deg)}8%{opacity:0.76;transform:scale(0.65) rotate(0deg)}18%{opacity:0.64;transform:scale(0.58) rotate(6deg)}26%{opacity:0.38;transform:scale(0.42) rotate(12deg)}34%,100%{opacity:0;transform:scale(0.2) rotate(18deg)}}"
        "</style>"
    )
    max_c = max((v for _, v in series), default=0)
    rows = 7
    out = [style]
    petal_stroke = "#b45309" if p is LIGHT else "#fef08a"
    center_fill = "#dc2626" if p is LIGHT else "#ef4444"
    for idx, (d, cnt) in enumerate(series):
        c = idx // rows
        r = idx % rows
        if c >= cols:
            break
        lv = level_for_count(cnt, max_c)
        tx = x + c * (cell + gap)
        ty = y + r * (cell + gap)
        fill = p["tiles"][lv]
        stroke = "#fef08a" if (lv == 4 and p is DARK) else ("#b45309" if lv == 4 else p["tile_border"])
        sw = "1.1" if lv == 4 else "0.9"
        gp = [
            f'<g><title>{d.isoformat()}: {cnt} đóng góp</title>',
            f'<rect x="{tx}" y="{ty}" width="{cell}" height="{cell}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>',
        ]
        if lv == 4:
            sd = (c * 37 + r * 17) % 23
            gd = (7.0 + (sd % 4) * 0.5) * bloom_factor
            gp.append(
                f'<rect class="mai-glow" x="{tx}" y="{ty}" width="{cell}" height="{cell}" rx="6" fill="{p["blossom_mai"]}" style="animation-name:maiGlowL4;animation-duration:{gd:.2f}s;animation-delay:{-((sd/23.0)*gd):.2f}s"/>'
            )
        if lv > 0:
            sd = (c * 37 + r * 17) % 23
            bd = 7.0 + (sd % 4) * 0.5 if lv == 4 else 8.5 + (sd % 5) * 0.5 if lv == 3 else 10.5 + (sd % 6) * 0.5 if lv == 2 else 12.5 + (sd % 6) * 0.5
            dr = bd * bloom_factor
            cx = tx + cell / 2.0
            cy = ty + cell / 2.0
            pt = "".join(
                f'<ellipse cx="0" cy="-5.2" rx="3.2" ry="4.8" fill="{p["blossom_mai"]}" stroke="{petal_stroke}" stroke-width="0.6" transform="rotate({a})"/>'
                for a in (0, 72, 144, 216, 288)
            )
            gp.append(
                f'<g transform="translate({cx:.1f},{cy:.1f})"><g class="mai-bloom" style="animation-name:maiBloomL{lv};animation-duration:{dr:.2f}s;animation-delay:{-((sd/23.0)*dr):.2f}s">{pt}<circle cx="0" cy="0" r="2.6" fill="{center_fill}"/><circle cx="0" cy="0" r="1.1" fill="#fef9c3"/></g></g>'
            )
        gp.append("</g>")
        out.append("".join(gp))
    return "".join(out)


def draw_tile_grid_3d_archive(x, y, series, cols, cell, gap, p, bloom_factor=1.0):
    style = (
        "<style>"
        ".mai-glow{pointer-events:none;opacity:0;animation-timing-function:ease-in-out;animation-iteration-count:infinite}"
        ".mai-bloom{pointer-events:none;opacity:0;transform-origin:0px 0px;animation-timing-function:ease-in-out;animation-iteration-count:infinite}"
        "@keyframes maiGlowL4{0%,100%{opacity:0}12%{opacity:0.42}26%{opacity:0.28}42%{opacity:0}}"
        "@keyframes maiBloomL4{0%{opacity:0;transform:scale(0) rotate(-14deg)}8%{opacity:1;transform:scale(1.18) rotate(0deg)}24%{opacity:0.96;transform:scale(1.06) rotate(8deg)}38%{opacity:0.78;transform:scale(0.92) rotate(16deg)}48%,100%{opacity:0;transform:scale(0.35) rotate(24deg)}}"
        "@keyframes maiBloomL3{0%{opacity:0;transform:scale(0) rotate(-14deg)}8%{opacity:0.95;transform:scale(1.0) rotate(0deg)}22%{opacity:0.88;transform:scale(0.92) rotate(8deg)}34%{opacity:0.65;transform:scale(0.76) rotate(15deg)}44%,100%{opacity:0;transform:scale(0.3) rotate(22deg)}}"
        "@keyframes maiBloomL2{0%{opacity:0;transform:scale(0) rotate(-12deg)}8%{opacity:0.88;transform:scale(0.82) rotate(0deg)}20%{opacity:0.78;transform:scale(0.74) rotate(7deg)}30%{opacity:0.5;transform:scale(0.58) rotate(14deg)}40%,100%{opacity:0;transform:scale(0.25) rotate(20deg)}}"
        "@keyframes maiBloomL1{0%{opacity:0;transform:scale(0) rotate(-10deg)}8%{opacity:0.76;transform:scale(0.65) rotate(0deg)}18%{opacity:0.64;transform:scale(0.58) rotate(6deg)}26%{opacity:0.38;transform:scale(0.42) rotate(12deg)}34%,100%{opacity:0;transform:scale(0.2) rotate(18deg)}}"
        "</style>"
    )
    max_c = max((v for _, v in series), default=0)
    rows = 7
    grid = {(idx // rows, idx % rows): (d, cnt) for idx, (d, cnt) in enumerate(series) if idx // rows < cols}
    is_desktop = gap >= 7
    step_x, step_y = 21.5, 10.2
    rx, ry = 19.0, 9.5
    origin_x = x + (160.0 if is_desktop else 147.25)
    origin_y = y + (56.0 if is_desktop else 54.0)
    base_h = [4.0, 11.0, 20.0, 32.0, 45.0]
    pal = [("#ebe0c9","#ddd0b5","#cbbba0","#c9b492"),("#f2c29b","#dca077","#bc7d56","#fae0c8"),("#e57b5c","#c2563d","#963c29","#f9b89c"),("#c82828","#9c1919","#6e1111","#f5c156"),("#eab308","#c28408","#8a5508","#fef08a")] if p is LIGHT else [("#2c211b","#211813","#17100c","#4b382c"),("#7a2222","#561717","#3b0f0f","#b4644e"),("#b42c24","#851c1c","#591111","#e08a58"),("#e05824","#b33414","#7a1e0b","#f6c453"),("#facc15","#ca8a04","#854d0e","#fef08a")]
    out = [style]
    petal_stroke = "#b45309" if p is LIGHT else "#fef08a"
    center_fill = "#dc2626" if p is LIGHT else "#ef4444"
    for c in range(cols):
        for r in range(rows):
            if (c, r) not in grid:
                continue
            d, cnt = grid[(c, r)]
            lv = level_for_count(cnt, max_c)
            h = base_h[lv] + (0.0 if lv == 0 or max_c <= 0 else (cnt / max_c) * 4.0)
            ix = origin_x + (c - r) * step_x
            iy = origin_y + (c + r) * step_y
            ty = iy - h
            top_c, left_c, right_c, rim_c = pal[lv]
            lp = f"{ix-rx:.1f},{ty:.1f} {ix:.1f},{ty+ry:.1f} {ix:.1f},{iy+ry:.1f} {ix-rx:.1f},{iy:.1f}"
            rp = f"{ix:.1f},{ty+ry:.1f} {ix+rx:.1f},{ty:.1f} {ix+rx:.1f},{iy:.1f} {ix:.1f},{iy+ry:.1f}"
            tp = f"{ix:.1f},{ty-ry:.1f} {ix+rx:.1f},{ty:.1f} {ix:.1f},{ty+ry:.1f} {ix-rx:.1f},{ty:.1f}"
            sw = "0.9" if lv > 0 else "0.6"
            gp = [f'<g><title>{d.isoformat()}: {cnt} đóng góp</title>', f'<polygon points="{lp}" fill="{left_c}" stroke="{left_c}" stroke-width="0.3"/>', f'<polygon points="{rp}" fill="{right_c}" stroke="{right_c}" stroke-width="0.3"/>', f'<polygon points="{tp}" fill="{top_c}" stroke="{rim_c}" stroke-width="{sw}"/>']
            if lv == 4:
                sd = (c * 37 + r * 17) % 23
                gd = (7.0 + (sd % 4) * 0.5) * bloom_factor
                gp.append(f'<polygon class="mai-glow" points="{tp}" fill="{p["blossom_mai"]}" style="animation-name:maiGlowL4;animation-duration:{gd:.2f}s;animation-delay:{-((sd/23.0)*gd):.2f}s"/>')
            if lv > 0:
                sd = (c * 37 + r * 17) % 23
                bd = 7.0+(sd%4)*0.5 if lv==4 else 8.5+(sd%5)*0.5 if lv==3 else 10.5+(sd%6)*0.5 if lv==2 else 12.5+(sd%6)*0.5
                dr = bd * bloom_factor
                pt = "".join(f'<ellipse cx="0" cy="-5.2" rx="3.2" ry="4.8" fill="{p["blossom_mai"]}" stroke="{petal_stroke}" stroke-width="0.6" transform="rotate({a})"/>' for a in (0,72,144,216,288))
                gp.append(f'<g transform="translate({ix:.1f},{ty:.1f}) scale(0.95,0.74)"><g class="mai-bloom" style="animation-name:maiBloomL{lv};animation-duration:{dr:.2f}s;animation-delay:{-((sd/23.0)*dr):.2f}s">{pt}<circle cx="0" cy="0" r="2.6" fill="{center_fill}"/><circle cx="0" cy="0" r="1.1" fill="#fef9c3"/></g></g>')
            gp.append("</g>")
            out.append("".join(gp))
    return "".join(out)


def svg_defs(p, prefix):
    goat_c0 = "#fef08a" if p is DARK else "#dc2626"
    goat_c1 = "#f5c84c" if p is DARK else "#991b1b"
    goat_c2 = "#d97706" if p is DARK else "#7f1d1d"
    shine_core = "#fffbeb" if p is DARK else "#fde047"
    return f'''  <defs>
    <linearGradient id="{prefix}_bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{p["bg0"]}"/>
      <stop offset="100%" stop-color="{p["bg1"]}"/>
    </linearGradient>
    <linearGradient id="{prefix}_card" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{p["card0"]}"/>
      <stop offset="100%" stop-color="{p["card1"]}"/>
    </linearGradient>
    <linearGradient id="{prefix}_paper" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{p["paper0"]}"/>
      <stop offset="100%" stop-color="{p["paper1"]}"/>
    </linearGradient>
    <linearGradient id="{prefix}_hdr" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{p["header0"]}"/>
      <stop offset="100%" stop-color="{p["header1"]}"/>
    </linearGradient>
    <linearGradient id="{prefix}_goatGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{goat_c0}"/>
      <stop offset="50%" stop-color="{goat_c1}"/>
      <stop offset="100%" stop-color="{goat_c2}"/>
    </linearGradient>
    <linearGradient id="{prefix}_shine_overlay" x1="0" y1="0" x2="1" y2="0.4">
      <stop offset="0%" stop-color="{shine_core}" stop-opacity="0"/>
      <stop offset="40%" stop-color="{shine_core}" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.88"/>
      <stop offset="60%" stop-color="{shine_core}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{shine_core}" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1.3 0; 1.4 0; 1.4 0" keyTimes="0; 0.34; 1" dur="5.5s" repeatCount="indefinite"/>
    </linearGradient>
    <filter id="{prefix}_shadow" x="-10%" y="-10%" width="120%" height="125%">
      <feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="{p["shadow"]}"/>
    </filter>
  </defs>'''


def build_milestones(today):
    for d, _ in TET_2027_MILESTONES:
        if d == today:
            return d
    return None


def render_profile(p, today, days_left, tet_date, tet_name, series, total_recent, streak, year_total, is_night=False, lantern_count=0, lantern_last=""):
    W, H = 1000, 836
    lunar_day, lunar_str = lunar_label(today)
    solar_term = get_solar_term_vn(today.day, today.month, today.year)
    wd = WEEKDAYS_VI[today.weekday()]
    date_str = today.strftime("%d/%m/%Y")
    tet_date_str = tet_date.strftime("%d/%m/%Y")
    tmode = get_tet_mode(today, days_left, tet_name)

    parts = tet_name.split()
    seal1 = parts[0].upper() if len(parts) >= 1 else "ĐINH"
    seal2 = parts[1].upper() if len(parts) >= 2 else "MÙI"

    active_milestone = build_milestones(today)
    upcoming_rows = []
    for i, (d, name) in enumerate(TET_2027_MILESTONES):
        is_active = (d == active_milestone)
        is_past = (today > d)
        is_mung1 = (d == datetime.date(2027, 2, 6))
        row_op = ""
        if is_active:
            color = p["accent_bright"]
            date_color = p["accent_bright"]
            weight = "700"
            bullet = "◆ "
        elif is_past:
            color = p["ink_muted"]
            date_color = p["ink_muted"]
            weight = "400"
            bullet = "✓ "
            row_op = ' opacity="0.58"'
        elif is_mung1:
            color = p["accent"]
            date_color = p["accent"]
            weight = "700"
            bullet = "★ "
        else:
            color = p["ink"]
            date_color = p["ink_muted"]
            weight = "500"
            bullet = "· "
        y_pos = 188 + i * 32
        row_bg = (
            f'<rect x="-8" y="{y_pos-19}" width="330" height="26" rx="6" fill="{p["red"]}" opacity="0.20"/>'
            if is_active
            else ""
        )
        upcoming_rows.append(
            row_bg
            + f'<text x="0" y="{y_pos}" font-family="{FONT_SANS}" font-size="15.5" font-weight="{weight}" fill="{color}"{row_op}>{bullet}{esc(name)}</text>'
            + f'<text x="314" y="{y_pos}" text-anchor="end" font-family="{FONT_SANS}" font-size="14.5" font-weight="{weight}" fill="{date_color}"{row_op}>{d.strftime("%d/%m/%Y")}</text>'
        )

    num_days = 84
    recent = series[-num_days:]
    legend_x = 58
    legend_y = 786
    lantern_label = f"🏮 {lantern_count} đèn hoa đăng · Gần nhất: @{lantern_last}" if lantern_count > 0 else "🏮 0 đèn hoa đăng · Thắp đèn bên dưới"
    legend_items = []
    for i, color in enumerate(p["tiles"]):
        stroke = f' stroke="{p["tile_border"]}" stroke-width="1"' if i == 0 else ""
        legend_items.append(
            f'<rect x="{legend_x + 38 + i*26}" y="{legend_y - 14}" width="18" height="18" rx="4" fill="{color}"{stroke}/>'
        )

    c_num = tmode["countdown_num"]
    c_font = tmode["countdown_font"]
    c_size = tmode["countdown_size"]
    c_y = 258 if tmode["mode"] == "countdown" else 238
    c_sub_size = 13.0 if tmode["mode"] != "countdown" else 16.0

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Xuân {esc(tet_name)} - Lịch Bloc Tết &amp; Nhịp Xuân GitHub của {esc(USER)}">
{svg_defs(p, "pf")}
  {draw_global_fx_styles(is_night=is_night)}
  <rect x="0" y="0" width="{W}" height="{H}" rx="24" fill="url(#pf_bg)"/>

  <rect x="16" y="16" width="{W-32}" height="{H-32}" rx="18" fill="none" stroke="{p["frame"]}" stroke-width="2" opacity="0.72"/>
  <rect x="26" y="26" width="{W-52}" height="{H-52}" rx="12" fill="none" stroke="{p["frame_soft"]}" stroke-width="1.2"/>
  {draw_ornate_corners(W, H, p, scale=1.0)}

  {draw_dong_son_bg(500, 440, 390, p)}
  {draw_dong_son_bg(240, 220, 190, p)}
  {draw_dong_son_bg(820, 620, 210, p)}
  {draw_cloud(460, 42, 1.15, p)}
  {draw_cloud(84, 418, 1.0, p)}
  {draw_cloud(838, 418, 1.0, p)}
  {draw_cloud(710, 720, 1.1, p)}

  {draw_fireworks(p, double_mode=tmode["double_fireworks"], mobile=False)}

  {draw_branch(p, x=778, y=-6, scale=0.72, flip=False)}
  {draw_branch(p, x=204, y=-10, scale=0.45, flip=True)}
  {draw_blossom(32, 804, 8.2, p["blossom_mai"], p["blossom_center"], rot=14)}
  {draw_blossom(52, 816, 5.8, p["blossom_dao"], p["blossom_center"], rot=42)}
  {draw_blossom(968, 804, 8.2, p["blossom_dao"], p["blossom_center"], rot=-18)}
  {draw_blossom(948, 816, 5.8, p["blossom_mai"], p["blossom_center"], rot=-35)}

  {draw_lanterns(p, is_night=is_night)}
  {draw_falling_petals(p, mobile=False)}

  <!-- UPPER SECTION -->
  <g class="reveal-1" transform="translate(58, 56)" filter="url(#pf_shadow)">
    <rect x="0" y="0" width="400" height="348" rx="18" fill="url(#pf_paper)" stroke="{p["card_border"]}" stroke-width="2"/>
    <path d="M0,18 A18,18 0 0,1 18,0 L382,0 A18,18 0 0,1 400,18 L400,116 L0,116 Z" fill="url(#pf_hdr)"/>
    <rect x="84" y="-10" width="16" height="28" rx="8" fill="{p["accent"]}"/>
    <rect x="300" y="-10" width="16" height="28" rx="8" fill="{p["accent"]}"/>
    <text x="200" y="29" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#fef3c7">LỊCH BLOC TẾT VIỆT NAM</text>
    <text x="200" y="59" text-anchor="middle" font-family="{FONT_SANS}" font-size="21.5" font-weight="700" fill="#fde047">{esc(wd)} · {esc(date_str)}</text>
    {draw_moon_phase(112, 82, 6.2, lunar_day)}
    <text x="208" y="86.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="#fef3c7">{esc(lunar_str)}</text>
    <text x="200" y="106" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#fde047" opacity="0.95">Tiết {esc(solar_term)}</text>

    <text x="200" y="138" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["ink_muted"]}">{esc(tmode["bloc_label"])}</text>
    <text x="200" y="{c_y}" text-anchor="middle" font-family="{c_font}" font-size="{c_size}" font-weight="700" fill="{p["accent_bright"]}">{esc(c_num)}</text>
    <text x="200" y="{c_y}" text-anchor="middle" font-family="{c_font}" font-size="{c_size}" font-weight="700" fill="url(#pf_shine_overlay)" opacity="0.65">{esc(c_num)}</text>
    <text x="200" y="310" text-anchor="middle" font-family="{FONT_SANS}" font-size="{c_sub_size}" font-weight="700" fill="{p["ink"]}">{esc(tmode["countdown_sub"])}</text>
  </g>

  <g class="reveal-2" transform="translate(494, 68)">
    <text x="0" y="20" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="{p["accent"]}">SƠN MÀI VIỆT NAM · ĐẾM NGƯỢC TẾT</text>
    <text x="0" y="68" font-family="{FONT_SANS}" font-size="38" font-weight="700" fill="{p["ink"]}">{esc(tet_name)}</text>
    <text x="0" y="102" font-family="{FONT_SANS}" font-size="19" font-weight="600" fill="{p["accent"]}">Mùng 1 Tết: {esc(tet_date_str)} (Dương lịch)</text>

    <line x1="0" y1="124" x2="314" y2="124" stroke="{p["card_border"]}" stroke-width="1.2" opacity="0.48"/>
    <text x="0" y="154" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["ink_muted"]}">CÁC MỐC TẾT ĐINH MÙI 2027</text>
    {"".join(upcoming_rows)}
  </g>

  <g class="reveal-2">
    {draw_goat_mascot(802, 84, 0.72, p, prefix="pf")}
    {draw_seal(856, 294, seal1, seal2, p, size=68, prefix="pf")}
  </g>

  {draw_sparkles(p, mobile=False)}
  {draw_lotus_divider(440, p)}

  <!-- LOWER SECTION -->
  <g class="reveal-3">
    <text x="58" y="494" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" fill="{p["accent"]}">NHỊP XUÂN  ·  ĐÓNG GÓP GITHUB ({num_days} NGÀY GẦN NHẤT)</text>
    <g transform="translate(58, 518)">
      {draw_tile_grid(0, 0, recent, cols=12, cell=28, gap=7, p=p, bloom_factor=tmode["bloom_factor"])}
    </g>

    <g transform="translate(504, 518)" filter="url(#pf_shadow)">
      <rect x="0" y="0" width="438" height="112" rx="16" fill="url(#pf_card)" stroke="{p["card_border"]}" stroke-width="1.5"/>
      <text x="26" y="35" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["ink_muted"]}">TỔNG ĐÓNG GÓP ({num_days} NGÀY GẦN NHẤT)</text>
      {draw_count_up(26, 88, total_recent, FONT_SERIF, 52, p["accent_bright"], delay_start=0.35)}
      <text x="412" y="80" text-anchor="end" font-family="{FONT_SANS}" font-size="16" font-weight="600" fill="{p["ink_muted"]}">lượt đóng góp</text>

      <rect x="0" y="128" width="211" height="110" rx="16" fill="url(#pf_card)" stroke="{p["card_border"]}" stroke-width="1.5"/>
      <text x="24" y="162" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["ink_muted"]}">CHUỖI NGÀY</text>
      {draw_count_up(24, 212, streak, FONT_SERIF, 42, p["ink"], delay_start=0.45, use_comma=False, suffix_tspan=f' <tspan font-family="{FONT_SANS}" font-size="18" fill="{p["accent"]}">ngày</tspan>')}

      <rect x="227" y="128" width="211" height="110" rx="16" fill="url(#pf_card)" stroke="{p["card_border"]}" stroke-width="1.5"/>
      <text x="251" y="162" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["ink_muted"]}">NĂM {today.year}</text>
      {draw_count_up(251, 212, year_total, FONT_SERIF, 42, p["accent_bright"], delay_start=0.55)}
    </g>
  </g>

  <g class="reveal-4">
    <text x="{legend_x}" y="{legend_y}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{p["ink_muted"]}">{esc(lantern_label)}</text>
    

    <text x="942" y="{legend_y}" text-anchor="end" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="{p["ink_muted"]}" opacity="0.88">@{esc(USER)} · CHÚC MỪNG NĂM MỚI</text>
  </g>
  {draw_night_hoa_dang(W, H, p, is_night=is_night, is_mobile=False)}
</svg>'''


def render_phone(p, today, days_left, tet_date, tet_name, series, total_recent, streak, year_total):
    W, H = 540, 1120
    wd = WEEKDAYS_VI[today.weekday()]
    date_str = today.strftime("%d/%m/%Y")
    tet_date_str = tet_date.strftime("%d/%m/%Y")
    tmode = get_tet_mode(today, days_left, tet_name)

    parts = tet_name.split()
    seal1 = parts[0].upper() if len(parts) >= 1 else "ĐINH"
    seal2 = parts[1].upper() if len(parts) >= 2 else "MÙI"

    active_milestone = build_milestones(today)
    upcoming_rows = []
    for i, (d, name) in enumerate(TET_2027_MILESTONES):
        is_active = (d == active_milestone)
        is_past = (today > d)
        is_mung1 = (d == datetime.date(2027, 2, 6))
        row_op = ""
        if is_active:
            color = p["accent_bright"]
            date_color = p["accent_bright"]
            weight = "700"
            bullet = "◆ "
        elif is_past:
            color = p["ink_muted"]
            date_color = p["ink_muted"]
            weight = "400"
            bullet = "✓ "
            row_op = ' opacity="0.58"'
        elif is_mung1:
            color = p["accent"]
            date_color = p["accent"]
            weight = "700"
            bullet = "★ "
        else:
            color = p["ink"]
            date_color = p["ink_muted"]
            weight = "500"
            bullet = "· "
        y_pos = 34 + i * 31
        row_bg = (
            f'<rect x="-10" y="{y_pos-19}" width="472" height="26" rx="6" fill="{p["red"]}" opacity="0.20"/>'
            if is_active
            else ""
        )
        upcoming_rows.append(
            row_bg
            + f'<text x="0" y="{y_pos}" font-family="{FONT_SANS}" font-size="16" font-weight="{weight}" fill="{color}"{row_op}>{bullet}{esc(name)}</text>'
            + f'<text x="452" y="{y_pos}" text-anchor="end" font-family="{FONT_SANS}" font-size="15" font-weight="{weight}" fill="{date_color}"{row_op}>{d.strftime("%d/%m/%Y")}</text>'
        )

    num_days = 84
    recent = series[-num_days:]
    legend_x = 44
    legend_y = 1020
    legend_items = []
    for i, color in enumerate(p["tiles"]):
        stroke = f' stroke="{p["tile_border"]}" stroke-width="1"' if i == 0 else ""
        legend_items.append(
            f'<rect x="{legend_x + 36 + i*25}" y="{legend_y - 13}" width="17" height="17" rx="4" fill="{color}"{stroke}/>'
        )

    c_num = tmode["countdown_num"]
    c_font = tmode["countdown_font"]
    c_size = 112 if tmode["mode"] == "countdown" else 56
    c_y = 210 if tmode["mode"] == "countdown" else 192
    c_sub_size = 12.2 if tmode["mode"] != "countdown" else 15.0

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Xuân {esc(tet_name)} (Mobile) - {esc(USER)}">
{svg_defs(p, "ph")}
  {draw_global_fx_styles()}
  <rect x="0" y="0" width="{W}" height="{H}" rx="22" fill="url(#ph_bg)"/>

  <rect x="12" y="12" width="{W-24}" height="{H-24}" rx="16" fill="none" stroke="{p["frame"]}" stroke-width="2" opacity="0.72"/>
  <rect x="20" y="20" width="{W-40}" height="{H-40}" rx="11" fill="none" stroke="{p["frame_soft"]}" stroke-width="1.2"/>
  {draw_ornate_corners(W, H, p, scale=0.72)}

  {draw_dong_son_bg(270, 320, 220, p)}
  {draw_dong_son_bg(270, 780, 240, p)}
  {draw_fireworks(p, double_mode=tmode["double_fireworks"], mobile=True)}
  {draw_branch(p, x=356, y=-10, scale=0.56, flip=False)}
  {draw_branch(p, x=182, y=-10, scale=0.40, flip=True)}
  {draw_lanterns(p, left_x=38, right_x=502, cy=22, sc=0.72, is_night=is_night)}
  {draw_falling_petals(p, mobile=True)}

  <!-- Top title & Goat + Seal -->
  <g class="reveal-1" transform="translate(36, 44)">
    <text x="234" y="22" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["accent"]}">SƠN MÀI VIỆT NAM · ĐẾM NGƯỢC TẾT</text>
    <text x="234" y="64" text-anchor="middle" font-family="{FONT_SANS}" font-size="34" font-weight="700" fill="{p["ink"]}">{esc(tet_name)}</text>
    <text x="234" y="92" text-anchor="middle" font-family="{FONT_SANS}" font-size="16" font-weight="600" fill="{p["accent"]}">Mùng 1 Tết: {esc(tet_date_str)}</text>
  </g>

  <g class="reveal-2">
    {draw_goat_mascot(182, 138, 0.62, p, prefix="ph")}
    {draw_seal(366, 212, seal1, seal2, p, size=62, prefix="ph")}
  </g>
  {draw_sparkles(p, mobile=True)}

  <!-- Centered Lịch Bloc -->
  <g class="reveal-1" transform="translate(70, 314)" filter="url(#ph_shadow)">
    <rect x="0" y="0" width="400" height="270" rx="18" fill="url(#ph_paper)" stroke="{p["card_border"]}" stroke-width="2"/>
    <path d="M0,18 A18,18 0 0,1 18,0 L382,0 A18,18 0 0,1 400,18 L400,76 L0,76 Z" fill="url(#ph_hdr)"/>
    <rect x="84" y="-9" width="16" height="24" rx="7" fill="{p["accent"]}"/>
    <rect x="300" y="-9" width="16" height="24" rx="7" fill="{p["accent"]}"/>
    <text x="200" y="30" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#fef3c7">LỊCH BLOC TẾT VIỆT NAM</text>
    <text x="200" y="59" text-anchor="middle" font-family="{FONT_SANS}" font-size="20" font-weight="700" fill="#fde047">{esc(wd)} · {esc(date_str)}</text>

    <text x="200" y="108" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["ink_muted"]}">{esc(tmode["bloc_label"])}</text>
    <text x="200" y="{c_y}" text-anchor="middle" font-family="{c_font}" font-size="{c_size}" font-weight="700" fill="{p["accent_bright"]}">{esc(c_num)}</text>
    <text x="200" y="{c_y}" text-anchor="middle" font-family="{c_font}" font-size="{c_size}" font-weight="700" fill="url(#ph_shine_overlay)" opacity="0.65">{esc(c_num)}</text>
    <text x="200" y="246" text-anchor="middle" font-family="{FONT_SANS}" font-size="{c_sub_size}" font-weight="700" fill="{p["ink"]}">{esc(tmode["countdown_sub"])}</text>
  </g>

  <!-- 5 Milestones -->
  <g class="reveal-2" transform="translate(44, 608)">
    <text x="0" y="10" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["ink_muted"]}">CÁC MỐC TẾT ĐINH MÙI 2027</text>
    {"".join(upcoming_rows)}
  </g>

  {draw_lotus_divider(790, p, cx=270, x_left=40, x_right=500)}

  <!-- Nhịp Xuân -->
  <g class="reveal-3">
    <text x="270" y="822" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="{p["accent"]}">NHỊP XUÂN · {num_days} NGÀY GẦN NHẤT</text>
    <g transform="translate(69, 838)">
      {draw_tile_grid(0, 0, recent, cols=12, cell=28, gap=6, p=p, bloom_factor=tmode["bloom_factor"])}
    </g>
  </g>

  <!-- Wait: place compact tile grid nicely and 3 stat cards below -->
  <g class="reveal-3" transform="translate(36, 1072)"></g>
  <rect x="0" y="832" width="0" height="0"/>
</svg>'''


def render_phone_v2(p, today, days_left, tet_date, tet_name, series, total_recent, streak, year_total, is_night=False, lantern_count=0, lantern_last=""):
    W, H = 540, 1120
    lunar_day, lunar_str = lunar_label(today)
    solar_term = get_solar_term_vn(today.day, today.month, today.year)
    wd = WEEKDAYS_VI[today.weekday()]
    date_str = today.strftime("%d/%m/%Y")
    tet_date_str = tet_date.strftime("%d/%m/%Y")
    tmode = get_tet_mode(today, days_left, tet_name)

    parts = tet_name.split()
    seal1 = parts[0].upper() if len(parts) >= 1 else "ĐINH"
    seal2 = parts[1].upper() if len(parts) >= 2 else "MÙI"

    active_milestone = build_milestones(today)
    upcoming_rows = []
    for i, (d, name) in enumerate(TET_2027_MILESTONES):
        is_active = (d == active_milestone)
        is_past = (today > d)
        is_mung1 = (d == datetime.date(2027, 2, 6))
        row_op = ""
        if is_active:
            color = p["accent_bright"]
            date_color = p["accent_bright"]
            weight = "700"
            bullet = "◆ "
        elif is_past:
            color = p["ink_muted"]
            date_color = p["ink_muted"]
            weight = "400"
            bullet = "✓ "
            row_op = ' opacity="0.58"'
        elif is_mung1:
            color = p["accent"]
            date_color = p["accent"]
            weight = "700"
            bullet = "★ "
        else:
            color = p["ink"]
            date_color = p["ink_muted"]
            weight = "500"
            bullet = "· "
        y_pos = 30 + i * 26
        row_bg = (
            f'<rect x="-8" y="{y_pos-17}" width="468" height="23" rx="5" fill="{p["red"]}" opacity="0.20"/>'
            if is_active
            else ""
        )
        upcoming_rows.append(
            row_bg
            + f'<text x="0" y="{y_pos}" font-family="{FONT_SANS}" font-size="14.5" font-weight="{weight}" fill="{color}"{row_op}>{bullet}{esc(name)}</text>'
            + f'<text x="452" y="{y_pos}" text-anchor="end" font-family="{FONT_SANS}" font-size="14" font-weight="{weight}" fill="{date_color}"{row_op}>{d.strftime("%d/%m/%Y")}</text>'
        )

    num_days = 84
    recent = series[-num_days:]
    legend_x = 44
    legend_y = 1042
    lantern_label = f"🏮 {lantern_count} đèn hoa đăng · Gần nhất: @{lantern_last}" if lantern_count > 0 else "🏮 0 đèn hoa đăng · Thắp đèn bên dưới"
    legend_items = []
    for i, color in enumerate(p["tiles"]):
        stroke = f' stroke="{p["tile_border"]}" stroke-width="1"' if i == 0 else ""
        legend_items.append(
            f'<rect x="{legend_x + 34 + i*23}" y="{legend_y - 12}" width="16" height="16" rx="4" fill="{color}"{stroke}/>'
        )

    c_num = tmode["countdown_num"]
    c_font = tmode["countdown_font"]
    c_size = 98 if tmode["mode"] == "countdown" else 50
    c_y = 196 if tmode["mode"] == "countdown" else 178
    c_sub_size = 11.4 if tmode["mode"] != "countdown" else 13.8

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Xuân {esc(tet_name)} (Mobile) - {esc(USER)}">
{svg_defs(p, "ph")}
  {draw_global_fx_styles(is_night=is_night)}
  <rect x="0" y="0" width="{W}" height="{H}" rx="22" fill="url(#ph_bg)"/>

  <rect x="12" y="12" width="{W-24}" height="{H-24}" rx="16" fill="none" stroke="{p["frame"]}" stroke-width="2" opacity="0.72"/>
  <rect x="20" y="20" width="{W-40}" height="{H-40}" rx="11" fill="none" stroke="{p["frame_soft"]}" stroke-width="1.2"/>
  {draw_ornate_corners(W, H, p, scale=0.72)}

  {draw_dong_son_bg(270, 300, 210, p)}
  {draw_dong_son_bg(270, 820, 230, p)}
  {draw_fireworks(p, double_mode=tmode["double_fireworks"], mobile=True)}
  {draw_branch(p, x=356, y=-10, scale=0.56, flip=False)}
  {draw_branch(p, x=182, y=-10, scale=0.40, flip=True)}
  {draw_lanterns(p, left_x=38, right_x=502, cy=22, sc=0.72, is_night=is_night)}
  {draw_falling_petals(p, mobile=True)}

  <!-- Header -->
  <g class="reveal-1" transform="translate(36, 40)">
    <text x="234" y="20" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{p["accent"]}">SƠN MÀI VIỆT NAM · ĐẾM NGƯỢC TẾT</text>
    <text x="234" y="58" text-anchor="middle" font-family="{FONT_SANS}" font-size="33" font-weight="700" fill="{p["ink"]}">{esc(tet_name)}</text>
    <text x="234" y="84" text-anchor="middle" font-family="{FONT_SANS}" font-size="15.5" font-weight="600" fill="{p["accent"]}">Mùng 1 Tết: {esc(tet_date_str)}</text>
  </g>

  <!-- Goat + Seal -->
  <g class="reveal-2">
    {draw_goat_mascot(182, 128, 0.56, p, prefix="ph")}
    {draw_seal(366, 190, seal1, seal2, p, size=58, prefix="ph")}
  </g>
  {draw_sparkles(p, mobile=True)}

  <!-- Lịch Bloc -->
  <g class="reveal-1" transform="translate(70, 286)" filter="url(#ph_shadow)">
    <rect x="0" y="0" width="400" height="246" rx="16" fill="url(#ph_paper)" stroke="{p["card_border"]}" stroke-width="2"/>
    <path d="M0,16 A16,16 0 0,1 16,0 L384,0 A16,16 0 0,1 400,16 L400,96 L0,96 Z" fill="url(#ph_hdr)"/>
    <rect x="84" y="-8" width="14" height="22" rx="7" fill="{p["accent"]}"/>
    <rect x="302" y="-8" width="14" height="22" rx="7" fill="{p["accent"]}"/>
    <text x="200" y="23" text-anchor="middle" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#fef3c7">LỊCH BLOC TẾT VIỆT NAM</text>
    <text x="200" y="47" text-anchor="middle" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#fde047">{esc(wd)} · {esc(date_str)}</text>
    {draw_moon_phase(118, 66, 5.4, lunar_day)}
    <text x="208" y="70" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="#fef3c7">{esc(lunar_str)}</text>
    <text x="200" y="88" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.0" font-weight="600" fill="#fde047" opacity="0.95">Tiết {esc(solar_term)}</text>

    <text x="200" y="116" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{p["ink_muted"]}">{esc(tmode["bloc_label"])}</text>
    <text x="200" y="{c_y}" text-anchor="middle" font-family="{c_font}" font-size="{c_size}" font-weight="700" fill="{p["accent_bright"]}">{esc(c_num)}</text>
    <text x="200" y="{c_y}" text-anchor="middle" font-family="{c_font}" font-size="{c_size}" font-weight="700" fill="url(#ph_shine_overlay)" opacity="0.65">{esc(c_num)}</text>
    <text x="200" y="228" text-anchor="middle" font-family="{FONT_SANS}" font-size="{c_sub_size}" font-weight="700" fill="{p["ink"]}">{esc(tmode["countdown_sub"])}</text>
  </g>

  <!-- 5 Milestones -->
  <g class="reveal-2" transform="translate(44, 548)">
    <text x="0" y="6" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{p["ink_muted"]}">CÁC MỐC TẾT ĐINH MÙI 2027</text>
    {"".join(upcoming_rows)}
  </g>

  {draw_lotus_divider(702, p, cx=270, x_left=38, x_right=502)}

  <!-- Nhịp Xuân -->
  <g class="reveal-3">
    <text x="270" y="732" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="{p["accent"]}">NHỊP XUÂN · ĐÓNG GÓP ({num_days} NGÀY)</text>
    <g transform="translate(69, 746)">
      {draw_tile_grid(0, 0, recent, cols=12, cell=28, gap=6, p=p, bloom_factor=tmode["bloom_factor"])}
    </g>

    <!-- 3 Stat cards -->
    <g transform="translate(44, 990)">
      <rect x="0" y="-4" width="144" height="72" rx="12" fill="url(#ph_card)" stroke="{p["card_border"]}" stroke-width="1.4"/>
      <text x="72" y="18" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="{p["ink_muted"]}">TỔNG {num_days} NGÀY</text>
      {draw_count_up(72, 54, total_recent, FONT_SERIF, 28, p["accent_bright"], delay_start=0.35)}

      <rect x="154" y="-4" width="144" height="72" rx="12" fill="url(#ph_card)" stroke="{p["card_border"]}" stroke-width="1.4"/>
      <text x="226" y="18" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="{p["ink_muted"]}">CHUỖI NGÀY</text>
      {draw_count_up(226, 54, streak, FONT_SERIF, 28, p["ink"], delay_start=0.45, use_comma=False)}

      <rect x="308" y="-4" width="144" height="72" rx="12" fill="url(#ph_card)" stroke="{p["card_border"]}" stroke-width="1.4"/>
      <text x="380" y="18" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="{p["ink_muted"]}">NĂM {today.year}</text>
      {draw_count_up(380, 54, year_total, FONT_SERIF, 28, p["accent_bright"], delay_start=0.55)}
    </g>
  </g>
  <text x="270" y="1080" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{p["ink_muted"]}">{esc(lantern_label)}</text>
  {draw_night_hoa_dang(W, H, p, is_night=is_night, is_mobile=True)}

</svg>'''

def render_lantern_cta(theme_name, p, lantern_count, lantern_last, is_night):
    is_dark = (theme_name == "dark")
    c = dict(bg0="#1a110e", bg1="#0e0807", ob="#e5b84b", ib="#b4892c", tc="#fde047", sc="#e6cfa3", df="#f5d061", sh="#fde68a", shop="0.20", lb0="#ef4444", lb1="#991b1b", lr="#fbbf24", lc="#d97706", lg="0.42", dot="#fde047") if is_dark else dict(bg0="#fffcf3", bg1="#f3e6cc", ob="#b91c1c", ib="#991b1b", tc="#991b1b", sc="#6b2f24", df="#c82828", sh="#f59e0b", shop="0.16", lb0="#dc2626", lb1="#991b1b", lr="#fde047", lc="#b45309", lg="0.24", dot="#b91c1c")
    sub_text = f"Đã có {lantern_count} đèn hoa đăng · Gần nhất: @{lantern_last} · Tự cập nhật lên tranh sau ~15 giây" if lantern_count > 0 else "Chạm vào tấm thiệp để gửi lời chúc năm mới · Tự cập nhật lên tranh sau ~15 giây"
    main_text = "THẮP THÊM 1 ĐÈN HOA ĐĂNG ĐÓN XUÂN ĐINH MÙI 2027"
    gl_op = "0.55" if (is_night and is_dark) else c["lg"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 108" width="1000" height="108" role="img" aria-label="Thắp thêm 1 đèn hoa đăng đón Xuân Đinh Mùi 2027">\n'
        f'<defs>\n'
        f'<linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{c["bg0"]}"/><stop offset="100%" stop-color="{c["bg1"]}"/></linearGradient>\n'
        f'<linearGradient id="sheen-{theme_name}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{c["sh"]}" stop-opacity="0"/><stop offset="50%" stop-color="{c["sh"]}" stop-opacity="{c["shop"]}"/><stop offset="100%" stop-color="{c["sh"]}" stop-opacity="0"/></linearGradient>\n'
        f'<radialGradient id="lglow-{theme_name}" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="{c["lr"]}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{c["lb0"]}" stop-opacity="0"/></radialGradient>\n'
        f'<linearGradient id="lbody-{theme_name}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{c["lb0"]}"/><stop offset="100%" stop-color="{c["lb1"]}"/></linearGradient>\n'
        f'<clipPath id="clip-{theme_name}"><rect x="18" y="10" width="964" height="88" rx="16"/></clipPath>\n'
        f'<style>\n'
        f'@keyframes cardPulse {{ 0%, 100% {{ transform: scale(0.985); }} 50% {{ transform: scale(1.012); }} }}\n'
        f'@keyframes sheenSweep {{ 0%, 58% {{ transform: translateX(-280px) skewX(-22deg); opacity: 0; }} 64% {{ opacity: 1; }} 92% {{ transform: translateX(1200px) skewX(-22deg); opacity: 1; }} 100% {{ transform: translateX(1200px) skewX(-22deg); opacity: 0; }} }}\n'
        f'@keyframes swayL {{ 0%, 100% {{ transform: rotate(-4deg); }} 50% {{ transform: rotate(4deg); }} }}\n'
        f'@keyframes swayR {{ 0%, 100% {{ transform: rotate(4deg); }} 50% {{ transform: rotate(-4deg); }} }}\n'
        f'@keyframes glowBeat {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1; }} }}\n'
        f'.card-pulse {{ transform-origin: 500px 54px; animation: cardPulse 3.2s ease-in-out infinite; }}\n'
        f'.sheen {{ animation: sheenSweep 4.8s ease-in-out infinite; }}\n'
        f'.sway-l {{ transform-origin: 78px 22px; animation: swayL 3.6s ease-in-out infinite; }}\n'
        f'.sway-r {{ transform-origin: 922px 22px; animation: swayR 3.6s ease-in-out infinite; }}\n'
        f'.glow-b {{ animation: glowBeat 2.4s ease-in-out infinite; }}\n'
        f'@media (prefers-reduced-motion: reduce) {{ .card-pulse, .sheen, .sway-l, .sway-r, .glow-b {{ animation: none !important; }} .card-pulse {{ transform: scale(1); }} .sheen {{ opacity: 0; }} }}\n'
        f'</style>\n'
        f'</defs>\n'
        f'<g class="card-pulse">\n'
        f'<rect x="18" y="10" width="964" height="88" rx="16" fill="url(#bg-{theme_name})" stroke="{c["ob"]}" stroke-width="2.2"/>\n'
        f'<rect x="26" y="18" width="948" height="72" rx="11" fill="none" stroke="{c["ib"]}" stroke-width="1" stroke-opacity="0.88"/>\n'
        f'<g clip-path="url(#clip-{theme_name})"><rect class="sheen" x="-180" y="0" width="180" height="108" fill="url(#sheen-{theme_name})"/></g>\n'
        f'<polygon points="42,54 49,47 56,54 49,61" fill="{c["df"]}"/>\n'
        f'<polygon points="944,54 951,47 958,54 951,61" fill="{c["df"]}"/>\n'
        f'<circle cx="112" cy="54" r="2.6" fill="{c["dot"]}" opacity="0.78"/>\n'
        f'<circle cx="888" cy="54" r="2.6" fill="{c["dot"]}" opacity="0.78"/>\n'
        f'<g class="sway-l">\n'
        f'<circle class="glow-b" cx="78" cy="54" r="26" fill="url(#lglow-{theme_name})"/>\n'
        f'<line x1="78" y1="22" x2="78" y2="35" stroke="{c["lc"]}" stroke-width="1.6"/>\n'
        f'<rect x="71" y="34" width="14" height="4" rx="1.5" fill="{c["lc"]}"/>\n'
        f'<ellipse cx="78" cy="53" rx="13" ry="15" fill="url(#lbody-{theme_name})" stroke="{c["lr"]}" stroke-width="0.9"/>\n'
        f'<ellipse cx="78" cy="53" rx="5.5" ry="14.6" fill="none" stroke="{c["lr"]}" stroke-width="0.7" stroke-opacity="0.65"/>\n'
        f'<rect x="71" y="67" width="14" height="3.8" rx="1.5" fill="{c["lc"]}"/>\n'
        f'<line x1="78" y1="71" x2="78" y2="83" stroke="{c["lr"]}" stroke-width="1.6"/>\n'
        f'<circle cx="78" cy="83.5" r="2" fill="{c["lr"]}"/>\n'
        f'</g>\n'
        f'<g class="sway-r">\n'
        f'<circle class="glow-b" cx="922" cy="54" r="26" fill="url(#lglow-{theme_name})"/>\n'
        f'<line x1="922" y1="22" x2="922" y2="35" stroke="{c["lc"]}" stroke-width="1.6"/>\n'
        f'<rect x="915" y="34" width="14" height="4" rx="1.5" fill="{c["lc"]}"/>\n'
        f'<ellipse cx="922" cy="53" rx="13" ry="15" fill="url(#lbody-{theme_name})" stroke="{c["lr"]}" stroke-width="0.9"/>\n'
        f'<ellipse cx="922" cy="53" rx="5.5" ry="14.6" fill="none" stroke="{c["lr"]}" stroke-width="0.7" stroke-opacity="0.65"/>\n'
        f'<rect x="915" y="67" width="14" height="3.8" rx="1.5" fill="{c["lc"]}"/>\n'
        f'<line x1="922" y1="71" x2="922" y2="83" stroke="{c["lr"]}" stroke-width="1.6"/>\n'
        f'<circle cx="922" cy="83.5" r="2" fill="{c["lr"]}"/>\n'
        f'</g>\n'
        f'<text x="500" y="47" text-anchor="middle" font-family="{FONT_SANS}" font-size="20.5" font-weight="800" letter-spacing="0.6" fill="{c["tc"]}" xml:space="preserve">{esc(main_text)}  &#8594;</text>\n'
        f'<text x="500" y="75" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="500" letter-spacing="0.2" fill="{c["sc"]}">{esc(sub_text)}</text>\n'
        f'</g>\n'
        f'</svg>\n'
    )


def main():
    now_vn = vn_now()
    today = now_vn.date()
    is_vn_night = (now_vn.hour >= 18 or now_vn.hour < 6)
    days_left, tet_date, tet_name = next_tet(today)
    contrib = load_contributions()
    series, total_recent, streak, year_total = compute_stats(contrib, today, num_days=84)
    lantern_count, lantern_last = fetch_lantern_stats(USER, os.environ.get("GITHUB_TOKEN", ""))

    os.makedirs("assets", exist_ok=True)
    outputs = {
        "assets/world-profile-dark.svg": render_profile(
            DARK, today, days_left, tet_date, tet_name, series, total_recent, streak, year_total, is_night=is_vn_night, lantern_count=lantern_count, lantern_last=lantern_last
        ),
        "assets/world-profile-light.svg": render_profile(
            LIGHT, today, days_left, tet_date, tet_name, series, total_recent, streak, year_total, is_night=is_vn_night, lantern_count=lantern_count, lantern_last=lantern_last
        ),
        "assets/world-profile-phone-dark.svg": render_phone_v2(
            DARK, today, days_left, tet_date, tet_name, series, total_recent, streak, year_total, is_night=is_vn_night, lantern_count=lantern_count, lantern_last=lantern_last
        ),
        "assets/world-profile-phone-light.svg": render_phone_v2(
            LIGHT, today, days_left, tet_date, tet_name, series, total_recent, streak, year_total, is_night=is_vn_night, lantern_count=lantern_count, lantern_last=lantern_last
        ),
"assets/world-lantern-cta-dark.svg": render_lantern_cta("dark", DARK, lantern_count, lantern_last, is_vn_night),
"assets/world-lantern-cta-light.svg": render_lantern_cta("light", LIGHT, lantern_count, lantern_last, is_vn_night),
    }
    outputs["assets/world-profile-auto.svg"] = outputs["assets/world-profile-dark.svg"] if is_vn_night else outputs["assets/world-profile-light.svg"]
    outputs["assets/world-profile-phone-auto.svg"] = outputs["assets/world-profile-phone-dark.svg"] if is_vn_night else outputs["assets/world-profile-phone-light.svg"]
    outputs["assets/world-lantern-cta-auto.svg"] = outputs["assets/world-lantern-cta-dark.svg"] if is_vn_night else outputs["assets/world-lantern-cta-light.svg"]
    for path, content in outputs.items():
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        print(f"Wrote {path} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
