#!/usr/bin/env python3
"""Build the live market-terminal SVGs used by the profile README."""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import urllib.error
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path

USERNAME = "ankitkhatrik6"
OUT = Path("assets/market")
QUERY = """query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    name login location followers { totalCount } repositories(privacy:PUBLIC, first:100, orderBy:{field:PUSHED_AT,direction:DESC}) {
      totalCount nodes { name description url stargazerCount forkCount pushedAt primaryLanguage { name color }
        languages(first:10, orderBy:{field:SIZE,direction:DESC}) { edges { size node { name color } } }
      }
    }
    contributionsCollection(from:$from,to:$to) { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
  }
}"""


def token() -> str:
    value = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if value:
        return value
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def fetch() -> dict:
    today = dt.datetime.now(dt.timezone.utc).date()
    start = today - dt.timedelta(days=363)
    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME,
        "from": f"{start.isoformat()}T00:00:00Z", "to": f"{today.isoformat()}T23:59:59Z"}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", payload,
        {"Authorization": f"Bearer {token()}", "Content-Type": "application/json", "User-Agent": "profile-market-terminal"})
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError("GitHub API: " + "; ".join(e["message"] for e in result["errors"]))
    if not result.get("data", {}).get("user"):
        raise RuntimeError(f"GitHub user {USERNAME} was not found")
    return result["data"]["user"]


def esc(value: object) -> str:
    return escape(str(value), quote=True)


def short(value: str, limit: int) -> str:
    value = " ".join((value or "").split())
    return value if len(value) <= limit else value[:limit - 1].rstrip() + "…"


def build(user: dict, dark: bool) -> str:
    bg, panel, line = ("#080d12", "#0d141c", "#1d2935") if dark else ("#f5f8fa", "#ffffff", "#d8e1e8")
    fg, muted = ("#e6edf3", "#81909d") if dark else ("#14212b", "#61717d")
    green, red, cyan, amber = "#38d996", "#ff657a", "#57c8ff", "#f5bd4f"
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = [d for week in calendar["weeks"] for d in week["contributionDays"]]
    days = days[-182:]
    vals = [d["contributionCount"] for d in days]
    maximum = max(vals, default=1) or 1
    repos = user["repositories"]["nodes"]
    languages: Counter[str] = Counter()
    colors: dict[str, str] = {}
    for repo in repos:
        for edge in (repo.get("languages") or {}).get("edges", []):
            name = edge["node"]["name"]
            languages[name] += edge["size"]
            colors[name] = edge["node"].get("color") or cyan
    sectors = languages.most_common(5)
    total_bytes = sum(languages.values()) or 1
    total = calendar["totalContributions"]
    stars = sum(r["stargazerCount"] for r in repos)
    today = dt.datetime.now(dt.timezone.utc).date()
    day_map = {d["date"]: d["contributionCount"] for d in days}
    streak, best, run = 0, 0, 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cursor = today
    while day_map.get(cursor.isoformat(), 0):
        streak += 1
        cursor -= dt.timedelta(days=1)
    if not streak and day_map.get(today.isoformat(), 0) == 0:
        cursor = today - dt.timedelta(days=1)
        while day_map.get(cursor.isoformat(), 0):
            streak += 1
            cursor -= dt.timedelta(days=1)

    W, H = 1120, 760
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(user.get('name') or USERNAME)} GitHub activity stock terminal, {total} contributions this year">
<rect width="1120" height="724" rx="22" fill="{bg}"/><rect x="1" y="1" width="1118" height="722" rx="21" fill="none" stroke="{line}"/>
<style>text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}} .label{{font-size:11px;letter-spacing:1.7px;font-weight:700}} .num{{font-size:22px;font-weight:750}} .small{{font-size:12px}} .ticker{{animation:tape 32s linear infinite}} @keyframes tape{{to{{transform:translateX(var(--travel))}}}} @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x="1" y="1" width="1118" height="58" rx="21" fill="{panel}"/><path d="M1 58H1119" stroke="{line}"/>
<circle cx="28" cy="30" r="5" fill="{green}"/><text x="45" y="35" fill="{fg}" font-size="13" font-weight="700">ANKIT / PERSONAL INDEX</text>
<text x="603" y="35" fill="{muted}" font-size="11">GITHUB · {today.strftime('%d %b %Y').upper()}</text><text x="1083" y="35" text-anchor="end" fill="{green}" font-size="11" font-weight="700">● MARKET OPEN</text>
<text x="34" y="91" fill="{muted}" class="label">$ANKIT</text><text x="34" y="124" fill="{fg}" font-size="25" font-weight="750">{esc(user.get('name') or USERNAME)}</text>
<text x="34" y="148" fill="{muted}" font-size="12">{esc(user.get('location') or 'Open source · building in public')}</text>
<text x="1083" y="98" text-anchor="end" fill="{muted}" class="label">CONTRIBUTIONS · 12M</text><text x="1083" y="131" text-anchor="end" fill="{green}" font-size="27" font-weight="750">{total:,}</text>
<rect x="26" y="169" width="1068" height="349" rx="15" fill="{panel}" stroke="{line}"/>
<text x="48" y="199" fill="{fg}" class="label">PRICE ACTION</text><text x="198" y="199" fill="{muted}" font-size="11">DAILY CONTRIBUTIONS · 26 WEEKS</text>
<text x="1069" y="199" text-anchor="end" fill="{green}" font-size="11">● LIVE FROM CONTRIBUTION CALENDAR</text>
''']
    # Subtle chart grid and daily candlesticks. Each candle encodes activity vs the previous day.
    chart_x, chart_y, chart_w, chart_h = 54, 224, 1012, 211
    for j in range(4):
        y = chart_y + j * chart_h / 3
        out.append(f'<path d="M{chart_x} {y:.1f}H{chart_x+chart_w}" stroke="{line}" stroke-dasharray="3 7"/>')
    count = len(days) or 1
    step = chart_w / count
    candle_w = max(2.1, min(6.0, step * .58))
    previous = vals[0] if vals else 0
    closes = []
    for i, d in enumerate(days):
        v = d["contributionCount"]
        x = chart_x + i * step + step / 2
        # Contribution intensity maps to a compact OHLC candle with a stable floor.
        op = previous / maximum
        cl = v / maximum
        wick_top = chart_y + chart_h - max(op, cl) * (chart_h - 16)
        wick_bottom = chart_y + chart_h - min(op, cl) * (chart_h - 16)
        body_h = max(3, abs(cl - op) * (chart_h - 16))
        body_y = min(wick_top, wick_bottom)
        color = green if v >= previous else red
        out.append(f'<path d="M{x:.1f} {wick_top:.1f}V{wick_bottom:.1f}" stroke="{color}" stroke-width="1.2" opacity=".85"/>')
        out.append(f'<rect x="{x-candle_w/2:.1f}" y="{body_y:.1f}" width="{candle_w:.1f}" height="{body_h:.1f}" rx="1" fill="{color}"/>')
        closes.append((x, chart_y + chart_h - cl * (chart_h - 16)))
        previous = v
    if len(closes) > 1:
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in closes)
        out.append(f'<polyline points="{points}" fill="none" stroke="{cyan}" stroke-width="1.2" opacity=".48"/>')
    # Volume profile under the price chart.
    volume_y, volume_h = 450, 34
    out.append(f'<text x="54" y="{volume_y+49}" fill="{muted}" font-size="10">VOLUME</text>')
    for i, v in enumerate(vals):
        x = chart_x + i * step + step / 2
        bh = max(1.5, (v / maximum) * volume_h)
        color = green if i == 0 or v >= vals[i-1] else red
        out.append(f'<rect x="{x-candle_w/2:.1f}" y="{volume_y+volume_h-bh:.1f}" width="{candle_w:.1f}" height="{bh:.1f}" rx=".7" fill="{color}" opacity=".72"/>')
    for idx, label in ((0, "26W AGO"), (count // 2, "13W AGO"), (count - 1, "NOW")):
        x = chart_x + idx * step
        out.append(f'<text x="{x:.1f}" y="{volume_y+49}" fill="{muted}" font-size="10">{label}</text>')
    # KPI strip.
    kpis = [("UP DAYS IN A ROW", f"{streak} days", green), ("BEST RUN", f"{best} days", cyan),
            ("PUBLIC HOLDINGS", f"{user['repositories']['totalCount']}", fg), ("COMMUNITY", f"{user['followers']['totalCount']} followers", amber), ("PORTFOLIO STARS", f"★ {stars}", amber)]
    for i, (label, value, accent) in enumerate(kpis):
        x = 34 + i * 211
        out.append(f'<text x="{x}" y="{557}" fill="{muted}" class="label" font-size="9">{esc(label)}</text><text x="{x}" y="{586}" fill="{accent}" class="num">{esc(value)}</text>')
        if i < 4:
            out.append(f'<path d="M{x+187} 543V598" stroke="{line}"/>')
    # Project ticker, duplicated once so the loop stays continuous.
    out.append(f'<path d="M26 614H1094" stroke="{line}"/><text x="34" y="638" fill="{muted}" class="label">HOLDINGS TAPE</text>')
    clip_id = "ticker-clip-dark" if dark else "ticker-clip-light"
    out.append(f'<defs><clipPath id="{clip_id}"><rect x="34" y="646" width="1052" height="23" rx="3"/></clipPath></defs>')
    tape = []
    for repo in repos[:8]:
        symbol = "".join(c for c in repo["name"].upper() if c.isalnum())[:7] or "REPO"
        tape.append(f'{symbol}  ★{repo["stargazerCount"]}  {short(repo.get("description") or "active position", 24)}')
    if not tape:
        tape = ["OPEN SOURCE  ·  BUILDING IN PUBLIC"]
    tape_text = "     ◆     ".join(tape)
    tape_width = max(360, len(tape_text) * 7)
    travel = tape_width + 100
    out.append(f'<g clip-path="url(#{clip_id})"><g class="ticker" style="--travel:-{travel}px">')
    for shift in (0, travel):
        out.append(f'<text x="{34+shift}" y="662" fill="{cyan}" font-size="11">{esc(tape_text)}</text>')
    out.append('</g></g>')
    # Sector allocations from actual public repository language bytes.
    out.append(f'<text x="34" y="699" fill="{fg}" class="label">SECTOR ALLOCATION</text>')
    bx, by, bw = 34, 718, 1052
    out.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="8" rx="4" fill="{line}"/>')
    offset = 0
    if sectors:
        for name, size in sectors:
            sw = bw * size / total_bytes
            out.append(f'<rect x="{bx+offset:.2f}" y="{by}" width="{max(2,sw):.2f}" height="8" rx="4" fill="{esc(colors.get(name,cyan))}"/>')
            offset += sw
        for i, (name, size) in enumerate(sectors):
            x = 34 + i * 211
            pct = round(size / total_bytes * 100)
            out.append(f'<circle cx="{x+4}" cy="749" r="4" fill="{esc(colors.get(name,cyan))}"/><text x="{x+15}" y="753" fill="{fg}" font-size="11">{esc(name)}</text><text x="{x+188}" y="753" text-anchor="end" fill="{muted}" font-size="11">{pct}%</text>')
    else:
        out.append(f'<text x="34" y="753" fill="{muted}" font-size="11">New holdings will appear as the portfolio grows.</text>')
    out.append('</svg>')
    return "".join(out)


def main() -> None:
    user = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    for variant, dark in (("dark", True), ("light", False)):
        path = OUT / f"profile-{variant}.svg"
        path.write_text(build(user, dark) + "\n", encoding="utf-8")
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
